"""Mux the voice master and chapter marks into a finished silent picture that already carries its text, or check an MP4: timeline, packets and decoding."""
from project import argparse, Path, dump, load, run, short
import json, math, re, subprocess, tempfile
from fractions import Fraction

def command(*cmd):
    r=subprocess.run(list(map(str,cmd)),capture_output=True)
    if r.returncode:raise ValueError(short(r.stderr.decode("utf8","replace")[-460:],275) or f"{cmd[0]} failed")
    return r.stdout

def probe(path,*options):
    return json.loads(command("ffprobe","-v","error",*options,"-of","json",path))

def check(ok,msg):
    if not ok:raise ValueError(msg)

def timeline(plan):
    n=plan["frames"];fps=plan["fps"]
    check(type(n)==int and n>0 and type(fps)==int and 1<=fps<=120,"Only whole-number frame rates are supported, and the frame count must be a positive integer")
    check(math.isfinite(plan.get("offset",0)) and plan.get("offset",0)>=0,"offset, the delay before the sound starts, must be zero or more seconds")
    for key in ("chapters","shots","subs","cast"):
        end=0
        for t in plan.get(key,[]):
            a,b=t["a"],t["b"]
            check(type(a)==type(b)==int and 0<=a<b<=n,f"{key}: interval out of range {a}–{b}")
            if key in ("chapters","shots"):check(a==end,f"{key}: overlap or gap at frame {end}")
            if key=="subs" and "voiceA" in t:
                check(0<=t["voiceA"]<t["voiceB"]<=n/fps,"subs: voice times are out of range")
            end=b
        if key in ("chapters","shots"):check(end==n,f"{key} must cover the whole film without gaps")
    for key,field in (("shots","id"),("subs","i")):
        data=plan.get(key,[])
        check(len({r[field] for r in data})==len(data),f"{key}: duplicate numbers")
    return n,fps

def streams(path):
    d=probe(path,"-show_streams","-show_chapters")
    vs=[x for x in d["streams"] if x["codec_type"]=="video"]
    aa=[x for x in d["streams"] if x["codec_type"]=="audio"]
    check(len(vs)==len(aa)==1,"This check needs exactly one video stream and one audio stream")
    return vs[0],aa[0],d["chapters"]

def packets(path,what,hashes=True):
    args=["-select_streams",what,"-show_packets","-show_entries","packet=pts,dts,duration,flags,data_hash"]
    if hashes:args+=["-show_data_hash","sha256"]
    return probe(path,*args)["packets"]

def allowed(expr,n):
    pairs=[]
    for s in expr.split(","):
        check(re.fullmatch(r"\d+-\d+",s),"Write ranges as first-last frame, both ends included, separated by commas")
        a,b=map(int,s.split("-"))
        check(0<=a<=b<n,"Range is outside the film")
        pairs.append((a,b))
    return pairs

def audit(target,plan,before=None,ranges=None):
    n,fps=timeline(plan)
    v,a,c=streams(target)
    check(Fraction(v["avg_frame_rate"])==fps and int(v["nb_frames"])==n,"Frame count or frame rate does not match the timeline")
    check((v["width"],v["height"])==(plan.get("width",1920),plan.get("height",1080)),"Picture size does not match the timeline")
    check(v["codec_name"]=="h264" and v["pix_fmt"]=="yuv420p" and a["codec_name"]=="aac" and int(a["sample_rate"])==48000,"Delivery encoding is not H.264 yuv420p / AAC 48k")
    check(abs(float(a["duration"])-n/fps)<=max(.025,1/fps) and abs(float(a["start_time"]))<.025,"Audio duration or start time does not match")
    check(len(c)==len(plan["chapters"]),"Number of chapters does not match")
    for x,y in zip(c,plan["chapters"]):
        for u,w in [("start_time","a"),("end_time","b")]:
            check(abs(float(x[u])-y[w]/fps)<.002,"Chapter marks do not match")
        if y.get("label"):check(x.get("tags",{}).get("title")==y["label"],"Chapter names do not match")
    vp=packets(target,"v:0",bool(ranges))
    tbase=Fraction(v["time_base"])*fps
    pts=[r["pts"]*tbase for r in vp]
    check(sorted(pts)==list(range(n)),"Video timestamps have gaps or repeats")
    kf={pts[i] for i,r in enumerate(vp) if "K" in r["flags"]}
    missing=[s["a"] for s in plan["shots"] if s["a"] not in kf]
    check(not missing,f"First frame of a shot is not a keyframe {missing[:5]}")
    summary=dict(frames=n,fps=fps,shots=len(plan["shots"]),chapters=len(c),duration=n/fps,
                 dimensions=[v["width"],v["height"]],video=v["codec_name"],color=v.get("color_space","unknown"),
                 audio=a["codec_name"],audio_rate=int(a["sample_rate"]),keyframes=len(kf))
    if before:
        ov,oa,oc=streams(before)
        check(oc==c,"Chapter marks or names have changed")
        check(ov["time_base"]==v["time_base"] and oa["time_base"]==a["time_base"],"Old and new files have different time bases")
        ap=packets(target,"a:0")
        check(ap and all("data_hash" in p for p in ap) and packets(before,"a:0")==ap,"Audio packets or their timestamps have changed")
        summary["identical_audio_packets"]=len(ap)
        old=packets(before,"v:0",bool(ranges))
        fields=("pts","dts","duration")
        check(len(old)==n and all(all(p.get(k)==q.get(k) for k in fields) for p,q in zip(old,vp)),"Video packet timestamps have changed")
        summary["video_timestamps_equal"]=True
        if ranges:
            pairs=allowed(ranges,n)
            check(all("data_hash" in p for p in vp+old),"Video packet hashes are missing")
            permitted={i for a0,b0 in pairs for i in range(a0,b0+1)}
            diff={int(j) for j,p,q in zip(pts,old,vp) if p["data_hash"]!=q["data_hash"]}
            check(diff<=permitted,f"Video packets changed outside the given ranges {sorted(diff-permitted)[:5]}")
            summary.update(inclusive_ranges=pairs,changed=len(diff),outside_identical=n-len(permitted))
    command("ffmpeg","-nostdin","-xerror","-v","error","-i",target,"-map","0:v:0","-map","0:a:0","-f","null","-")
    summary["decoded"]=True
    return summary

