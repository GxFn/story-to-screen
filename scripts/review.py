"""Line-by-line index and re-listening on this machine. A status changes only when you log a verdict after listening."""
from project import (argparse, clock, dump, folder, hashlib, load, lock, Path, project_arg,
                     rel, run, sha, short, signature)
import datetime as dt
import csv, json, math, statistics, wave, os, tempfile, re
from collections import Counter
from contextlib import closing

LABEL={"todo":"to listen","ok":"passed","fix":"to fix","hold":"on hold","again":"changed, re-listen"}

# Roles are read in either language and handled in English.
ROLES={"自述":"narration","对白":"dialogue"}
# Signatures keep the Chinese spelling, so verdicts logged on earlier Chinese cue sheets stay valid.
SIGNED={en:zh for zh,en in ROLES.items()}
# Column names of the older cue table, in the order of the fields i, ch, who, role, code, a, b, line.
FIELDS=("i","ch","who","role","code","a","b","line")
COLUMNS=(("条号","部与章","人物","类型","选条","开口","收声","稿件"),
         ("Line","Part and chapter","Speaker","Type","Take","Start","End","Text"))
HEADS=dict(zip(FIELDS,zip(COLUMNS[1],COLUMNS[0])))
# Every spelling of a third-person narrator is one speaker when looking someone up by name.
NARRATOR=("narrator","旁白","叙述者")
# Automatic flags are stored as codes. Each code: the English shown, then the Chinese wording found in older indexes.
FLAGS={"clipping":("clipping","触顶"),
       "near_silent":("very faint or silent","极弱或静音"),
       "long_pause":("long pause inside the line","句内停顿较长"),
       "level_off":("level off for this speaker and type","同角同类电平偏离"),
       "same_speaker_switch":("same speaker, narration/dialogue switch","同人转叙述或对白"),
       "tone_jump":("tone jump between lines","相邻频段差较大"),
       "level_jump":("level jump between lines","相邻电平差较大"),
       "tight_reply":("very tight pickup","接话很紧")}
OLD_FLAGS={text:key for key,texts in FLAGS.items() for text in texts}

def norm_role(value):
    text=str(value)
    key=text.strip()
    key=ROLES.get(key,key.lower())
    return key if key in SIGNED else text

def norm_who(value):
    key=str(value).strip().lower()
    return NARRATOR[0] if key in NARRATOR else key

def flag_text(row):
    return ", ".join(FLAGS[k][0] if k in FLAGS else k for k in row["flags"])

def load_index(path,default=None):
    """An index as stored, with flags written out in words by an older version turned into codes."""
    idx=load(path,default)
    for r in idx.get("rows",[]):r["flags"]=[OLD_FLAGS.get(x,x) for x in r["flags"]]
    return idx

def seconds(value):
    t=0.
    for num in str(value).replace(",",".").split(":"):
        t=t*60+float(num)
    if not math.isfinite(t) or t<0:raise ValueError("Invalid number of seconds")
    return t

def table_columns(head,name):
    """Which column holds which field. English, Chinese and internal names may be mixed."""
    keys=[" ".join(c.split()).lower() for c in head]
    alias={k:k for k in FIELDS if k!="line"}
    for k,names in HEADS.items():alias.update((x.lower(),k) for x in names)
    # "line" is the line number in the English header and the text among the internal names.
    # It is the text only next to an "i" column and when no other column holds the text.
    if "i" in keys and not any(x.lower() in keys for x in HEADS["line"]):alias["line"]="line"
    found={}
    for j,key in enumerate(keys):
        k=alias.get(key)
        if k is None:continue
        if k in found:raise ValueError(f"{name}: Duplicate column: {HEADS[k][0]} ({HEADS[k][1]}): {head[found[k]]!r} and {head[j]!r}")
        found[k]=j
    lost=[f"{HEADS[k][0]} ({HEADS[k][1]})" for k in FIELDS if k!="code" and k not in found]
    if lost:raise ValueError(f"{name}: Missing column: "+", ".join(lost))
    return found

def read_table(path):
    try:
        with path.open(encoding="utf-8-sig",newline="") as f:
            data=[r for r in csv.reader(f) if r]
    except csv.Error as e:raise ValueError(f"{path.name}: not a readable CSV: {e}")
    if not data:return []
    where=table_columns(data[0],path.name)
    return [{k:r[j] if j<len(r) else "" for k,j in where.items()} for r in data[1:]]

