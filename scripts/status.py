"""几部片并排放时，把各片的进度文件汇成一页。只读各片，只写 _shared/status.md。"""
import argparse, sys
from pathlib import Path
from project import clock, load, where

def cell(s):
    return " ".join(str(s or "").split()).replace("|", "｜") or "—"

def rows(root):
    for state in sorted(root.glob("*/work/log/state.json")):
        film = state.parents[2]
        if film.name.startswith(("_", ".")):
            continue
        try:
            d = load(state)
        except (ValueError, OSError) as e:
            yield film.name, f"进度文件读不了：{e}", "—", "—", "—"
            continue
        waiting = d.get("open") or []
        yield (f"{cell(d.get('title'))}（`{film.name}`）", cell(" ｜ ".join(x for x in (where(d), d.get("stage") or "") if x)), cell(d.get("next")),
               "<br>".join(cell(x) for x in waiting) if waiting else "—", cell(d.get("time")))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, required=True, help="放着各片工程夹的那一层目录")
    a = ap.parse_args()
    root = a.root.expanduser().resolve()
    found = list(rows(root))
    if not found:
        sys.exit(f"{root} 下面没有找到任何 work/log/state.json")
    out = ["# 各片在哪", "",
           f"生成于 {clock()}，共 {len(found)} 部。由技能的 `scripts/status.py` 从各片的 `work/log/state.json` 生成，不手改；要更新就重跑。",
           "", "| 片 | 做到哪 | 下一步 | 等使用者定的 | 进度文件更新于 |", "| --- | --- | --- | --- | --- |"]
    out += ["| " + " | ".join(r) + " |" for r in found]
    target = root / "_shared" / "status.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(found)} 部，写到 {target}")

if __name__ == "__main__":
    main()