def mux(a,plan):
    n,fps=timeline(plan)
    check(not a.out.exists() and a.out.suffix.lower()==".mp4","The output must be a new .mp4 file")
    v=probe(a.picture,"-select_streams","v:0","-show_streams")["streams"][0]
    check(Fraction(v["avg_frame_rate"])==fps and int(v["nb_frames"])==n,"The input picture must have exactly the frame count and frame rate of the timeline")
    width,height=plan.get("width",1920),plan.get("height",1080)
    check(v["width"]==width and v["height"]==height,"Picture size does not match the timeline")
    delay=plan.get("offset",0)
    sec=float(probe(a.audio,"-show_entries","format=duration")["format"]["duration"])
    check(sec+delay<=n/fps+.5/48000,"The audio runs past the end of the film. Fix the timeline or the picture length first.")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.out.parent) as td:
        meta=Path(td)/"chapters.ffmeta"; movie=Path(td)/"master.mp4"
        lines=[";FFMETADATA1"]
        for t in plan["chapters"]:
            title=t["label"]
            check("\n" not in title and "\r" not in title,"A chapter name contains a line break")
            title=re.sub(r'([=;#\\])',r'\\\1',title)
            lines+=["[CHAPTER]",f"TIMEBASE=1/{fps}","START="+str(t["a"]),"END="+str(t["b"]),"title="+title]
        meta.write_text("\n".join(lines)+"\n",encoding="utf8")
        force=",".join(f'{s["a"]/fps:.8f}' for s in plan["shots"])
        af=f'aresample=48000,adelay={round(delay*48000)}S:all=1,apad,atrim=end_sample={round(n*48000/fps)}'
        codec=["-c:v","copy"] if a.copy_video else ["-c:v","libx264","-preset","slow","-crf","15","-pix_fmt","yuv420p","-bf","0","-force_key_frames",force,"-forced-idr","1","-x264-params","open-gop=0"]
        command("ffmpeg","-nostdin","-v","error","-i",a.picture,"-i",a.audio,"-i",meta,
                "-map","0:v:0","-map","1:a:0","-map_chapters","2",*codec,
                "-af",af,"-ar","48000","-ac","2","-c:a","aac","-b:a","256k","-movflags","+faststart",movie)
        report=audit(movie,plan)
        if a.copy_video:
            check([p["data_hash"] for p in packets(a.picture,"v:0")]==[p["data_hash"] for p in packets(movie,"v:0")],"Video packets changed")
            report["video_packets_equal"]=True
        movie.replace(a.out)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True,type=Path)
    p.add_argument("--report",type=Path)
    sub=p.add_subparsers(dest="action",required=True)
    chk=sub.add_parser("check")
    chk.add_argument("movie",type=Path)
    chk.add_argument("--before",type=Path)
    chk.add_argument("--ranges")
    export=sub.add_parser("mux")
    for key in ("picture","audio","out"):export.add_argument("--"+key,type=Path,required=True)
    export.add_argument("--copy-video",action="store_true")
    a=p.parse_args();plan=load(a.plan)
    if a.report:check(not a.report.exists() and a.report.suffix==".json","The report must be a new .json file")
    if a.action=="check":
        check(not a.ranges or a.before,"--ranges needs --before")
        r=audit(a.movie,plan,a.before,a.ranges)
    else:r=mux(a,plan)
    if a.report:dump(a.report,r)
    print(short(json.dumps(r,ensure_ascii=False),540))

if __name__=="__main__":
    run(main)