def check_cue(x,place,ids,table=False):
    """Line number, speaker, role, text and chapter of one cue. Nothing is guessed or rounded.
    `ids` collects the numbers already seen; `table` allows the number to be text, as every CSV cell is."""
    if not isinstance(x,dict):raise ValueError(f"{place}: not an object with fields")
    lost=[k for k in ("i","ch","who","role","line") if k not in x]
    if lost:raise ValueError(f"{place}: missing "+", ".join(lost))
    shown=lambda k:HEADS[k][0] if table else k      # name the field the way the file does
    rid=x["i"]
    if table and re.fullmatch("[0-9]+",rid.strip()):rid=int(rid)
    if type(rid) is not int or rid<=0:raise ValueError(f"{place}: the line number must be a positive integer, not {short(json.dumps(rid,ensure_ascii=False),40)}")
    if rid in ids:raise ValueError(f"{place}: line number {rid} is used twice")
    ids.add(rid)
    row=dict(i=rid)
    for k in ("ch","who","role","line"):
        v=x[k]
        if k=="ch" and type(v) is int:v=str(v)      # chapters are plain numbers in script.json
        if not isinstance(v,str) or not v.strip():
            raise ValueError(f"{place}, line {rid}: {shown(k)} must be non-empty text"+(" or a whole number" if k=="ch" else "")+f", not {short(json.dumps(v,ensure_ascii=False),40)}")
        row[k]=v
    row["role"]=norm_role(row["role"])
    if row["role"] not in SIGNED:
        raise ValueError(f"{place}, line {rid}: {shown('role')} must be narration or dialogue (自述 or 对白), not {short(x['role'],40)!r}")
    return row

def read_cues(path):
    table=path.suffix.lower()==".csv"
    if table:data=read_table(path)
    else:
        doc=load(path)
        if isinstance(doc,dict) and "subs" in doc and "rows" not in doc:
            raise ValueError("This is a table of video frames. To index sound, use the cues.json that belongs to the voice master, or a line-by-line listening CSV.")
        data=doc["rows"] if isinstance(doc,dict) else doc
    if not isinstance(data,list) or not data:raise ValueError("The cue sheet must not be empty")
    ids=set()
    for n,x in enumerate(data,1):
        for names in COLUMNS:
            if isinstance(x,dict) and names[0] in x:
                x={k:x[name] for k,name in zip(FIELDS,names) if name in x}
                break
        row=check_cue(x,f"{path.name}, entry {n}",ids,table)
        times=[]
        for k in ("a","b"):
            try:times.append(seconds(x.get(k)))
            except ValueError:raise ValueError(f'{path.name}, entry {n}, line {row["i"]}: {HEADS[k][0] if table else k} is not a time in seconds: {short(x.get(k),40)}')
        a,b=times
        if b<=a:raise ValueError(f'{path.name}, entry {n}, line {row["i"]}: the end must come after the start')
        row.update(code=str(x.get("code","")),a=a,b=b)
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
    if peak>=.999:flags.append("clipping")
    if not active.any() or peak<.001:
        return -120.,0.,0.,["near_silent"]+flags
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
            raise ValueError("Use a mono or stereo PCM16 WAV copy of the voice master, 12 kHz or higher")
        last=0
        for r in rows:
            a,b=[round(hz*r[k]) for k in ("a","b")]
            if a<last or b<=a or b>n:
                raise ValueError(f'S{r["i"]} overlaps the previous line, is out of order, or runs past the voice master. Check the seconds and the zero point. For several tracks, build a separate table for each voice.')
            fp.setpos(a); raw=fp.readframes(b-a)
            if len(raw)!=2*ch*(b-a):raise ValueError("The WAV length does not match its samples")
            r["rms"],r["tilt"],r["sil"],r["flags"]=measure(raw,ch,hz)
            r["own"]=signature([SIGNED.get(r[k],r[k]) if k=="role" else r[k] for k in ("i","ch","who","role","line","code")]+[hz,ch,hashlib.sha256(raw).hexdigest()])
            r["left"],r["right"]=a,b
            last=b
        groups={}
        for r in rows:groups.setdefault((r["who"],r["role"]),[]).append(r["rms"])
        for j,r in enumerate(rows):
            notes=r["flags"]
            score=100*len(notes)
            if r["sil"]>=.9:
                notes.append("long_pause");score+=15
            group=groups[r["who"],r["role"]]
            dev=abs(r["rms"]-statistics.median(group))
            if len(group)>=4 and dev>=3.5:
                score+=20;notes.append("level_off")
            if j:
                p=rows[j-1]
                if p["who"]==r["who"] and p["ch"]==r["ch"]:
                    if p["role"]!=r["role"]:
                        score+=22;notes.append("same_speaker_switch")
                    if abs(p["tilt"]-r["tilt"])>=7:
                        score+=12;notes.append("tone_jump")
                    if abs(p["rms"]-r["rms"])>=4:
                        score+=15;notes.append("level_jump")
                if p["ch"]==r["ch"] and r["a"]-p["b"]<.06:
                    notes.append("tight_reply");score+=8
            # What is reviewed includes the line before and after, the gaps between them and the audio at the joins.
            # Shifting a whole passage does not by itself trigger a re-listen.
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
    if not (wav.is_file() and cues.is_file()):raise ValueError("Recording or cue sheet not found")
    ws,cs=props(wav),props(cues)
    w,c=sha(wav),sha(cues)
    prev=load_index(base/"current.json",{})
    version=signature([w,c,"review-v1"])
    if prev.get("version")==version:
        list(read_cues(cues))       # an index made by an older version may rest on cues that are no longer accepted
        idx=prev
    else:
        rows,n,hz,ch=analyze(wav,cues)
        idx=dict(version=version,wav_sha=w,cues_sha=c,hz=hz,n=n,channels=ch,rows=rows)
    if (ws,cs)!=(props(wav),props(cues)):raise ValueError("The input files are still changing. Wait until they are fully written, then index again.")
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
        writer.writerow(["Line","Chapter","Speaker","Type","Start s","End s","Take","Status","Listener note","Automatic flags","Active RMS dBFS","High/low band ratio dB","Longest quiet stretch s"])
        for r in idx["rows"]:
            st=state(r,rec);last=rec["items"].get(str(r["i"]),{})
            note=("Earlier version: " if st=="again" else "")+last.get("note","")
            cells=[r["i"],r["ch"],r["who"],role_name(r),r["a"],r["b"],r["code"]]+[LABEL[st],note,flag_text(r),r["rms"],r["tilt"],r["sil"]]
            writer.writerow(["'"+z if isinstance(z,str) and z.lstrip().startswith(("=","+","-","@")) else z for z in cells])
    os.replace(f.name,base/"todo.csv")

