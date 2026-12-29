"""With several films side by side, gather each one's state file into one page.
Reads each project, writes only H/_shared/status.md."""
import argparse, sys
from pathlib import Path
from project import answers, clock, code, read_state, run, where

TEXT={"en":dict(title="# Where each film stands",
                lead="Generated {t}, {n} film(s). Built by the skill's `scripts/status.py` from each project's `work/log/state.json`. Do not edit by hand; rerun to update.",
                head="| Film | At | Next | Waiting for the user | State file updated |",bad="state file unreadable: "),
      "zh":dict(title="# 各片在哪",
                lead="生成于 {t}，共 {n} 部。由技能的 `scripts/status.py` 从各片的 `work/log/state.json` 生成，不手改；要更新就重跑。",
                head="| 片 | 做到哪 | 下一步 | 等使用者定的 | 进度文件更新于 |",bad="进度文件读不了：")}

def cell(s):
    return " ".join(str(s or "").split()).replace("|", "｜") or "—"

def rows(root, lang):
    for state in sorted(root.glob("*/work/log/state.json")):
        film = state.parents[2]
        if film.name.startswith(("_", ".")):
            continue
        try:
            d = read_state(state)
        except ValueError as e:
            why = str(e).split(" cannot be read: ", 1)[-1].replace(f" ({state})", "")
            yield cell(film.name), cell(TEXT[lang]["bad"] + why), "—", "—", "—"
            continue
        waiting = d.get("open") or []
        yield (f"{cell(d.get('title'))} (`{film.name}`)", cell(" ｜ ".join(x for x in (where(d, lang), d.get("stage") or "") if x)), cell(d.get("next")),
               "<br>".join(cell(x) for x in waiting) if waiting else "—", cell(d.get("time")))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, required=True, help="H, the folder that holds the project folders")
    ap.add_argument("--lang", choices=("en", "zh"), help="language of the page; default: the working language in shared settings")
    a = ap.parse_args()
    root = a.root.expanduser().resolve()
    page = root / "_shared" / "settings.md"
    lang = a.lang or code(answers(page).get("Working language") if page.is_file() else "")
    found = list(rows(root, lang))
    if not found:
        sys.exit(f"No work/log/state.json found under {root}")
    t = TEXT[lang]
    out = [t["title"], "", t["lead"].format(t=clock(), n=len(found)), "", t["head"], "| --- | --- | --- | --- | --- |"]
    out += ["| " + " | ".join(r) + " |" for r in found]
    target = root / "_shared" / "status.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(found)} film(s), written to {target}")

if __name__ == "__main__":
    run(main)
