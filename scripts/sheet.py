"""Contact sheets: put many shots on a few small images for a quick look; enlarge the doubtful ones. Cut strips: the pictures on both sides of every cut, with the words spoken at that moment."""
from project import argparse, Path, dump, folder, load, project_arg, rel, run
from film import check, command, probe
from prep import many, number, table, whole
import datetime as dt
import json, math, os, re, shutil, tempfile, unicodedata
from fractions import Fraction
try:
    if os.environ.get("BOOK_FILM_NO_PILLOW"):raise ImportError      # for tests: force the branch without Pillow
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    Image=None

FONTS=("/System/Library/Fonts/Hiragino Sans GB.ttc","/System/Library/Fonts/PingFang.ttc",
       "/System/Library/Fonts/STHeiti Medium.ttc","/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
       "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc","C:/Windows/Fonts/msyh.ttc")
# For lines without Chinese: the Chinese fonts lack some accented letters, such as ï
LATIN_FONTS=("/System/Library/Fonts/Helvetica.ttc","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","C:/Windows/Fonts/arial.ttf")

def locate(root,path):
    """Look for a relative path in the project root first, then in the current directory."""
    path=path.expanduser()
    for p in (root/path,path):
        if p.is_file():return p.resolve()
    raise ValueError(f"{path} not found")

def size(text):
    m=re.fullmatch(r"(\d+)[xX×](\d+)",text)
    check(bool(m) and all(64<=int(v)<=3840 for v in m.groups()),"Write --cell as 640x360, each side 64–3840")
    return int(m[1]),int(m[2])

def pick(shots,expr):
    if not expr:return shots
    def lead(i):
        """The number a shot id starts with: 75 for 75 and for "75-listen", None for an id with no number in front."""
        m=re.match(r"\d+",str(i));return int(m[0]) if m else None
    want=set()
    for part in re.split(r"[,，]",expr):
        named={s["id"] for s in shots if type(s["id"])==str and s["id"]==part.strip()}
        if named:want|=named;continue
        m=re.fullmatch(r"\s*(\d+)(?:\s*-\s*(\d+))?\s*",part)
        check(m,"Write --shots as 1-20,35, or give a shot id exactly as the timeline writes it")
        a,b=int(m[1]),int(m[2] or m[1])
        hit={s["id"] for s in shots if lead(s["id"]) is not None and a<=lead(s["id"])<=b}
        check(hit,f"The timeline has no shot {part.strip()}")
        want|=hit
    return [s for s in shots if s["id"] in want]

def frames(v,low=0):
    return type(v)==int and v>=low

def seconds(v):
    return type(v) in (int,float) and math.isfinite(v)

def timeline(file,words=False):
    """Read timeline.json and check the parts used here, so that a broken one is named instead of failing halfway;
    subs are checked only when the words are used. Returns the plan, the frame rate as a fraction and the total frame count (without "frames", the end of the last shot)."""
    try:plan=load(file)
    except (json.JSONDecodeError,UnicodeDecodeError) as e:raise ValueError(f"{file.name} cannot be read as JSON: {e}") from None
    bad=lambda msg:f"{file.name} has the wrong structure: {msg}"
    check(isinstance(plan,dict),bad("it must be an object"))
    try:fps=Fraction(str(plan.get("fps")))
    except (ValueError,ZeroDivisionError):fps=0
    check(fps>0,bad("fps must be a positive number"))
    shots=plan.get("shots")
    check(isinstance(shots,list) and shots,bad("shots must be a list with at least one shot"))
    for k,s in enumerate(shots,1):
        check(isinstance(s,dict),bad(f"shots, entry {k} must be an object"))
        check(type(s.get("id"))==int or isinstance(s.get("id"),str) and s["id"].strip(),bad(f"shots, entry {k} has no id"))
        check(frames(s.get("a")) and frames(s.get("b")) and s["a"]<s["b"],f"Shot {s['id']} has a wrong frame range")
        check(s.get("path") is None or isinstance(s["path"],str),bad(f"shot {s['id']}: path must be text"))
    total=plan.get("frames",max(s["b"] for s in shots))
    check(frames(total,1),bad("frames must be a positive whole number"))
    for s in shots:check(s["b"]<=total,f"Shot {s['id']} has a wrong frame range: it ends at frame {s['b']}, the timeline has {total}")
    if not words:return plan,fps,total
    subs=plan.get("subs",[])
    check(isinstance(subs,list),bad("subs must be a list"))
    for k,x in enumerate(subs,1):
        check(isinstance(x,dict),bad(f"subs, entry {k} must be an object"))
        voice=(x.get("voiceA"),x.get("voiceB"));a,b=voice if None not in voice else (x.get("a"),x.get("b"))
        check(seconds(a) and seconds(b) and a<=b,bad(f"subs, entry {k} needs voiceA and voiceB in seconds, or a and b in frames"))
        check(isinstance(x.get("line"),str),bad(f"subs, entry {k}: line must be text"))
        check(x.get("who") is None or isinstance(x["who"],str),bad(f"subs, entry {k}: who must be text"))
    return plan,fps,total

