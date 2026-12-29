"""First use: create the personal settings folder, and check whether the questions that must be
answered before starting all have a usable answer. Pages someone has written in are left alone;
the only things added to them are a missing row in the "Answer before starting" table of settings.md,
or that whole table at the end of a settings.md that never had one."""
import argparse, shutil, sys
from pathlib import Path
from project import CHOICES, SETTINGS, answer_table, answers, bare, cells, code, read_settings, run, setting_rows

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

def report(page):
    """Print every question with its answer; return how many have no usable one."""
    got = read_settings(page)
    for k, (status, value) in got.items():
        if status == "conflict":
            value = " and ".join(f"'{v}'" for v in value)
        elif status == "invalid":
            value += f" (use {CHOICES[k]})"
        print(f"{status:<10}{k}" + (f": {value}" if value else ""))
    return sum(status != "answered" for status, _ in got.values())

def check(page):
    if not page.is_file():
        print(f"No personal settings yet: {page} does not exist. Run init first.")
        return 1
    todo = report(page)
    if todo:
        print(f"{todo} question(s) still open. How to ask and the defaults: references/setup.md in the skill.")
        return 1
    got = answers(page)
    print(f"Film language: {code(got['Film language'])} · Working language: {code(got['Working language'])}")
    return 0

def pages(lang):
    """{relative path: template file} for one language."""
    src = TEMPLATES / lang
    if not (src / "settings.md").is_file():
        sys.exit(f"Template folder missing or incomplete: {src}. Copy the whole skill folder again.")
    return {f.relative_to(src): f for f in sorted(src.rglob("*")) if f.is_file() and f.name != ".DS_Store"}

def page_lang(text, templates):
    """Which template an edited page came from: the language it shares more lines with, None if neither."""
    mine = {x.strip() for x in text.splitlines()} - {""}
    same = {k: len(mine & {x.strip() for x in t.splitlines()}) for k, t in templates.items()}
    return None if len(set(same.values())) == 1 else max(same, key=same.get)

def add_rows(page):
    """Add the rows an older "Answer before starting" table does not have. Everything already there stays as it is."""
    raw = page.read_bytes()
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    rows, table = setting_rows(lines), answer_table(lines)
    missing = [k for k in SETTINGS if k not in {name for _, name, _ in rows}]
    if not missing or not (table or rows):
        return missing, []
    zh = bare(cells(lines[table[0]])[0]) == "设置项" if table else any(SETTINGS[k] in text for k in SETTINGS)
    width = max(3, len(cells(lines[table[0]]))) if table else 3
    end = "\r\n" if "\r\n" in text else "\n"
    order = list(SETTINGS)
    for k in missing:
        rows = setting_rows(lines)
        before = [i for i, name, _ in rows if order.index(name) < order.index(k)]
        # After the setting that comes before it; else before the first one; else under the header and its rule.
        at = max(before) + 1 if before else min(i for i, _, _ in rows) if rows else min(answer_table(lines)[0] + 2, len(lines))
        if at and not lines[at - 1].endswith(("\n", "\r")):
            lines[at - 1] += end
        row = [SETTINGS[k] if zh else k, "（未答）" if zh else "(unanswered)"]
        lines.insert(at, "| " + " | ".join(row) + " |" + " |" * (width - 2) + end)
    page.write_bytes("".join(lines).encode("utf-8"))
    return [], missing

def add_table(page, template):
    """Append the template's "Answer before starting" section, heading to the line before the next heading,
    to a settings page that has no such table. Nothing already on the page is touched."""
    src = template.read_text(encoding="utf-8").splitlines(keepends=True)
    table = answer_table(src)
    if not table:
        return False
    heads = [i for i, x in enumerate(src) if x.startswith("## ")]
    start = max([i for i in heads if i < table[0]], default=table[0])
    stop = min([i for i in heads if i > table[0]], default=len(src))
    text = page.read_bytes().decode("utf-8")
    end = "\r\n" if "\r\n" in text else "\n"
    section = "".join(src[start:stop]).rstrip("\n").replace("\n", end)
    page.write_bytes((text.rstrip("\r\n") + end * 2 + section + end).encode("utf-8"))
    return True

def init(root, chosen):
    home = root / "_shared"
    page = home / "settings.md"
    lang = chosen or code(answers(page).get("Working language") if page.is_file() else "")
    src = pages(lang)
    if root.exists() and not root.is_dir():
        sys.exit(f"{root} is not a folder")
    home.mkdir(parents=True, exist_ok=True)
    made, switched, kept = [], [], []
    other = TEMPLATES / ("en" if lang == "zh" else "zh")
    for name, f in src.items():
        to = home / name
        if not to.exists():
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, to)
            made.append(name.as_posix())
        elif chosen and (other / name).is_file():
            have, theirs = to.read_bytes(), (other / name).read_bytes()
            if have == f.read_bytes():
                continue
            if have == theirs:
                shutil.copyfile(f, to)
                switched.append(name.as_posix())
            elif page_lang(have.decode("utf-8", "replace"), {lang: f.read_text(encoding="utf-8"), other.name: theirs.decode("utf-8")}) == other.name:
                kept.append(name.as_posix())
    print(f"Personal settings are in {home} ({lang} templates)")
    if made:
        print("Created: " + ", ".join(made))
    if switched:
        print(f"Switched to the {lang} template (nobody had written in them): " + ", ".join(switched))
    if kept:
        print("Kept in the other language (not identical to its template, so someone may have written in them): " + ", ".join(kept))
    if not (made or switched):
        print("All pages already exist; nothing created.")
    absent, added = add_rows(page)
    for k in added:
        print("Added row: " + k)
    if absent and add_table(page, src[Path("settings.md")]):
        print("settings.md had no \"Answer before starting\" table; added it at the end, unanswered. Nothing else on the page was changed.")
    elif absent:
        print("No \"Answer before starting\" table in settings.md; rows not added: " + ", ".join(absent))
    todo = report(page)
    if todo:
        print(f"{todo} question(s) still open. Next: fill in {page}, then run setup.py check.")
    else:
        print("All questions answered. Next: run setup.py check.")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, required=True, help="H, the folder that holds the project folders; init creates it if needed")
    ap.add_argument("action", choices=("init", "check"), help="init: create the pages, exit 0; check: exit 0 only when every question is answered")
    ap.add_argument("--lang", choices=("en", "zh"), help="working language: which set of templates init copies (default: the working language already recorded, else en). "
                    "Pages nobody has written in are switched to it")
    a = ap.parse_args()
    root = a.root.expanduser().resolve()
    if a.action == "check":
        sys.exit(check(root / "_shared" / "settings.md"))
    init(root, a.lang)

if __name__ == "__main__":
    run(main)
