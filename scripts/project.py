"""Project state and local writes. Records are saved only inside the project you name."""
import argparse, contextlib, datetime as dt, hashlib, json, os, re, sys, tempfile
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
        raise ValueError(f"{file.name} not found")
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
        raise ValueError("The work log points outside the project. Use a new project folder.")
    return path

@contextlib.contextmanager
def lock(base):
    base.mkdir(parents=True, exist_ok=True)
    with (base / "lock").open("a") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        yield

# Step and state names in both working languages. Scripts print English; these two tables
# are the only text that follows the working language, because they end up in pages the user reads.
STEPS={"en":{1:"Adaptation plan",2:"Voice script",3:"Storyboard",4:"Style and sample scene",
             5:"Casting and recording",6:"Picture lock and remaining images",7:"Assembly and delivery"},
       "zh":{1:"改编方案",2:"声音稿",3:"分镜",4:"画风和小样",5:"选声和录音",6:"锁镜和补画",7:"合成和交付"}}
STATES={"en":{"doing":"in progress","audit":"waiting for audit","ask":"waiting for the user's answers","owner":"waiting for the user's decision","done":"passed"},
        "zh":{"doing":"在做","audit":"等复核","ask":"等用户回话","owner":"等用户定","done":"过了"}}

# Shared settings: the row names of the "Answer before starting" table, English and Chinese.
SETTINGS={"Release scope":"去处","Film language":"成片语言","Working language":"工作语言",
          "Project root":"工程放哪","Image tool":"绘图工具","Voice engine":"配音引擎"}
BLANK=("","(unanswered)","unanswered","（unanswered）","（未答）","(未答)","未答","未定","tbd","?","？")

# Two settings are read by the scripts as fixed words. Anything not listed here counts as unanswered.
LANGS={**dict.fromkeys(("zh","zh-cn","zh-hans","zh-tw","zh-hant","zh-hk","cn","chinese","mandarin","中文","简体中文",
                        "繁體中文","繁体中文","普通话","汉语"),"zh"),
       **dict.fromkeys(("en","en-us","en-gb","english","英文","英语"),"en")}
SCOPES={"private":"private","私下":"private","自己和朋友看":"private","public":"public","公开":"public","公开发":"public"}
CHOICES={"Release scope":"private or public","Film language":"en or zh","Working language":"en or zh"}
TABLE_HEADS=("Setting","设置项")
ANSWER_HEADS=("Answer","答案")
CHANGED_HEADS=("Changed to","改成什么")
PAIRS={"(":")）","（":")）"}

def cells(line):
    """The cells of one Markdown table row, or None if the line is not one."""
    s=line.strip()
    if "|" not in s:return None
    s=s[1:] if s.startswith("|") else s
    s=s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip() for c in re.split(r"(?<!\\)\|",s)]

def bare(text):
    """An answer without the backticks or brackets that wrap all of it."""
    s=re.sub("[\ufeff\u200b]","",str(text or "")).strip()
    while len(s)>1:
        inner=s[1:-1]
        wrapped=(s[0]==s[-1]=="`" and "`" not in inner) or (
            s[0] in PAIRS and s[-1] in PAIRS[s[0]] and not re.search("[()（）]",inner))
        if not wrapped:break
        s=inner.strip()
    return s

def known(name, value):
    """The fixed word a value stands for; None if the scripts do not know it.
    Settings answered in free text give the value back."""
    v=bare(value)
    if name=="Release scope":
        # The word alone, or the word with a note in brackets after it.
        return SCOPES.get(bare(re.sub(r"\s*[(（][^()（）]*[)）]$","",v)).lower())
    if name in CHOICES:
        return LANGS.get(bare(re.split(r"[\s(（]",v,maxsplit=1)[0]).lower())
    return v or None

def answer_table(lines):
    """(first, last+1) line numbers of the "Answer before starting" table, header included; None if there is none."""
    blocks,start=[],None
    for i,line in enumerate(list(lines)+[""]):
        if cells(line) and start is None:start=i
        elif not cells(line) and start is not None:
            blocks.append((start,i));start=None
    heads=[(b,cells(lines[b[0]])) for b in blocks]
    heads=[(b,h) for b,h in heads if bare(h[0]) in TABLE_HEADS]
    # "Changed defaults" further down has the same first cell, so the second one decides.
    second=lambda h:bare(h[1]) if len(h)>1 else ""
    return next((b for b,h in heads if second(h) in ANSWER_HEADS),
                next((b for b,h in heads if second(h) not in CHANGED_HEADS),None))

def setting_rows(lines):
    """[(line number, English name, answer)] for the shared settings. Only the "Answer before starting"
    table is read; a page without one is read from top to bottom."""
    back={zh:en for en,zh in SETTINGS.items()}
    lo,hi=answer_table(lines) or (0,len(lines))
    out=[]
    for i in range(lo,hi):
        row=cells(lines[i])
        if not row:continue
        name=back.get(bare(row[0]),bare(row[0]))
        if name in SETTINGS:
            value=bare(row[1]) if len(row)>1 else ""
            out.append((i,name,"" if value.lower() in BLANK else value))
    return out

def read_settings(page):
    """{English name: (status, value)}. Status is answered, open, invalid or conflict;
    for conflict the value is the list of different answers."""
    given={k:[] for k in SETTINGS}
    for _,name,value in setting_rows(page.read_text(encoding="utf-8-sig").splitlines()):
        if value:given[name].append(value)
    got={}
    for name,values in given.items():
        apart={}
        for v in values:apart.setdefault(known(name,v) or v,v)
        if not values:got[name]=("open","")
        elif len(apart)>1:got[name]=("conflict",list(apart.values()))
        elif known(name,values[0]) is None:got[name]=("invalid",values[0])
        else:got[name]=("answered",values[0])
    return got

