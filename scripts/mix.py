"""Assemble the voice master from the chosen takes and the line boundaries confirmed by listening. Pauses inside a take are kept as recorded. Writes a PCM16 WAV, a cue sheet and measurements."""
from project import argparse, Path, dump, load, lock, project_arg, run, sha, short
from review import check_cue, norm_role, read_cues
import json, math, re, subprocess, tempfile, wave
RATE=48000

def frames(v):
    n=float(v)
    if not 0<=n<=3600:raise ValueError("Give every time in seconds, within one hour")
    return round(n*RATE)

def ff(*args):
    r=subprocess.run(["ffmpeg","-nostdin","-hide_banner","-nostats",*map(str,args)],capture_output=True)
    err=r.stderr.decode("utf-8","replace")
    if r.returncode:raise ValueError("FFmpeg "+short(err[-430:],250))
    return r.stdout,err

def measure(p):
    _,s=ff("-i",p,"-af","loudnorm=I=-19:TP=-2:LRA=12:print_format=json","-f","null","-")
    start=s.rfind("{")
    if start<0:raise ValueError("No loudness reading was returned")
    d,_=json.JSONDecoder().raw_decode(s[start:])
    ans=dict(lufs=float(d["input_i"]),dBTP=float(d["input_tp"]))
    if any(not math.isfinite(v) for v in ans.values()):raise ValueError("The voice master is too short or has no usable signal, so it cannot be measured")
    return ans

def check_plan(plan,name):
    """The same checks on every cue as when indexing, made before any sound is read."""
    ids=set()
    for take in plan["takes"]:
        if not isinstance(take["cues"],list) or not take["cues"]:raise ValueError(f'{name}, {take["file"]}: no cues')
        for n,cue in enumerate(take["cues"],1):check_cue(cue,f'{name}, {take["file"]}, cue {n}',ids)

def build(src,out,plan):
    import numpy as np
    check_plan(plan,src.name)
    raw=out/"raw.f32"
    cursor=0;rows=[];files={}
    with raw.open("wb") as f:
        def gap(s):
            nonlocal cursor
            n=frames(s)
            if n>60*RATE:raise ValueError("A single silence is longer than 60 seconds. Check the unit.")
            f.write(b"\0"*(4*n))
            cursor+=n
        gap(plan.get("lead",0))
        for take in plan["takes"]:
            file=(src.parent/take["file"]).resolve()
            if file.suffix.lower()!=".wav":raise ValueError("Takes must be local WAV files")
            files[take["file"]]=sha(file)
            pcm,_=ff("-v","error","-i",file,"-map","0:a:0","-ar",RATE,"-ac",1,"-f","f32le","-")
            x=np.frombuffer(pcm,"<f4")
            a=frames(take.get("start",0))
            b=frames(take["end"]) if "end" in take else len(x)
            if not 0<=a<b<=len(x) or not len(take["cues"]):raise ValueError(f"{file.name}: wrong cut points, or no cues")
            gain=float(take.get("gain_db",0))
            if not -36<=gain<=24:raise ValueError("Take gain is out of range (-36 to 24 dB)")
            y=x[a:b]*(10**(gain/20))
            if not np.isfinite(y).all() or np.max(abs(y))<.0001:raise ValueError(f"{file.name}: no usable voice")
            n=min(round(.003*RATE),len(y)//2)
            if n:
                ramp=np.linspace(0,1,n)
                y[:n]*=ramp;y[-n:]*=ramp[::-1]
            y.astype("<f4").tofile(f)
            for cue in take["cues"]:
                l=frames(cue["a"]);h=frames(cue["b"])
                if not a<=l<h<=b:raise ValueError(f'{file.name}: line {cue["i"]} runs past the cut points. Cue times are seconds in the source WAV.')
                rows.append(dict(cue,role=norm_role(cue["role"]),code=take.get("code",file.stem),a=(cursor+l-a)/RATE,b=(cursor+h-a)/RATE))
            cursor+=b-a
            gap(take.get("gap",0))
    if not rows:raise ValueError("No sound in the plan")
    dump(out/"cues.json",dict(dur=cursor/RATE,rows=rows))
    last=0
    for row in read_cues(out/"cues.json"):
        if row["a"]<last:raise ValueError("Line boundaries overlap or are out of order")
        last=row["b"]
    rough=out/"mix-float.wav"
    ff("-v","error","-f","f32le","-ar",RATE,"-ac",1,"-i",raw,"-af","pan=stereo|c0=c0|c1=c0","-c:a","pcm_f32le",rough)
    before=measure(rough)
    target=float(plan.get("lufs",-19))
    peak=float(plan.get("tp",-2))
    if not (-35<=target<=-10 and -12<=peak<=-1):raise ValueError("Check the LUFS target and the peak limit")
    delta=min(target-before["lufs"],peak-before["dBTP"]-.05)
    wav=out/"master.wav"
    ff("-v","error","-i",rough,"-af",f"volume={delta:.6f}dB","-c:a","pcm_s16le",wav)
    with wave.open(str(wav),"rb") as w:
        if w.getnframes()!=cursor:raise ValueError("The sample count does not match the assembly")
    after=measure(wav)
    if after["dBTP"]>peak+.1:raise ValueError("True peak is above the limit. Check the gain of the takes.")
    dump(out/"measure.json",dict(input=files,spec=plan,before=before,delta_db=round(delta,3),after=after,wav_sha=sha(wav)))
    print(f'Lines: {len(rows)}, {cursor/RATE:.3f} s, {after["lufs"]} LUFS, {after["dBTP"]} dBTP.')
    if abs(after["lufs"]-target)>1:print("The peak limit or loudness gating affected the overall level. Re-listen to each take first.")

def main():
    p=argparse.ArgumentParser(description=__doc__);project_arg(p)
    p.add_argument("--plan",type=Path,required=True);p.add_argument("--name",required=True)
    a=p.parse_args()
    if not re.fullmatch(r"[\w-]{1,48}",a.name):raise ValueError("Use a short version name: 1–48 letters, digits, _ or -")
    root=a.project.expanduser().resolve()
    base=root/"work"/"voice"/"mix";dest=base/a.name
    if not base.resolve().is_relative_to(root):raise ValueError("The output folder points outside the project")
    with lock(base):
        if dest.exists():raise ValueError("This version already exists. Use another version name.")
        with tempfile.TemporaryDirectory(dir=base) as td:
            tmp=Path(td);build(a.plan.resolve(),tmp,load(a.plan))
            dest.mkdir()
            for f in ("master.wav","cues.json","measure.json"):(tmp/f).replace(dest/f)
    print(dest)
if __name__=="__main__":
    run(main)
