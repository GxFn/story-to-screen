"""项目接续单与本地写入。仅在明确指定的工程内保存记录。"""
import argparse, contextlib, datetime as dt, hashlib, json, os, sys, tempfile
from pathlib import Path
try:
    import fcntl
except ImportError:
    fcntl = None

def short(s, width=66):
    s = " ".join(str(s).split())
    return s if len(s) <= width else s[:width-1] + "…"

def clock():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")

def load(file, default=None):
    if not file.is_file():
        if default is not None:
            return default
        raise ValueError(f"找不到 {file.name}")
    return json.loads(file.read_text(encoding="utf-8-sig"))

def dump(file, data):
    file.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=file.parent, delete=False) as tmp:
        tmp.write((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
    os.replace(tmp.name, file)

def sha(file):
    h = hashlib.sha256()
    with file.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
    return h.hexdigest()

def signature(row):
    return hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def rel(p, root):
    return os.path.relpath(Path(p).expanduser().resolve(), root)

def folder(root):
    path = root / "work" / "log"
    if not path.resolve().is_relative_to(root):
        raise ValueError("工作记录指向工程以外，改用新的工程目录。")
    return path

@contextlib.contextmanager
def lock(base):
    base.mkdir(parents=True, exist_ok=True)
    with (base / "lock").open("a") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        yield

STEPS={1:"改编方案",2:"声音稿",3:"分镜",4:"画风和小样",5:"选声和录音",6:"锁镜和补画",7:"合成和交付"}
STATES={"doing":"在做","audit":"等复核","owner":"等用户定","done":"过了"}

def setting(root, key, default=""):
    """读工程夹上一层 _shared/settings.md 里“开工必答”那张表的一格。没有这页或没答，回默认值。"""
    page = Path(root).resolve().parent / "_shared" / "settings.md"
    if not page.is_file():
        return default
    for line in page.read_text(encoding="utf-8-sig").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] == key:
            return cells[1] if cells[1] and cells[1] not in ("（未答）", "未答") else default
    return default

def where(data):
    step, state = data.get("step"), data.get("state")
    return f"第 {step} 步 {STEPS[step]} · {STATES.get(state, state)}" if step in STEPS else ""

def project_arg(parser):
    parser.add_argument("-p", "--project", type=Path, required=True, help="工程根目录")

def resume(base):
    data = load(base/"state.json", {})
    if data:
        print(f'{short(data["title"],40)} ｜ {short(data["stage"],32)}')
        if where(data):
            print("位置", where(data))
        for key, lab, n in (("source","原书",110),("done","已完成",96),("next","下一步",120)):
            if data.get(key):
                print(lab, short(data[key],n))
        for r in data.get("decisions",[])[-3:]:
            print("已定",short(r))
        for r in data.get("open",[])[-2:]:
            print("待定",short(r))
        if len(data.get("open",[]))>2:
            print("其余待定见 state.json")
    elif not (base/"review"/"current.json").exists():
        raise ValueError("此目录还没有接续记录。先找已有工程或按任务新建。")
    if (base/"review"/"current.json").is_file():
        from review import brief
        brief(base)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    project_arg(p)
    sub=p.add_subparsers(dest="action", required=True)
    create=sub.add_parser("init")
    create.add_argument("--title",required=True)
    create.add_argument("--source",type=Path)
    note=sub.add_parser("save")
    for k in ("stage","done","next"):
        note.add_argument("--"+k)
    for k in ("decision","open","resolve"):
        note.add_argument("--"+k, action="append",default=[])
    note.add_argument("--step",type=int,choices=sorted(STEPS),help="七步里的第几步")
    note.add_argument("--state",choices=sorted(STATES),help="doing 在做，audit 等复核，owner 等用户定，done 过了")
    sub.add_parser("resume")
    args=p.parse_args()
    root=args.project.expanduser().resolve()
    base=folder(root)
    if args.action=="resume":
        return resume(base)
    path=base/"state.json"
    with lock(base):
        if args.action=="init":
            if path.exists():
                raise ValueError("工程已登记，请用 resume 读取。")
            if args.source and not args.source.exists():
                raise ValueError("原书路径无效")
            info=dict(title=args.title, source=rel(args.source,root) if args.source else "",
                      stage="整理原稿",done="",next="核对原书目录、改编范围和交付目标。",decisions=[],open=[],step=1,state="doing")
        else:
            info=load(path)
            for k in ("stage","done","next","step","state"):
                if getattr(args,k) is not None:
                    info[k]=getattr(args,k)
            for k,values in (("decisions",args.decision),("open",args.open)):
                info[k]=list(dict.fromkeys(info[k]+values))
            for val in args.resolve:
                if val not in info["open"]:
                    raise ValueError("未找到该待定项")
                info["open"].remove(val)
        info["time"]=clock()
        dump(path,info)
        with (base/"state-history.jsonl").open("a",encoding="utf-8") as f:
            f.write(json.dumps(dict(time=info["time"],action=args.action,
                          changes={k:v for k,v in vars(args).items() if k not in ("project","source") and v}),ensure_ascii=False)+"\n")
    resume(base)

def run(func):
    try:
        func()
    except (ValueError, KeyError, OSError, ImportError, TypeError) as e:
        sys.exit(short(e,250))

if __name__=="__main__":
    run(main)