def role_name(r):
    return norm_role(r["role"])

def queue(idx,record,who=None,ch=None,role=None,only=None):
    role=role and norm_role(role)
    who=who and norm_who(who)
    priority={"again":0,"todo":1,"fix":2,"hold":3,"ok":4}
    selected=[]
    for r in idx["rows"]:
        st=state(r,record)
        if (who and who!=norm_who(r["who"])) or (ch and ch!=r["ch"]) or (role and role!=role_name(r)):continue
        if st not in ([only] if only else ["again","todo"]):continue
        selected.append(r)
    return sorted(selected,key=lambda r:(priority[state(r,record)],-r["score"],r["a"]))

def brief(parent):
    base=parent/"review"
    idx=load_index(base/"current.json")
    if not fresh(base,idx):
        print("The voice master or cue sheet has changed. Run index again; the old counts no longer apply.")
        return
    rec=decisions(base);cnt=Counter(state(t,rec) for t in idx["rows"])
    top=queue(idx,rec)[:3]
    print(f'Re-listen, lines: {len(idx["rows"])} | '+" · ".join(f"{v} {cnt[k]}" for k,v in LABEL.items()))
    print("Listen first:", " ".join(f'S{r["i"]:03d}' for r in top) or "nothing new",
          "| To fix:", " ".join(f'S{r["i"]:03d}' for r in queue(idx,rec,only="fix")[:3]) or "none")
    pos=rec["walk"].get(idx["version"],0)
    print(f'Full listen-through: at {pos/idx["hz"]:.1f} of {idx["n"]/idx["hz"]:.1f} s. Spot checks and the full listen-through are logged separately.')


def pick(idx,i):
    for pos,r in enumerate(idx["rows"]):
        if r["i"]==i:return pos,r
    raise ValueError(f"No line number {i}")

def label(row,rec):
    s=state(row,rec)
    flags=flag_text(row) or "no flags"
    note=rec["items"].get(str(row["i"]),{}).get("note","")
    note=("(earlier version) " if s=="again" else "")+note
    return (f'S{row["i"]:03d} {row["a"]:.2f}–{row["b"]:.2f}s '
            f'{short(row["who"],12)}·{short(role_name(row),10)} {LABEL[s]} {short(flags,100)} '
            f'{short(row["line"],38)} '+short(note,38)).rstrip()

