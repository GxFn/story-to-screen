"""首次使用：建个人设置夹，列出开工必答里还没答的题。只补缺的文件，已有的不动。"""
import argparse, shutil, sys
from pathlib import Path

MUST = ("去处", "成片语言", "工程放哪", "绘图工具", "配音引擎")
BLANK = ("", "（未答）", "未答")

def answers(page):
    got = {}
    for line in page.read_text(encoding="utf-8-sig").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] in MUST:
            got[cells[0]] = cells[1]
    return got

def report(home):
    page = home / "settings.md"
    if not page.is_file():
        print(f"还没有个人设置：{page} 不在。先运行 init。")
        return 1
    got = answers(page)
    todo = [k for k in MUST if got.get(k, "") in BLANK]
    for k in MUST:
        print(("没答  " if k in todo else "已答  ") + k + ("" if k in todo else f"：{got[k]}"))
    if todo:
        print(f"开工必答还差 {len(todo)} 题，问法和默认值见技能的 references/setup.md。")
    return 1 if todo else 0

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, required=True, help="放各片工程夹的那一层目录")
    ap.add_argument("action", choices=("init", "check"))
    a = ap.parse_args()
    root = a.root.expanduser().resolve()
    home = root / "_shared"
    if a.action == "init":
        if not root.is_dir():
            sys.exit(f"{root} 不是目录")
        src = Path(__file__).resolve().parent.parent / "templates"
        made = []
        for f in sorted(src.rglob("*")):
            if f.is_file() and f.name != ".DS_Store":
                to = home / f.relative_to(src)
                if not to.exists():
                    to.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(f, to)
                    made.append(str(to.relative_to(home)))
        print(f"个人设置在 {home}")
        print("新建：" + "、".join(made) if made else "各页都在，没有新建。")
    sys.exit(report(home))

if __name__ == "__main__":
    main()