def match(movie,fps,total,anyway):
    """Refuse a film that does not belong to the timeline: with another length, shot numbers point at the wrong pictures."""
    data=probe(movie,"-select_streams","v:0","-show_entries","stream=avg_frame_rate,nb_frames,duration:format=duration");info=data["streams"]
    check(info,"The film has no video stream")
    check(info[0]["avg_frame_rate"]!="0/0" and Fraction(info[0]["avg_frame_rate"])==fps,"The film and the timeline have different frame rates, so the times would be wrong")
    count=whole(info[0].get("nb_frames"))
    if not count:       # some containers do not store a frame count
        length=number(info[0].get("duration")) or number(data.get("format",{}).get("duration"))
        count=round(length*fps) if length else None
    if not count or count==total:return
    check(anyway or abs(count-total)<=fps,f"The film has {count} frames and the timeline {total}: more than one second apart, so they are probably different versions. If you still want the images, add --allow-mismatch")
    print(f"Note: the film has {count} frames and the timeline {total}; shot numbers may be off")

def clock(sec):
    return f"{int(sec)//60}:{int(sec)%60:02d}"

def either(ns):
    """Bracket in pairs: ffmpeg rejects an expression that is too long or nested too deeply."""
    if len(ns)==1:return f"eq(n\\,{ns[0]})"
    k=len(ns)//2
    return f"({either(ns[:k])}+{either(ns[k:])})"

def grab(movie,wanted,fps,cell,tmp):
    """Get all wanted frames in one decode and return frame number → image. Seeks near the first frame and stops when all are taken."""
    first=wanted[0];w,h=cell
    expr=either([n-first for n in wanted])
    vf=f"select={expr},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
    seek=["-ss",f"{(first-.5)/fps:.6f}"] if first else []
    def go(*mode):
        command("ffmpeg","-nostdin","-v","error","-y",*seek,"-i",movie,"-map","0:v:0","-an","-vf",vf,
                *mode,"-frames:v",len(wanted),tmp/"f%05d.png")
    try:go("-fps_mode","passthrough")
    except ValueError as e:
        if "fps_mode" not in str(e):raise
        go("-vsync","0")        # ffmpeg before 5.1
    files=sorted(tmp.glob("f*.png"))
    check(len(files)==len(wanted),f"Got only {len(files)} of {len(wanted)} frames; the film may be shorter than the timeline")
    return dict(zip(wanted,files))

def font(px,fonts=FONTS):
    for f in fonts:
        if Path(f).is_file():
            try:return ImageFont.truetype(f,px)
            except OSError:pass
    try:return ImageFont.load_default(px)
    except TypeError:return ImageFont.load_default()