def segment(idx,pos,seconds,offset):
    rows,hz=idx["rows"],idx["hz"]
    r=rows[pos];a,b=r["left"],r["right"]
    size=round(seconds*hz)
    if offset:
        lo=a+round(offset*hz)
        if lo>=b:raise ValueError("The offset is past the end of this line")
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
    if len(pcm)!=2*idx["channels"]*(hi-lo):raise ValueError("The clip could not be read in full")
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
        if args.ab or args.offset:raise ValueError("--walk cannot be combined with --ab or --offset")
        lo=rec["walk"].get(version,0)
        if lo>=idx["n"]:
            print("This version has been listened through to the last sample. Verdicts on single lines are counted separately.");return
        hi=min(idx["n"],lo+hz*args.seconds)
        rows=[r for r in idx["rows"] if r["left"]<hi and r["right"]>lo]
        print("This stretch covers",short(" ".join(f'S{r["i"]:03d}' for r in rows),95) or "a pause")
        name="walk"
    else:
        pos,r=pick(idx,args.id)
        lo,hi=segment(idx,pos,args.seconds,args.offset)
        for t in idx["rows"][max(0,pos-1):pos+2]:
            if t["left"]<hi and t["right"]>lo:
                print(("▶ " if t is r else "  ")+label(t,rec))
        if r["left"]<lo or r["right"]>hi:print("This clip holds only part of the target line. Use --offset to hear it in parts; to pass the whole line, cover it with listen --walk.")
        if args.ab:
            prev=load_index(base/"previous.json")
            p,old=pick(prev,args.id)
            if any(norm_role(old[k])!=norm_role(r[k]) if k=="role" else old[k]!=r[k] for k in ("who","role","line")):
                raise ValueError("In the previous version this line number has different text, speaker or role. Check the two separately.")
            if not fresh(base,prev,True):raise ValueError("The source files of the previous version have changed or are missing, so they cannot be used for comparison.")
            l,h=segment(prev,p,args.seconds,args.offset)
            print("A previous version")
            output_clip(base,prev,"a-"+prev["version"][:12]+f'-{l}-{h}',l,h)
            print("B this version")
        name=f's{args.id:03d}'
    ticket=dict(version=version,i=args.id,lo=lo,hi=hi,walk=args.walk,
                before=rec["items"].get(str(args.id),{}).get("time",""))
    token=signature(ticket)[:16]
    path=output_clip(base,idx,f"{name}-{token}",lo,hi)
    dump(path.with_suffix(".json"),ticket)
    print("After listening, log it with --ticket",token)

