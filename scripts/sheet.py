"""联系表：把许多镜头拼成少量小图，快速看一遍；可疑的再放大复看。"""
from project import argparse, Path, dump, folder, load, project_arg, rel, run
from film import check, command, probe
from prep import number, table, whole
import datetime as dt
import math, os, re, shutil, tempfile
from fractions import Fraction
try:
    if os.environ.get("BOOK_FILM_NO_PILLOW"):raise ImportError      # 测试用：强制走无 Pillow 分支
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    Image=None

FONTS=("/System/Library/Fonts/Hiragino Sans GB.ttc","/System/Library/Fonts/PingFang.ttc",
       "/System/Library/Fonts/STHeiti Medium.ttc","/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
       "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc","C:/Windows/Fonts/msyh.ttc")

def locate(root,path):
    """相对路径先按工程根找，再按当前目录找。"""
    path=path.expanduser()
    for p in (root/path,path):
        if p.is_file():return p.resolve()
    raise ValueError(f"找不到 {path}")

def size(text):
    m=re.fullmatch(r"(\d+)[xX×](\d+)",text)
    check(bool(m) and all(64<=int(v)<=3840 for v in m.groups()),"--cell 写成 640x360，每边 64–3840")
    return int(m[1]),int(m[2])

def pick(shots,expr):
    if not expr:return shots
    want=set();ids={s["id"] for s in shots}
    for part in re.split(r"[,，]",expr):
        m=re.fullmatch(r"\s*(\d+)(?:\s*-\s*(\d+))?\s*",part)
        check(m,"--shots 写成 1-20,35")
        a,b=int(m[1]),int(m[2] or m[1])
        hit={i for i in ids if a<=i<=b}
        check(hit,f"排片里没有镜 {part.strip()}")
        want|=hit
    return [s for s in shots if s["id"] in want]

def clock(sec):
    return f"{int(sec)//60}:{int(sec)%60:02d}"

def either(ns):
    """两两加括号：ffmpeg 的表达式太长、嵌套过深会被拒。"""
    if len(ns)==1:return f"eq(n\\,{ns[0]})"
    k=len(ns)//2
    return f"({either(ns[:k])}+{either(ns[k:])})"

def grab(movie,wanted,fps,cell,tmp):
    """一次解码取出全部所需帧，返回 帧号→图片。先跳到第一帧附近，取满就停。"""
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
        go("-vsync","0")        # 5.1 以前的 ffmpeg
    files=sorted(tmp.glob("f*.png"))
    check(len(files)==len(wanted),f"只取到 {len(files)}/{len(wanted)} 帧，正片可能比排片短")
    return dict(zip(wanted,files))

def font(px):
    for f in FONTS:
        if Path(f).is_file():
            try:return ImageFont.truetype(f,px),True
            except OSError:pass
    try:return ImageFont.load_default(px),False
    except TypeError:return ImageFont.load_default(),False

