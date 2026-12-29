"""本机逐句索引和听审。状态只由明确的听后记录改变。"""
from project import (argparse, clock, dump, folder, hashlib, load, lock, Path, project_arg,
                     rel, run, sha, short, signature)
import datetime as dt
import csv, json, math, statistics, wave, os, tempfile, re
from collections import Counter
from contextlib import closing

LABEL={"todo":"待听","ok":"通过","fix":"待修","hold":"待定","again":"变更重听"}

def seconds(value):
    t=0.
    for num in str(value).replace(",",".").split(":"):
        t=t*60+float(num)
    if not math.isfinite(t) or t<0:raise ValueError("无效秒数")
    return t

def read_cues(path):
    if path.suffix.lower()==".csv":
        with path.open(encoding="utf-8-sig",newline="") as f:
            data=list(csv.DictReader(f))
    else:
        doc=load(path)
        if isinstance(doc,dict) and "subs" in doc and "rows" not in doc:
            raise ValueError("这是视频帧表。索引声音请使用母带对应的 cues.json 或逐句核听.csv。")
        data=doc["rows"] if isinstance(doc,dict) else doc
    if not isinstance(data,list) or not data:raise ValueError("需要非空分句表")
    ids=set()
    for x in data:
        if "条号" in x:
            x=dict(i=x["条号"],ch=x["部与章"],who=x["人物"],role=x["类型"],code=x["选条"],
                   a=x["开口"],b=x["收声"],line=x["稿件"])
        rid=int(x["i"]);a=seconds(x["a"]);b=seconds(x["b"])
        if rid in ids or rid<=0 or b<=a:raise ValueError(f"条号或时间无效 {rid}")
        ids.add(rid)
        row=dict(i=rid,ch=str(x["ch"]),who=str(x["who"]),role=str(x["role"]),line=str(x["line"]),
                 code=str(x.get("code","")),a=a,b=b)
        if any(not row[k].strip() for k in ("who","role","line","ch")):raise ValueError(f"缺少分句内容 {rid}")
        yield row