def answers(page):
    """The answers in a settings page, keyed by the English row name. An answer that is missing,
    not one the scripts know, or given twice differently is an empty string."""
    return {k:v if status=="answered" else "" for k,(status,v) in read_settings(page).items()}

def open_settings(root):
    """Names of the shared settings that have no usable answer yet."""
    page = Path(root).resolve().parent / "_shared" / "settings.md"
    got = answers(page) if page.is_file() else {}
    return [k for k in SETTINGS if not got.get(k)]

def setting(root, key, default=""):
    """One answer from H/_shared/settings.md, where H is the folder above the project folder.
    `key` is the English row name; a page written in Chinese is read the same way."""
    page = Path(root).resolve().parent / "_shared" / "settings.md"
    return (answers(page).get(key) or default) if page.is_file() else default

def code(value, default="en"):
    """Language answer to a code, zh or en. An answer the scripts do not know counts as unanswered."""
    return known("Film language",value) or default

def work_lang(root):
    return code(setting(root,"Working language"))

def where(data, lang="en"):
    step, state = data.get("step"), data.get("state")
    if step not in STEPS["en"]:return ""
    lead="第 {} 步 {}" if lang=="zh" else "Step {} {}"
    return lead.format(step,STEPS[lang][step])+" · "+STATES[lang].get(state, str(state))

def read_state(path):
    """state.json, checked for the shape the scripts rely on."""
    def need(ok, what):
        if not ok:raise ValueError(f"{path.name} cannot be read: {what} ({path})")
    if not path.exists():
        return load(path)
    try:
        d=load(path)
    except (ValueError, OSError) as e:
        need(False,e)
    need(isinstance(d,dict),"it should hold one JSON object")
    for k in ("title","stage"):
        need(isinstance(d.get(k),str),f'"{k}" should be text')
    for k in ("source","done","next","state","time"):
        need(d.get(k) is None or isinstance(d[k],str),f'"{k}" should be text')
    need(d.get("step") is None or type(d["step"]) is int,'"step" should be a whole number')
    for k in ("decisions","open"):
        need(d.get(k) is None or isinstance(d[k],list) and all(isinstance(x,str) for x in d[k]),f'"{k}" should be a list of texts')
    return d

def project_arg(parser):
    parser.add_argument("-p", "--project", type=Path, required=True, help="project root folder")

def show_open_settings(root):
    missing=open_settings(root)
    if missing:
        print("Open settings: "+", ".join(missing))

def resume(base):
    data = read_state(base/"state.json") if (base/"state.json").exists() else {}
    lang = work_lang(base.parents[1])
    if data:
        print(f'{short(data["title"],40)} | {short(data["stage"],32)}')
        if where(data,lang):
            print("At", where(data,lang))
        for key, lab, n in (("source","Source",110),("done","Done",96),("next","Next",120)):
            if data.get(key):
                print(lab, short(data[key],n))
        for r in (data.get("decisions") or [])[-3:]:
            print("Decided",short(r))
        waiting=data.get("open") or []
        for r in waiting[-2:]:
            print("Open",short(r))
        if len(waiting)>2:
            print("More open items in state.json")
    elif not (base/"review"/"current.json").exists():
        raise ValueError("No state recorded in this folder yet. Find the existing project, or start a new one for this task.")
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
    note.add_argument("--step",type=int,choices=sorted(STEPS["en"]),help="which of the seven steps")
    note.add_argument("--state",choices=sorted(STATES["en"]),help="doing: in progress; audit: waiting for audit; ask: questions put to the user, nothing handed over yet; owner: something handed over, waiting for the user to decide; done: passed")
    sub.add_parser("resume")
    args=p.parse_args()
    root=args.project.expanduser().resolve()
    base=folder(root)
    if args.action=="resume":
        resume(base)
        return show_open_settings(root)
    path=base/"state.json"
    with lock(base):
        if args.action=="init":
            if path.exists():
                raise ValueError("This project is already registered. Read it with resume.")
            if args.source and not args.source.exists():
                raise ValueError("The source path does not exist")
            first=(("整理来料","核对来料的目录、改编范围和交付目标。") if work_lang(root)=="zh" else
                   ("Preparing the source","Check the contents of the source, the scope of the adaptation and the delivery target."))
            info=dict(title=args.title, source=rel(args.source,root) if args.source else "",
                      stage=first[0],done="",next=first[1],decisions=[],open=[],step=1,state="doing")
        else:
            info=read_state(path)
            for k in ("stage","done","next","step","state"):
                if getattr(args,k) is not None:
                    info[k]=getattr(args,k)
            for k,values in (("decisions",args.decision),("open",args.open)):
                info[k]=list(dict.fromkeys((info.get(k) or [])+values))
            for val in args.resolve:
                if val not in info["open"]:
                    raise ValueError("No such open item")
                info["open"].remove(val)
        info["time"]=clock()
        dump(path,info)
        with (base/"state-history.jsonl").open("a",encoding="utf-8") as f:
            f.write(json.dumps(dict(time=info["time"],action=args.action,
                          changes={k:v for k,v in vars(args).items() if k not in ("project","source") and v}),ensure_ascii=False)+"\n")
    resume(base)
    if args.action=="init":
        show_open_settings(root)

def run(func):
    try:
        func()
    except (ValueError, KeyError, OSError, ImportError, TypeError) as e:
        sys.exit(short(e,250))

if __name__=="__main__":
    run(main)