def paste(cells,cols,cell,target):
    w,h=cell;face,cjk=font(max(14,h//16))
    page=Image.new("RGB",(w*min(cols,len(cells)),h*math.ceil(len(cells)/cols)))
    draw=ImageDraw.Draw(page);pad=max(4,h//60)
    for k,c in enumerate(cells):
        x,y=k%cols*w,k//cols*h;label=c["label"]
        if c["image"]:
            with Image.open(c["image"]) as im:page.paste(ImageOps.pad(im.convert("RGB"),cell),(x,y))
        else:draw.rectangle((x,y,x+w-1,y+h-1),fill=(96,96,96))
        if not cjk:label=label.replace("未出图","N/A").replace(" 秒","s")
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
    name=name or dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    check(name==Path(name).name and name not in (".","..") and "\\" not in name,"--name 只写一个文件夹名")
    out=folder(root)/"sheets"/name
    check(out.resolve().is_relative_to(root),"审片目录指向工程以外")
    check(not out.exists() or (out.is_dir() and not any(out.iterdir())),f"已有同名审片 {name}，换一个 --name")
    return out

def sheets(root,out,cells,cols,per,cell,tmp,about):
    out.mkdir(parents=True,exist_ok=True)
    pages=[];note=[]
    for n,k in enumerate(range(0,len(cells),per),1):
        part=cells[k:k+per];target=out/f"sheet-{n:02d}.jpg"
        paste(part,cols,cell,target) if Image else tile(part,cols,target,tmp)
        pages.append(dict(file=target.name,cells=[c["info"] for c in part]))
        note+=[target.name]+[f"  第 {j//cols+1} 行第 {j%cols+1} 格  {c['label']}" for j,c in enumerate(part)]
    dump(out/"index.json",dict(**about,sheets=pages))
    if not Image:(out/"index.txt").write_text("\n".join(note)+"\n",encoding="utf-8")
    for p in pages[:12]:print(rel(out/p["file"],root))
    if len(pages)>12:print(f"…共 {len(pages)} 张，其余见同目录")
    print(f"{len(pages)} 张表，{len(cells)} 格；"+("格上标镜号和时间" if Image else "本机无 Pillow，图上没有标签，对照同目录 index.txt"))

def from_movie(root,args):
    out=output(root,args.name)
    file,movie=locate(root,args.plan),locate(root,args.movie)
    plan=load(file);fps=plan["fps"];total=plan["frames"]
    for s in plan["shots"]:check(0<=s["a"]<s["b"]<=total,f"镜 {s['id']} 的帧区间有误")
    info=probe(movie,"-select_streams","v:0","-show_entries","stream=avg_frame_rate,nb_frames")["streams"]
    check(info,"正片里没有视频")
    check(Fraction(info[0]["avg_frame_rate"])==Fraction(str(fps)),"正片与排片帧率不同，时间会标错")
    count=info[0].get("nb_frames")
    if count and int(count)!=total:print(f"注意：正片 {count} 帧，排片 {total} 帧，镜号可能错位")
    cells=[]
    for s in pick(plan["shots"],args.shots):
        a,b=s["a"],s["b"];mid=(a+b)//2
        if args.action=="zoom":points=[dict(mid=mid,a=a,b=b-1)[args.frame]]
        elif args.points=="mid":points=[mid]
        else:points=sorted(min(max(v,a),b-1) for v in (a+2,mid,b-3))
        for n in points:
            sec=float(n/Fraction(str(fps)))
            cells.append(dict(n=n,label=f"#{s['id']} {clock(sec)}",info=dict(镜号=s["id"],帧号=n,秒=round(sec,2))))
    if args.action=="zoom":cols,per=2,4
    else:
        cols=3 if args.points=="three" else args.cols
        per=args.cols*cols      # three：一行一组，--cols 是每张表的组数
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);cell=size(args.cell)
        got=grab(movie,sorted({c["n"] for c in cells}),float(fps),cell,t)
        for c in cells:c["image"]=got[c["n"]]
        sheets(root,out,cells,cols,per,cell,t,dict(kind=args.action,plan=rel(file,root),movie=rel(movie,root)))

def board(root,args):
    check(Image,"需要 Pillow")
    out=output(root,args.name)
    file=locate(root,args.shots);cells=[]
    for x in table(file,"镜,估秒,底图"):
        image=root/x["底图"] if x["底图"] else None
        ready=bool(image and image.is_file());sec=number(x["估秒"])
        label=f"#{x['镜']} "+("" if ready else "未出图 ")+(f"{sec:g} 秒" if sec is not None else "")
        cells.append(dict(image=image if ready else None,label=label.strip(),
                          info=dict(镜号=whole(x["镜"]) or x["镜"],估秒=sec,底图=x["底图"] if ready else "")))
    check(cells,"镜头表是空的")
    sheets(root,out,cells,args.cols,args.cols**2,size(args.cell),None,dict(kind="board",shots=rel(file,root)))
    empty=[str(c["info"]["镜号"]) for c in cells if not c["image"]]
    if empty:print(f"未出图 {len(empty)} 镜："+"、".join(empty[:20])+("…" if len(empty)>20 else ""))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    project_arg(p)
    sub=p.add_subparsers(dest="action",required=True)
    f=sub.add_parser("film",help="按排片从正片取帧，拼成联系表")
    z=sub.add_parser("zoom",help="放大复看几个镜头，每张 2×2")
    b=sub.add_parser("board",help="不需要视频，用镜头表的底图拼联系表")
    for q in (f,z):
        q.add_argument("--plan",type=Path,required=True,help="timeline.json；相对路径先按工程根找")
        q.add_argument("--movie",type=Path,required=True,help="正片 MP4；相对路径先按工程根找")
        q.add_argument("--shots",required=q is z,help="镜号，如 1-20,35"+("" if q is z else "；默认全部"))
    f.add_argument("--points",choices=("mid","three"),default="mid",help="每镜取中点一帧，或头中尾三帧")
    z.add_argument("--frame",choices=("mid","a","b"),default="mid",help="取中点、首帧或末帧")
    b.add_argument("--shots",type=Path,default=Path("work/board/shots.csv"),help="镜头表，默认 work/board/shots.csv")
    for q in (f,b):
        q.add_argument("--cols",type=int,default=3,help="每张 cols×cols 格，默认 3"+("；three 时为每张的组数" if q is f else ""))
        q.add_argument("--cell",default="640x360",help="每格尺寸，默认 640x360")
    z.set_defaults(cell="960x540")
    for q in (f,z,b):q.add_argument("--name",help="输出文件夹名，默认按日期时间")
    args=p.parse_args()
    check(1<=getattr(args,"cols",1)<=8,"--cols 须在 1–8")
    root=args.project.expanduser().resolve()
    check(root.is_dir(),"工程目录不存在")
    board(root,args) if args.action=="board" else from_movie(root,args)

if __name__=="__main__":
    run(main)