def paste(cells,cols,cell,target):
    w,h=cell;face=font(max(14,h//16))
    page=Image.new("RGB",(w*min(cols,len(cells)),h*math.ceil(len(cells)/cols)))
    draw=ImageDraw.Draw(page);pad=max(4,h//60)
    for k,c in enumerate(cells):
        x,y=k%cols*w,k//cols*h;label=c["label"]
        if c["image"]:
            with Image.open(c["image"]) as im:page.paste(ImageOps.pad(im.convert("RGB"),cell),(x,y))
        else:draw.rectangle((x,y,x+w-1,y+h-1),fill=(96,96,96))
        l,t,r,b=draw.textbbox((x+2*pad,y+pad),label,font=face)
        draw.rectangle((x,y,r+2*pad,b+pad),fill=(0,0,0))
        draw.text((x+2*pad,y+pad),label,font=face,fill=(255,255,255))
        draw.rectangle((x,y,x+w-1,y+h-1),outline=(40,40,40))
    page.save(target,quality=88)

def tile(cells,cols,target,tmp):
    box=tmp/"tile"
    shutil.rmtree(box,ignore_errors=True);box.mkdir()
    for k,c in enumerate(cells):shutil.copyfile(c["image"],box/f"{k:03d}.png")
    grid=f"tile={min(cols,len(cells))}x{math.ceil(len(cells)/cols)}"
    command("ffmpeg","-nostdin","-v","error","-y","-framerate","1","-i",box/"%03d.png","-vf",grid,
            "-frames:v","1","-update","1","-q:v","3",target)

def output(root,name):
    if not name:return None     # named by claim() when there is something to write
    check(name==Path(name).name and name not in (".","..") and "\\" not in name,"--name takes a single folder name")
    out=folder(root)/"sheets"/name
    check(out.resolve().is_relative_to(root),"The contact sheet folder points outside the project")
    check(not out.exists() or (out.is_dir() and not any(out.iterdir())),f"Contact sheets named {name} already exist; use another --name")
    return out

def claim(root,out):
    """Make the output folder. A default name that is taken, even by a run started in the same second, gets -2, -3 and so on."""
    if out:out.mkdir(parents=True,exist_ok=True);return out
    base=folder(root)/"sheets";name=dt.datetime.now().strftime("%Y%m%d-%H%M%S");n=1
    check(base.resolve().is_relative_to(root),"The contact sheet folder points outside the project")
    base.mkdir(parents=True,exist_ok=True)
    while True:
        out=base/(name if n==1 else f"{name}-{n}")
        try:out.mkdir();return out
        except FileExistsError:n+=1

def sheets(root,out,cells,cols,per,cell,tmp,about):
    out=claim(root,out);pages=[];note=[]
    for n,k in enumerate(range(0,len(cells),per),1):
        part=cells[k:k+per];target=out/f"sheet-{n:02d}.jpg"
        paste(part,cols,cell,target) if Image else tile(part,cols,target,tmp)
        pages.append(dict(file=target.name,cells=[c["info"] for c in part]))
        note+=[target.name]+[f"  row {j//cols+1}, cell {j%cols+1}  {c['label']}" for j,c in enumerate(part)]
    dump(out/"index.json",dict(**about,sheets=pages))
    if not Image:(out/"index.txt").write_text("\n".join(note)+"\n",encoding="utf-8")
    for p in pages[:12]:print(rel(out/p["file"],root))
    if len(pages)>12:print(f"… {len(pages)} sheets in all, the rest are in the same folder")
    print(f"{many(len(pages),'sheet')}, {many(len(cells),'cell')}; "+("each cell shows its shot number and time" if Image else "Pillow is not installed, so the images have no labels: see index.txt in the same folder"))

def from_movie(root,args):
    out=output(root,args.name)
    file,movie=locate(root,args.plan),locate(root,args.movie)
    plan,fps,total=timeline(file);match(movie,fps,total,args.allow_mismatch)
    cells=[]
    for s in pick(plan["shots"],args.shots):
        a,b=s["a"],s["b"];mid=(a+b)//2
        if args.action=="zoom":points=[dict(mid=mid,a=a,b=b-1)[args.frame]]
        elif args.points=="mid":points=[mid]
        else:points=sorted(min(max(v,a),b-1) for v in (a+2,mid,b-3))
        for n in points:
            sec=float(n/fps)
            cells.append(dict(n=n,label=f"#{s['id']} {clock(sec)}",info=dict(shot=s["id"],frame=n,seconds=round(sec,2))))
    if args.action=="zoom":cols,per=2,4
    else:
        cols=3 if args.points=="three" else args.cols
        per=args.cols*cols      # three: one group per row, --cols is the number of groups per sheet
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);cell=size(args.cell)
        got=grab(movie,sorted({c["n"] for c in cells}),float(fps),cell,t)
        for c in cells:c["image"]=got[c["n"]]
        sheets(root,out,cells,cols,per,cell,t,dict(kind=args.action,plan=rel(file,root),movie=rel(movie,root)))

def board(root,args):
    check(Image,"Pillow is required")
    out=output(root,args.name)
    file=locate(root,args.shots);cells=[]
    for x in table(file,"Shot,Est seconds,Base image"):
        image=root/x["Base image"] if x["Base image"] else None
        ready=bool(image and image.is_file());sec=number(x["Est seconds"])
        label=f"#{x['Shot']} "+("" if ready else "no image ")+(f"{sec:g} s" if sec is not None else "")
        cells.append(dict(image=image if ready else None,label=label.strip(),
                          info={"shot":whole(x["Shot"]) or x["Shot"],"est seconds":sec,"base image":x["Base image"] if ready else ""}))
    check(cells,"The shot list is empty")
    sheets(root,out,cells,args.cols,args.cols**2,size(args.cell),None,dict(kind="board",shots=rel(file,root)))
    empty=[str(c["info"]["shot"]) for c in cells if not c["image"]]
    if empty:print(f"No image for {many(len(empty),'shot')}: "+", ".join(empty[:20])+("…" if len(empty)>20 else ""))

def spoken(subs,fps,t):
    """What is being said at second t: the line under way, the one before and the one after, each as (start, end, entry of subs) or None."""
    def span(s):
        a,b=s.get("voiceA"),s.get("voiceB")
        return (a,b) if a is not None and b is not None else (s["a"]/fps,s["b"]/fps)
    rows=sorted(((*span(s),s) for s in subs),key=lambda r:r[:2])
    now=next((r for r in rows if r[0]<=t<r[1]),None)
    before=[r for r in rows if r[1]<=t];after=[r for r in rows if r[0]>t]
    return now,max(before,key=lambda r:r[1],default=None),(after[0] if after else None)

def said(r):
    who=(r[2].get("who") or "").strip()
    return (who+": " if who else "")+f'"{r[2]["line"].strip()}"'

CJK="\u2e80-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef"
TOKENS=re.compile(rf"\s+|[^\s{CJK}]+|[{CJK}][，。、；：？！）」』》】”’…]*")

def wrap(draw,text,face,width):
    """Break a line to fit: between words in English, between characters in Chinese, never before a closing mark.
    A single word wider than the line is broken where it must be."""
    fits=lambda t:draw.textlength(t,font=face)<=width
    lines=[];line=""
    for token in TOKENS.findall(text):
        if fits((line+token).rstrip()):line+=token;continue
        if line.strip():lines.append(line.rstrip())
        line=token.lstrip()
        while not fits(line):
            k=next((k for k in range(len(line),1,-1) if fits(line[:k])),1)
            if k==len(line):break
            lines.append(line[:k]);line=line[k:]
    return lines+[line.rstrip()] if line.strip() else lines

def strip(root,args):
    """Cut strips: when the words arrive, is the picture there. Works once the picture is locked, from the base images
    in the timeline; with --movie, from the real frames on both sides of each cut."""
    check(Image,"Pillow is required")
    out=output(root,args.name)
    file=locate(root,args.plan);plan,fps,total=timeline(file,True);rate=float(fps)
    shots=sorted(plan["shots"],key=lambda s:s["a"])
    check(len(shots)>1,"The timeline has fewer than two shots, so there is no cut")
    keep=[s["id"] for s in pick(shots,args.shots)]
    cuts=[(p,n) for p,n in zip(shots,shots[1:]) if n["id"] in keep]
    check(cuts,"There is no cut into the chosen shots")
    movie=locate(root,args.movie) if args.movie else None
    w,h=size(args.cell);face=font(max(16,h//14));px=max(14,h//18);small,latin=font(px),font(px,LATIN_FONTS+FONTS)
    rows=[];inside=[]
    for p,n in cuts:
        f=n["a"];t=f/rate
        now,before,after=spoken(plan.get("subs",[]),rate,t)
        info=dict(before=p["id"],after=n["id"],frame=f,second=round(t,3),inside_line=bool(now))
        if now:
            text=[f"Cut inside a line, {t-now[0]:.2f} s after it starts and {now[1]-t:.2f} s before it ends",said(now)]
            info.update(line=now[2].get("i"),since_start=round(t-now[0],3),until_end=round(now[1]-t,3));inside.append(n["id"])
        else:
            text=[]
            if before:text.append(f"Previous, ended {t-before[1]:.2f} s before: {said(before)}");info.update(previous=before[2].get("i"),since_end=round(t-before[1],3))
            if after:text.append(f"Next, starts {after[0]-t:.2f} s after: {said(after)}");info.update(next=after[2].get("i"),until_start=round(after[0]-t,3))
            text=text or ["No speech before or after"]
        text=[unicodedata.normalize("NFC",v) for v in text]
        rows.append(dict(p=p,n=n,t=t,last=p["b"]-1,first=f,text=text,info=info,font=small if re.search(f"[{CJK}]","".join(text)) else latin))
    if any(r["font"] is small for r in rows) and not any(Path(f).is_file() for f in FONTS):
        print("Note: no Chinese font was found, so Chinese lines may show as boxes; find them by line number in index.json")
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);got={}
        if movie:
            match(movie,fps,total,args.allow_mismatch)
            got=grab(movie,sorted({v for r in rows for v in (r["last"],r["first"])}),rate,(w,h),tmp)
        def picture(shot,frame):
            if movie:return got[frame]
            path=root/shot["path"] if shot.get("path") else None
            return path if path and path.is_file() else None
        ruler=ImageDraw.Draw(Image.new("RGB",(8,8)));step=max(ruler.textbbox((0,0),"Ág",font=v)[3] for v in (small,latin))*5//4
        for r in rows:r["lines"]=[line for part in r["text"] for line in wrap(ruler,part,r["font"],w*2-24)]
        out=claim(root,out);pages=[]
        for k in range(0,len(rows),args.rows):
            part=rows[k:k+args.rows];target=out/f"cuts-{k//args.rows+1:02d}.jpg"
            band=max(len(r["lines"]) for r in part)*step+16
            page=Image.new("RGB",(w*2,(h+band)*len(part)),(24,24,24));draw=ImageDraw.Draw(page)
            for j,r in enumerate(part):
                y=j*(h+band)
                for x,shot,frame,tag in ((0,r["p"],r["last"],"last"),(w,r["n"],r["first"],"first")):
                    src=picture(shot,frame)
                    if src:
                        with Image.open(src) as im:page.paste(ImageOps.pad(im.convert("RGB"),(w,h)),(x,y))
                    else:draw.rectangle((x,y,x+w-1,y+h-1),fill=(96,96,96))
                    label=f"#{shot['id']} {tag}"+(f"  {clock(r['t'])}" if x else "")+("" if src else "  no image")
                    right,bottom=draw.textbbox((x+8,y+6),label,font=face)[2:]
                    draw.rectangle((x,y,right+8,bottom+6),fill=(0,0,0));draw.text((x+8,y+6),label,font=face,fill=(255,255,255))
                draw.line((w,y,w,y+h-1),fill=(24,24,24),width=2)
                for i,line in enumerate(r["lines"]):
                    draw.text((12,y+h+6+i*step),line,font=r["font"],fill=(255,214,120) if r["info"]["inside_line"] else (235,235,235))
            page.save(target,quality=88);pages.append(dict(file=target.name,cuts=[r["info"] for r in part]))
    dump(out/"index.json",dict(kind="cuts",plan=rel(file,root),movie=rel(movie,root) if movie else "",
                               source="film frames" if movie else "base images in the timeline",sheets=pages))
    for p in pages[:12]:print(rel(out/p["file"],root))
    if len(pages)>12:print(f"… {len(pages)} sheets in all, the rest are in the same folder")
    print(f"{many(len(rows),'cut')}, {many(len(pages),'sheet')}; left is the last frame of the shot before, right the first frame of the shot after, below are the words at that moment. Line numbers and seconds are in index.json")
    held=[((s["b"]-s["a"])/rate,str(s["id"])) for s in shots];slow=[i for t,i in held if t>4];top=max(held)
    print(f"Holds in the whole timeline: {len(shots)}, {sum(t for t,_ in held)/len(held):.2f} s on average, the longest {top[0]:.2f} s (shot {top[1]}); past 4 s: {len(slow)}"
          +(" ("+", ".join(slow[:30])+("…" if len(slow)>30 else "")+")" if slow else ""))
    print(f"Cuts inside a line: {len(inside)}"+(" (shot after the cut: "+", ".join(map(str,inside[:30]))+("…" if len(inside)>30 else "")+")" if inside else ""))
    print("It only puts picture and words side by side. Whether the people and things named in the words are in the picture has to be read line by line.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    project_arg(p)
    sub=p.add_subparsers(dest="action",required=True)
    f=sub.add_parser("film",help="take frames from the finished film by the timeline and make contact sheets")
    z=sub.add_parser("zoom",help="enlarge a few shots, 2×2 per sheet")
    b=sub.add_parser("board",help="make contact sheets from the base images in the shot list; no video needed")
    c=sub.add_parser("cuts",help="cut strips: both sides of every cut with the words spoken at that moment; works once the picture is locked")
    c.add_argument("--plan",type=Path,default=Path("work/timeline.json"),help="timeline.json, default work/timeline.json")
    c.add_argument("--movie",type=Path,help="finished film or sample scene; takes the real frames on both sides of the cut. Without it, the base images in the timeline are used")
    c.add_argument("--shots",help="only the cuts into these shots, such as 1-20,35; default all")
    c.add_argument("--rows",type=int,default=4,help="cuts per sheet, 1–8, default 4")
    c.add_argument("--cell",default="640x360",help="size of each picture, default 640x360")
    for q in (f,z,c):q.add_argument("--allow-mismatch",action="store_true",help="go on although the film and the timeline differ in length by more than one second")
    for q in (f,z):
        q.add_argument("--plan",type=Path,required=True,help="timeline.json; a relative path is looked up in the project root first")
        q.add_argument("--movie",type=Path,required=True,help="finished film, MP4; a relative path is looked up in the project root first")
        q.add_argument("--shots",required=q is z,help="shot numbers, such as 1-20,35"+("" if q is z else "; default all"))
    f.add_argument("--points",choices=("mid","three"),default="mid",help="one frame from the middle of each shot, or three from its start, middle and end")
    z.add_argument("--frame",choices=("mid","a","b"),default="mid",help="middle, first (a) or last (b) frame")
    b.add_argument("--shots",type=Path,default=Path("work/board/shots.csv"),help="shot list, default work/board/shots.csv")
    for q in (f,b):
        q.add_argument("--cols",type=int,default=3,help="cols×cols cells per sheet, default 3"+("; with three, the number of groups per sheet" if q is f else ""))
        q.add_argument("--cell",default="640x360",help="cell size, default 640x360")
    z.set_defaults(cell="960x540")
    for q in (f,z,b,c):q.add_argument("--name",help="output folder name, default the date and time, with -2, -3 added if taken")
    args=p.parse_args()
    check(1<=getattr(args,"cols",1)<=8,"--cols must be 1–8")
    check(1<=getattr(args,"rows",1)<=8,"--rows must be 1–8")
    root=args.project.expanduser().resolve()
    check(root.is_dir(),"The project folder does not exist")
    {"board":board,"cuts":strip}.get(args.action,from_movie)(root,args)

if __name__=="__main__":
    run(main)
