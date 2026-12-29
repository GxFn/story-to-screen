"""Record candidate takes with the preset voices of the Qwen CustomVoice model (MLX) already on this machine. Each take has its own seed, and files that match their record are reused."""
import contextlib, importlib.metadata as md, os, re, tempfile, wave
from project import argparse, Path, code as language, project_arg, dump, run, load, lock, setting, sha, signature, short
MODEL="Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit"

def check_voice(wav):
    with wave.open(str(wav),"rb") as w:
        if (w.getframerate(),w.getnchannels(),w.getsampwidth())!=(24000,1,2):
            raise ValueError("The anchor must be a 24 kHz mono PCM16 take from this film, in the same preset voice")
        if not .2<=w.getnframes()/24000<=10:raise ValueError("The anchor must be 0.2–10 seconds long")
        return w.readframes(w.getnframes())

def job_spec(job,lang):
    """What identifies one take, including the language name passed to the engine."""
    return dict(id=job["id"],who=job["who"],voice=job["voice"].lower(),text=job["text"],direction=job["direction"],lang=lang,
                seed=int(job.get("seed",42)),limit=int(job.get("limit",160)),temp=float(job.get("temp",.7)))

def fingerprint(info):
    """The last part of a take's file name. Needs no engine, so it can be tested on its own."""
    return signature(dict(job=info["job"],env=info["env"]))[:16]

def prepare(model_path,jobs,only,out,lang):
    names=set(load(model_path/"config.json")["talker_config"]["spk_id"])
    env=dict(engine=MODEL,mlx_audio=md.version("mlx-audio"),mlx=md.version("mlx"),
             script=sha(Path(__file__)),model=signature([(str(p.relative_to(model_path)),sha(p))
              for p in sorted(model_path.rglob("*")) if p.suffix in (".json",".safetensors",".txt")]))
    seen=set()
    todo=[]
    for job in jobs:
        code=job["id"]
        if not re.fullmatch("[A-Za-z0-9_-]{1,44}",code) or code in seen:raise ValueError(f"Invalid or duplicate take id: {code}")
        seen.add(code)
        if only and code not in only:continue
        v=job["voice"].lower()
        if v not in names:raise ValueError(f"Unknown preset voice {v}. Available on this machine: "+", ".join(sorted(names)))
        if not all(job.get(k,"").strip() for k in ["who","text","direction"]):raise ValueError(f"{code}: speaker (who), text or performance direction (direction) is missing")
        spec=job_spec(job,lang)
        if not (0<=spec["seed"]<2**32 and 12<=spec["limit"]<=480 and .05<=spec["temp"]<=1.5):
            raise ValueError(f"{code}: seed, limit or temp is out of range")
        ref=job.get("anchor")
        data=None
        if ref:
            if not re.fullmatch("[A-Za-z0-9_-]{1,44}-[0-9a-f]{16}",ref):
                raise ValueError("anchor must be the file name, without extension, of a take from this project that has been listened to")
            refwav=out/(ref+".wav")
            meta=load(refwav.with_suffix(".json"))
            if meta["job"]["voice"]!=v or meta["job"]["who"]!=spec["who"] or sha(refwav)!=meta["sha"]:
                raise ValueError("The anchor take does not match the speaker, the preset voice or its own record")
            data=check_voice(refwav)
            spec.update(anchor=ref,anchor_text=meta["job"]["text"],anchor_sha=meta["sha"])
        info=dict(job=spec,env=env)
        path=out/(code+"-"+fingerprint(info)+".wav")
        if path.exists() or path.with_suffix(".json").exists():
            old=load(path.with_suffix(".json"))
            if (not path.is_file() or sha(path)!=old.get("sha") or
                any(old.get(k)!=v for k,v in info.items())):
                raise ValueError(f"{path.name} does not match its record. Leave the files as they are and use a new take id.")
        else:todo.append((path,info,data))
    if not seen or only-seen:raise ValueError("No jobs, or a take id given with --only was not found")
    return todo,len(only or seen)-len(todo)