def measure(data,channels,hz):
    import numpy as np
    y=np.frombuffer(data,dtype="<i2").reshape((-1,channels)).astype("float32")/32768
    peak=float(np.max(np.abs(y)))
    x=np.mean(y,axis=1)
    step=max(1,round(hz*.025))
    m=max(1,len(x)//step)
    parts=np.pad(x,(0,max(0,m*step-len(x))))[:m*step].reshape((m,step))
    e=np.mean(parts**2,axis=1)
    active=e>max(float(np.max(e))*.001,1.e-9)
    log=lambda t:10*math.log10(max(1.e-12,float(t)))
    flags=[]
    if peak>=.999:flags.append("触顶")
    if not active.any() or peak<.001:
        return -120.,0.,0.,["极弱或静音"]+flags
    f=np.fft.rfftfreq(step,1/hz)
    spectrum=(np.abs(np.fft.rfft(parts[active]*np.hanning(step),axis=1))**2).sum(axis=0)
    band=lambda a,b:log(spectrum[(f>=a)&(f<b)].sum())
    silence=max([len(x) for x in "".join("1" if k else "0" for k in active).split("1")]+[0])*.025
    return round(log(e[active].mean()),2),round(band(2200,6000)-band(250,1600),2),round(silence,3),flags

def props(path):
    s=path.stat()
    return [s.st_size,s.st_mtime_ns]

def paths(base,idx):
    root=base.parents[2]
    return [(root/idx[k]).resolve() for k in ("wav","cues")]

def fresh(base,idx,check=False):
    for k,p in zip(("wav","cues"),paths(base,idx)):
        if not p.is_file():return False
        if check or props(p)!=idx[k+"_stat"]:
            if sha(p)!=idx[k+"_sha"]:return False
    return True

def analyze(wav,cues):
    rows=list(read_cues(cues))
    with closing(wave.open(str(wav),"rb")) as fp:
        hz=fp.getframerate();ch=fp.getnchannels();n=fp.getnframes()
        if fp.getsampwidth()!=2 or ch not in (1,2) or hz<12000 or fp.getcomptype()!="NONE":
            raise ValueError("请用至少 12 kHz 的单/双声道 PCM16 WAV 母带副本")
        last=0
        for r in rows:
            a,b=[round(hz*r[k]) for k in ("a","b")]
            if a<last or b<=a or b>n:
                raise ValueError(f'S{r["i"]} 与前句重叠、逆序或越出母带。核对秒数和零点，多轨须按独立人声分开建表。')
            fp.setpos(a); raw=fp.readframes(b-a)
            if len(raw)!=2*ch*(b-a):raise ValueError("WAV 长度与采样不符")
            r["rms"],r["tilt"],r["sil"],r["flags"]=measure(raw,ch,hz)
            r["own"]=signature([r[k] for k in ("i","ch","who","role","line","code")]+[hz,ch,hashlib.sha256(raw).hexdigest()])
            r["left"],r["right"]=a,b
            last=b
        groups={}
        for r in rows:groups.setdefault((r["who"],r["role"]),[]).append(r["rms"])
        for j,r in enumerate(rows):
            notes=r["flags"]
            score=100*len(notes)
            if r["sil"]>=.9:
                notes.append("句内停顿较长");score+=15
            group=groups[r["who"],r["role"]]
            dev=abs(r["rms"]-statistics.median(group))
            if len(group)>=4 and dev>=3.5:
                score+=20;notes.append("同角同类电平偏离")
            if j:
                p=rows[j-1]
                if p["who"]==r["who"] and p["ch"]==r["ch"]:
                    if p["role"]!=r["role"]:
                        score+=22;notes.append("同人转叙述或对白")
                    if abs(p["tilt"]-r["tilt"])>=7:
                        score+=12;notes.append("相邻频段差较大")
                    if abs(p["rms"]-r["rms"])>=4:
                        score+=15;notes.append("相邻电平差较大")
                if p["ch"]==r["ch"] and r["a"]-p["b"]<.06:
                    notes.append("接话很紧");score+=8
            # 审核对象包含前后一句、相对间隔和接缝音频。整段平移不单独触发重听。
            lo=rows[max(j-1,0)]["left"]; hi=rows[min(j+1,len(rows)-1)]["right"]
            h=hashlib.sha256()
            fp.setpos(lo)
            for off in range(lo,hi,hz*8):
                h.update(fp.readframes(min(hz*8,hi-off)))
            r["context"]=signature([h.hexdigest(),[x["own"] for x in rows[max(j-1,0):j+2]]])
            r["score"]=score
    return rows,n,hz,ch

def index(base,args):
    root=base.parents[2]
    wav=args.wav.resolve();cues=args.cues.resolve()
    if not (wav.is_file() and cues.is_file()):raise ValueError("找不到录音或分句表")
    ws,cs=props(wav),props(cues)
    w,c=sha(wav),sha(cues)
    prev=load(base/"current.json",{})
    version=signature([w,c,"review-v1"])
    if prev.get("version")==version:
        idx=prev
    else:
        rows,n,hz,ch=analyze(wav,cues)
        idx=dict(version=version,wav_sha=w,cues_sha=c,hz=hz,n=n,channels=ch,rows=rows)
    if (ws,cs)!=(props(wav),props(cues)):raise ValueError("输入正在更新，请等写入完成再建索引。")
    idx.update(wav=rel(wav,root),cues=rel(cues,root),wav_stat=ws,cues_stat=cs)
    if prev and version!=prev["version"]:
        dump(base/"previous.json",prev)
    dump(base/"current.json",idx)
    export(base,idx)
    brief(base.parent)

def decisions(base):
    return load(base/"marks.json",{"items":{},"walk":{}})

def state(r,record):
    last=record["items"].get(str(r["i"]))
    if not last:return "todo"
    return last["state"] if r["context"]==last["context"] else "again"

def export(base,idx):
    rec=decisions(base)
    with tempfile.NamedTemporaryFile("w",dir=base,delete=False,encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f)
        writer.writerow("条号 章 人物 类型 起秒 止秒 选条 状态 人工备注 自动提示 活动段均方根dBFS 高低频比dB 句内最长低电平秒".split())
        for r in idx["rows"]:
            st=state(r,rec);last=rec["items"].get(str(r["i"]),{})
            note=("旧版意见 " if st=="again" else "")+last.get("note","")
            cells=[r["i"],r["ch"],r["who"],role_name(r),r["a"],r["b"],r["code"]]+[LABEL[st],note,"、".join(r["flags"]),r["rms"],r["tilt"],r["sil"]]
            writer.writerow(["'"+z if isinstance(z,str) and z.lstrip().startswith(("=","+","-","@")) else z for z in cells])
    os.replace(f.name,base/"todo.csv")

def role_name(r):
    return "对白" if r["role"]==r["who"] else r["role"]

def queue(idx,record,who=None,ch=None,role=None,only=None):
    priority={"again":0,"todo":1,"fix":2,"hold":3,"ok":4}
    selected=[]
    for r in idx["rows"]:
        st=state(r,record)
        if (who and who!=r["who"]) or (ch and ch!=r["ch"]) or (role and role not in (r["role"],role_name(r))):continue
        if st not in ([only] if only else ["again","todo"]):continue
        selected.append(r)
    return sorted(selected,key=lambda r:(priority[state(r,record)],-r["score"],r["a"]))

def brief(parent):
    base=parent/"review"
    idx=load(base/"current.json")
    if not fresh(base,idx):
        print("母带或分句表有变更。请用 index 重新核对，不沿用旧统计。")
        return
    rec=decisions(base);cnt=Counter(state(t,rec) for t in idx["rows"])
    top=queue(idx,rec)[:3]
    print(f'复听 {len(idx["rows"])} 条 ｜ '+" · ".join(v+str(cnt[k]) for k,v in LABEL.items()))
    print("优先听", " ".join(f'S{r["i"]:03d}' for r in top) or "无新项",
          "｜ 待修", " ".join(f'S{r["i"]:03d}' for r in queue(idx,rec,only="fix")[:3]) or "无")
    pos=rec["walk"].get(idx["version"],0)
    print(f'全程连听游标 {pos/idx["hz"]:.1f} / {idx["n"]/idx["hz"]:.1f} 秒。抽听与通听分开记录。')


def pick(idx,i):
    for pos,r in enumerate(idx["rows"]):
        if r["i"]==i:return pos,r
    raise ValueError(f"没有条号 {i}")

def label(row,rec):
    s=state(row,rec)
    flags="、".join(row["flags"]) or "常规"
    note=rec["items"].get(str(row["i"]),{}).get("note","")
    note=("（旧版）" if s=="again" else "")+note
    return (f'S{row["i"]:03d} {row["a"]:.2f}–{row["b"]:.2f}s '
            f'{short(row["who"],12)}·{short(role_name(row),10)} {LABEL[s]} {short(flags,38)} '
            f'{short(row["line"],38)} '+short(note,38)).rstrip()

def segment(idx,pos,seconds,offset):
    rows,hz=idx["rows"],idx["hz"]
    r=rows[pos];a,b=r["left"],r["right"]
    size=round(seconds*hz)
    if offset:
        lo=a+round(offset*hz)
        if lo>=b:raise ValueError("偏移超过该句")
        return lo,min(idx["n"],lo+size)
    lo=max(0,(rows[pos-1]["left"] if pos else a)-round(.18*hz))
    hi=min(idx["n"],(rows[pos+1]["right"] if pos+1<len(rows) else b)+round(.25*hz))
    if hi-lo>size:
        lo=max(lo,a-max(0,size-b+a)//2)
        hi=min(hi,lo+size)
    return lo,hi

def output_clip(base,idx,name,lo,hi):
    path=base/"clips"
    path.mkdir(exist_ok=True)
    wav=paths(base,idx)[0]
    out=path/(name+".wav")
    with closing(wave.open(str(wav),"rb")) as w:
        w.setpos(lo)
        pcm=w.readframes(hi-lo)
    if len(pcm)!=2*idx["channels"]*(hi-lo):raise ValueError("读取片段不完整")
    with tempfile.NamedTemporaryFile(dir=path,delete=False) as f:
        with wave.open(f,"wb") as wr:
            wr.setparams((idx["channels"],2,idx["hz"],0,"NONE","NONE"))
            wr.writeframes(pcm)
    os.replace(f.name,out)
    print(f'{lo/idx["hz"]:.3f}–{hi/idx["hz"]:.3f}s',out)
    return out

def listen(base,idx,rec,args):
    version=idx["version"]; hz=idx["hz"]
    if args.walk:
        if args.ab or args.offset:raise ValueError("连听不可指定对照或偏移")
        lo=rec["walk"].get(version,0)
        if lo>=idx["n"]:
            print("本版已连听到最后一个采样。逐条意见另计。");return
        hi=min(idx["n"],lo+hz*args.seconds)
        rows=[r for r in idx["rows"] if r["left"]<hi and r["right"]>lo]
        print("连听覆盖",short(" ".join(f'S{r["i"]:03d}' for r in rows),95) or "停顿")
        name="walk"
    else:
        pos,r=pick(idx,args.id)
        lo,hi=segment(idx,pos,args.seconds,args.offset)
        for t in idx["rows"][max(0,pos-1):pos+2]:
            if t["left"]<hi and t["right"]>lo:
                print(("▶ " if t is r else "  ")+label(t,rec))
        if r["left"]<lo or r["right"]>hi:print("只含部分目标句。可用 --offset 分段，完整通过需连听覆盖。")
        if args.ab:
            prev=load(base/"previous.json")
            p,old=pick(prev,args.id)
            if any(old[k]!=r[k] for k in ("who","role","line")):
                raise ValueError("上一版同号文本或角色不同，请分开核对。")
            if not fresh(base,prev,True):raise ValueError("上版源文件已变更或缺失。不能据此对比。")
            l,h=segment(prev,p,args.seconds,args.offset)
            print("A 上版")
            output_clip(base,prev,"a-"+prev["version"][:12]+f'-{l}-{h}',l,h)
            print("B 本版")
        name=f's{args.id:03d}'
    ticket=dict(version=version,i=args.id,lo=lo,hi=hi,walk=args.walk,
                before=rec["items"].get(str(args.id),{}).get("time",""))
    token=signature(ticket)[:16]
    path=output_clip(base,idx,f"{name}-{token}",lo,hi)
    dump(path.with_suffix(".json"),ticket)
    print("听后记录用 --ticket",token)

def record(base,idx,rec,args):
    if not re.fullmatch(r"[0-9a-f]{16}",args.ticket):raise ValueError("无效片段编号")
    found=list((base/"clips").glob("*-"+args.ticket+".json"))
    if len(found)!=1:raise ValueError("片段不存在，请重新取片")
    t=load(found[0])
    if signature(t)[:16]!=args.ticket or idx["version"]!=t["version"]:
        raise ValueError("片段已过期，请重新取片")
    now=clock();version=idx["version"]
    if args.action=="heard":
        if not t["walk"] or rec["walk"].get(version,0)!=t["lo"]:
            raise ValueError("需要当前连听游标对应的片段")
        rec["walk"][version]=t["hi"]
        entry=dict(action="heard",lo=t["lo"],hi=t["hi"])
        print(f'连听到 {t["hi"]/idx["hz"]:.3f} 秒')
    else:
        if t["walk"] or t["i"]!=args.id:raise ValueError("片段和目标条号不匹配")
        _,r=pick(idx,args.id)
        if t["before"]!=rec["items"].get(str(args.id),{}).get("time",""):
            raise ValueError("意见已更新，请重新取片")
        if args.state in ("fix","hold") and not args.note.strip():raise ValueError("请写下待修或待定的原因")
        if args.state=="ok" and (t["lo"]>r["left"] or t["hi"]<r["right"]) and rec["walk"].get(version,0)<r["right"]:
            raise ValueError("片段未覆盖整句，先完整连听该段")
        item=dict(i=args.id,context=r["context"],state=args.state,note=short(args.note,180),
                  time=dt.datetime.now().astimezone().isoformat(timespec="microseconds"))
        rec["items"][str(args.id)]=item
        entry=dict(action="mark",**item)
        print(f'S{args.id:03d}',LABEL[args.state],item["note"])
    dump(base/"marks.json",rec)
    with (base/"marks-history.jsonl").open("a",encoding="utf-8") as f:
        f.write(json.dumps(dict(entry,at=now,version=version,ticket=args.ticket),ensure_ascii=False)+"\n")
    if args.action=="mark":export(base,idx)

def compare(base,idx,args):
    rows=[r for r in idx["rows"] if r["who"]==args.who and
          (not args.role or args.role in (r["role"],role_name(r)))]
    if args.ids:
        if not 2<=len(set(args.ids))==len(args.ids)<=4:raise ValueError("请给 2–4 个不同条号")
        by_id={r["i"]:r for r in rows}
        if not all(i in by_id for i in args.ids):raise ValueError("请核对人物、类型和条号。此操作只比较同一人物。")
        rows=[by_id[i] for i in args.ids]
    else:
        if len(rows)<2:raise ValueError("至少需要两条相同人物的录音")
        rows=[rows[i] for i in sorted({0,(len(rows)-1)//2,len(rows)-1})]
    hz=idx["hz"];ch=idx["channels"];pad=round(.38*hz)
    def bounds(r):
        j,_=pick(idx,r["i"])
        lo=idx["rows"][j-1]["right"] if j else 0
        hi=idx["rows"][j+1]["left"] if j+1<len(idx["rows"]) else idx["n"]
        return max(lo,r["left"]-round(.07*hz)),min(hi,r["right"]+round(.12*hz))
    tail=round(.32*hz)
    n=sum(b-a for a,b in map(bounds,rows))+pad*(len(rows)-1)+tail
    if n>20*hz:raise ValueError("超过 20 秒，请用 --ids 选较短的两三句")
    pieces=[]
    with wave.open(str(paths(base,idx)[0]),"rb") as f:
        for r in rows:
            print(f'S{r["i"]:03d}',short(role_name(r),10),short(r["line"],32))
            a,b=bounds(r)
            f.setpos(a)
            pieces.append(f.readframes(b-a))
    path=base/"clips";path.mkdir(exist_ok=True)
    out=path/("compare-"+signature([idx["version"],[r["i"] for r in rows]])[:16]+".wav")
    with tempfile.NamedTemporaryFile(dir=path,delete=False) as f:
        with wave.open(f,"wb") as wr:
            wr.setparams((ch,2,hz,0,"NONE","NONE"))
            wr.writeframes(bytes(pad*2*ch).join(pieces)+bytes(tail*2*ch))
    os.replace(f.name,out)
    print(f"原电平串听 {n/hz:.2f}s，句间插入 0.38s。仅作音色对照，不计入连听。",out)

def main():
    p=argparse.ArgumentParser(description=__doc__);project_arg(p)
    sub=p.add_subparsers(dest="action",required=True)
    first=sub.add_parser("index")
    for key in ("wav","cues"):first.add_argument("--"+key,type=Path,required=True)
    sub.add_parser("status")
    n=sub.add_parser("next")
    n.add_argument("--state",choices=LABEL)
    for key in ("who","chapter","role"):n.add_argument("--"+key)
    n.add_argument("--limit",type=int,choices=range(1,6),default=3)
    c=sub.add_parser("compare")
    c.add_argument("--who",required=True)
    c.add_argument("--ids",nargs="+",type=int)
    c.add_argument("--role")
    l=sub.add_parser("listen")
    group=l.add_mutually_exclusive_group(required=True)
    group.add_argument("id",type=int,nargs="?")
    group.add_argument("--walk",action="store_true")
    l.add_argument("--offset",type=seconds,default=0)
    l.add_argument("--seconds",type=int,choices=range(1,21),default=16)
    l.add_argument("--ab",action="store_true")
    m=sub.add_parser("mark")
    m.add_argument("id",type=int);m.add_argument("state",choices=["ok","fix","hold"])
    m.add_argument("--note",default="")
    for s in (m,sub.add_parser("heard")):s.add_argument("--ticket",required=True)
    args=p.parse_args()
    base=folder(args.project.expanduser().resolve())/"review"
    if args.action=="status":return brief(base.parent)
    with lock(base):
        if args.action=="index":
            try:return index(base,args)
            except (EOFError,wave.Error) as e:raise ValueError(f"WAV 不可读 {e}")
        idx=load(base/"current.json");rec=decisions(base)
        if not fresh(base,idx,args.action in ["mark","heard","listen","compare"]):raise ValueError("输入已变，请重新 index")
        if args.action=="next":
            q=queue(idx,rec,args.who,args.chapter,args.role,args.state)
            for row in q[:args.limit]:print(label(row,rec))
            print("本次筛选共",len(q),"条")
        elif args.action=="compare":compare(base,idx,args)
        elif args.action=="listen":listen(base,idx,rec,args)
        else:record(base,idx,rec,args)

if __name__=="__main__":
    run(main)