def record(base,idx,rec,args):
    if not re.fullmatch(r"[0-9a-f]{16}",args.ticket):raise ValueError("Invalid ticket")
    found=list((base/"clips").glob("*-"+args.ticket+".json"))
    if len(found)!=1:raise ValueError("No clip for this ticket. Run listen again.")
    t=load(found[0])
    if signature(t)[:16]!=args.ticket or idx["version"]!=t["version"]:
        raise ValueError("This clip is out of date. Run listen again.")
    now=clock();version=idx["version"]
    if args.action=="heard":
        if not t["walk"] or rec["walk"].get(version,0)!=t["lo"]:
            raise ValueError("This needs the clip at the current listen-through position")
        rec["walk"][version]=t["hi"]
        entry=dict(action="heard",lo=t["lo"],hi=t["hi"])
        print(f'Listened through to {t["hi"]/idx["hz"]:.3f} s')
    else:
        if t["walk"] or t["i"]!=args.id:raise ValueError("The clip does not match this line number")
        _,r=pick(idx,args.id)
        if t["before"]!=rec["items"].get(str(args.id),{}).get("time",""):
            raise ValueError("The verdict on this line has changed since. Run listen again.")
        if args.state in ("fix","hold") and not args.note.strip():raise ValueError("Give the reason for fix or hold in --note")
        if args.state=="ok" and (t["lo"]>r["left"] or t["hi"]<r["right"]) and rec["walk"].get(version,0)<r["right"]:
            raise ValueError("The clip does not cover the whole line. Listen through this stretch in full first.")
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
    role=args.role and norm_role(args.role)
    rows=[r for r in idx["rows"] if norm_who(r["who"])==norm_who(args.who) and
          (not role or role==role_name(r))]
    if args.ids:
        if not 2<=len(set(args.ids))==len(args.ids)<=args.max_items:raise ValueError(f"Give 2–{args.max_items} different line numbers, or raise the limit with --max-items (the default is 4)")
        by_id={r["i"]:r for r in rows}
        if not all(i in by_id for i in args.ids):raise ValueError("Check the speaker, type and line numbers. This command compares lines of one speaker only.")
        rows=[by_id[i] for i in args.ids]
    else:
        if len(rows)<2:raise ValueError("At least two recorded lines by the same speaker are needed")
        rows=[rows[i] for i in sorted({0,(len(rows)-1)//2,len(rows)-1} if args.max_items>2 else {0,len(rows)-1})]
    hz=idx["hz"];ch=idx["channels"];pad=round(.38*hz)
    def bounds(r):
        j,_=pick(idx,r["i"])
        lo=idx["rows"][j-1]["right"] if j else 0
        hi=idx["rows"][j+1]["left"] if j+1<len(idx["rows"]) else idx["n"]
        return max(lo,r["left"]-round(.07*hz)),min(hi,r["right"]+round(.12*hz))
    tail=round(.32*hz)
    n=sum(b-a for a,b in map(bounds,rows))+pad*(len(rows)-1)+tail
    if n>args.max_seconds*hz:raise ValueError(f"{n/hz:.1f} seconds, over the limit of {args.max_seconds} (the default is 20). Use --ids to pick two or three shorter lines, or raise the limit with --max-seconds.")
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
    print(f"Back-to-back listen at original level: {n/hz:.2f}s, with 0.38s inserted between lines. For comparing voices only; it does not count towards the full listen-through.",out)

def main():
    p=argparse.ArgumentParser(description=__doc__);project_arg(p)
    sub=p.add_subparsers(dest="action",required=True)
    first=sub.add_parser("index")
    for key in ("wav","cues"):first.add_argument("--"+key,type=Path,required=True)
    sub.add_parser("status")
    n=sub.add_parser("next")
    n.add_argument("--state",choices=LABEL)
    for key in ("who","chapter","role"):n.add_argument("--"+key)
    n.add_argument("--limit",type=int,choices=range(1,6),default=3,help="how many lines to show at a time, default 3")
    c=sub.add_parser("compare",help="put a few lines of one speaker back to back in one clip")
    c.add_argument("--who",required=True)
    c.add_argument("--ids",nargs="+",type=int,help="line numbers of this speaker, from 2 to --max-items; if not given, the first, the middle and the last line")
    c.add_argument("--role")
    c.add_argument("--max-items",type=int,default=4,help="most lines in one clip, default 4; raise it when more have to be heard side by side")
    l=sub.add_parser("listen",help="cut a clip around one line, or the next stretch of the full listen-through")
    group=l.add_mutually_exclusive_group(required=True)
    group.add_argument("id",type=int,nargs="?")
    group.add_argument("--walk",action="store_true")
    l.add_argument("--offset",type=seconds,default=0)
    l.add_argument("--seconds",type=int,help="length of the clip in whole seconds, default 16; not more than --max-seconds")
    l.add_argument("--ab",action="store_true")
    for s in (c,l):s.add_argument("--max-seconds",type=int,default=20,help="longest clip allowed, in whole seconds, default 20; raise it when a longer stretch has to be heard in one piece")
    m=sub.add_parser("mark")
    m.add_argument("id",type=int);m.add_argument("state",choices=["ok","fix","hold"])
    m.add_argument("--note",default="")
    for s in (m,sub.add_parser("heard")):s.add_argument("--ticket",required=True)
    args=p.parse_args()
    if args.action in ("compare","listen") and args.max_seconds<1:p.error("--max-seconds must be at least 1")
    if args.action=="compare" and args.max_items<2:p.error("--max-items must be at least 2")
    if args.action=="listen":
        if args.seconds is None:args.seconds=min(16,args.max_seconds)
        if not 1<=args.seconds<=args.max_seconds:p.error(f"--seconds must be from 1 to {args.max_seconds}; raise the default limit with --max-seconds")
    base=folder(args.project.expanduser().resolve())/"review"
    if args.action=="status":return brief(base.parent)
    with lock(base):
        if args.action=="index":
            try:return index(base,args)
            except (EOFError,wave.Error) as e:raise ValueError(f"Cannot read the WAV: {e}")
        idx=load_index(base/"current.json");rec=decisions(base)
        if not fresh(base,idx,args.action in ["mark","heard","listen","compare"]):raise ValueError("The input has changed. Run index again.")
        if args.action=="next":
            q=queue(idx,rec,args.who,args.chapter,args.role,args.state)
            for row in q[:args.limit]:print(label(row,rec))
            print("Lines matching this filter:",len(q))
        elif args.action=="compare":compare(base,idx,args)
        elif args.action=="listen":listen(base,idx,rec,args)
        else:record(base,idx,rec,args)

if __name__=="__main__":
    run(main)