def generate(model_path,todo):
    import mlx.core as mx
    import numpy as np
    from mlx_audio.tts.utils import load_model
    mx.set_cache_limit(480*1024**2)
    model=load_model(str(model_path))
    c=model.config.talker_config
    c.spk_is_dialect={k:False for k in c.spk_is_dialect}
    default=model._prepare_generation_inputs
    decode=model._decode_generated_codes
    for path,info,pcm in todo:
        j=info["job"]
        print("Recording",path.name,flush=True)
        mx.random.seed(j["seed"])
        model._prepare_generation_inputs=default
        model._decode_generated_codes=decode
        if pcm:
            # Anchor only on takes made in this project with the same preset voice. Relies on internals of mlx-audio 0.6.13.
            if info["env"]["mlx_audio"]!="0.6.13":raise ValueError("Anchoring needs mlx-audio 0.6.13, the version it was verified with")
            x=np.pad(np.frombuffer(pcm,"<i2").astype("float32")/32768,(0,1920))
            codes=model.speech_tokenizer.encode(mx.array(x)[None,None,:]);mx.eval(codes)
            embed=model.talker.get_input_embeddings()(codes[:,0,:])
            for n,layer in enumerate(model.talker.code_predictor.codec_embedding):
                embed=embed+layer(codes[:,n+1,:])
            mx.eval(embed)
            def context(text,**kw):
                first,tail,pad=default(j["anchor_text"]+text,**kw)
                return mx.concatenate([first,(embed+pad).astype(first.dtype)],axis=1),tail,pad
            model._prepare_generation_inputs=context
            model._decode_generated_codes=lambda generated_codes:model._decode_icl_generated_codes(generated_codes,codes)
        stream=model.batch_generate(texts=[j["text"]],voices=[j["voice"]],instructs=[j["direction"]],
                temperature=j["temp"],lang_code=j["lang"],max_tokens=j["limit"],top_k=35,top_p=.9,
                repetition_penalty=1.05,verbose=False)
        result=list(stream)
        if len(result)!=1:raise ValueError("Unexpected number of recordings. Check the local log.")
        y=np.array(result[0].audio,dtype="float32").reshape(-1)
        if len(y)<4800 or not np.isfinite(y).all() or max(abs(y))<.002:
            raise ValueError("The take is empty or damaged. Try different recording parameters.")
        if getattr(result[0],"sample_rate",24000)!=24000:raise ValueError("The sample rate has changed. Check the engine.")
        peak=float(max(abs(y)))
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            with wave.open(f,"wb") as w:
                w.setparams((1,2,24000,0,"NONE","NONE"))
                w.writeframes(np.rint(y*(.91/peak)*32767).astype("<i2").tobytes())
        os.replace(f.name,path)
        info.update(sha=sha(path),duration=round(len(y)/24000,4),raw_peak=peak,near_limit=len(y)>=j["limit"]*1920-80)
        dump(path.with_suffix(".json"),info)
        print("Wrote",path.name,info["duration"],"check for a cut-off ending" if info["near_limit"] else "",flush=True)
        mx.clear_cache()

# Language names the engine expects. English has not been used in a real recording.
ENGINE_LANG={"zh":"chinese","en":"english"}

def main():
    p=argparse.ArgumentParser(description=__doc__);project_arg(p)
    p.add_argument("--lang",choices=("zh","en"),help="film language; if omitted, read from Film language in the shared settings, and en if that is not filled in")
    p.add_argument("--engine",required=True,type=Path)
    p.add_argument("--jobs",required=True,type=Path)
    p.add_argument("--only",nargs="+",default=[])
    p.add_argument("--plan",action="store_true")
    a=p.parse_args()
    model=a.engine.resolve()/MODEL
    if not (model/"model.safetensors").is_file():raise ValueError("Local model not found. It will not be downloaded.")
    jobs=load(a.jobs)
    if not isinstance(jobs,list):raise ValueError("The jobs file must be a JSON array")
    root=a.project.expanduser().resolve()
    lang=ENGINE_LANG["zh" if (a.lang or language(setting(root,"Film language")))=="zh" else "en"]
    out=root/"work"/"voice"/"takes"
    if not out.resolve().is_relative_to(root):raise ValueError("The takes folder is outside the project")
    with lock(out):
        todo,n=prepare(model,jobs,set(a.only),out,lang)
        print(f"Takes reused: {n}. To record: {len(todo)}.",flush=True)
        if not todo or a.plan:return
        os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
              HF_HUB_DISABLE_TELEMETRY="1",DO_NOT_TRACK="1",TOKENIZERS_PARALLELISM="false",
              HF_HOME=str(out.parent/"cache"),OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
        log=out.parent/"record.log"
        print("Local log:",log,flush=True)
        with log.open("a",encoding="utf-8") as f,contextlib.redirect_stdout(f),contextlib.redirect_stderr(f):
            try:generate(model,todo)
            except Exception as e:
                print(type(e).__name__,short(e,300))
                raise ValueError(f"Not finished, see record.log. {short(e,120)}") from e
        print("New takes:",len(todo),"- not listened to yet.")
        for path,info,_ in todo[:4]:print(path.name,info["duration"],"check for a cut-off ending" if info["near_limit"] else "")

if __name__=="__main__":
    run(main)
