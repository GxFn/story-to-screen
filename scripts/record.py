"""用本机已有的 MLX 千问 CustomVoice 预设录候选。单段独立种子，复用已核对的文件。"""
import contextlib, importlib.metadata as md, os, re, tempfile, wave
from project import argparse, Path, project_arg, dump, run, load, lock, setting, sha, signature, short
MODEL="Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit"

def check_voice(wav):
    with wave.open(str(wav),"rb") as w:
        if (w.getframerate(),w.getnchannels(),w.getsampwidth())!=(24000,1,2):
            raise ValueError("承接声音须为本片同预设的 24 kHz 单声道 PCM16 试音")
        if not .2<=w.getnframes()/24000<=10:raise ValueError("承接声音长度应为 0.2–10 秒")
        return w.readframes(w.getnframes())

def prepare(model_path,jobs,only,out):
    names=set(load(model_path/"config.json")["talker_config"]["spk_id"])
    env=dict(engine=MODEL,mlx_audio=md.version("mlx-audio"),mlx=md.version("mlx"),
             script=sha(Path(__file__)),model=signature([(str(p.relative_to(model_path)),sha(p))
              for p in sorted(model_path.rglob("*")) if p.suffix in (".json",".safetensors",".txt")]))
    seen=set()
    todo=[]
    for job in jobs:
        code=job["id"]
        if not re.fullmatch("[A-Za-z0-9_-]{1,44}",code) or code in seen:raise ValueError(f"选条编号无效或重复 {code}")
        seen.add(code)
        if only and code not in only:continue
        v=job["voice"].lower()
        if v not in names:raise ValueError(f"未知预设 {v}，本机有 "+", ".join(sorted(names)))
        if not all(job.get(k,"").strip() for k in ["who","text","direction"]):raise ValueError(f"{code} 缺少说话人、文本或表演提示")
        spec=dict(id=code,who=job["who"],voice=v,text=job["text"],direction=job["direction"],
                  seed=int(job.get("seed",42)),limit=int(job.get("limit",160)),temp=float(job.get("temp",.7)))
        if not (0<=spec["seed"]<2**32 and 12<=spec["limit"]<=480 and .05<=spec["temp"]<=1.5):
            raise ValueError(f"{code} 参数超出范围")
        ref=job.get("anchor")
        data=None
        if ref:
            if not re.fullmatch("[A-Za-z0-9_-]{1,44}-[0-9a-f]{16}",ref):
                raise ValueError("anchor 应为已试听过的本工程候选文件名，省略后缀")
            refwav=out/(ref+".wav")
            meta=load(refwav.with_suffix(".json"))
            if meta["job"]["voice"]!=v or meta["job"]["who"]!=spec["who"] or sha(refwav)!=meta["sha"]:
                raise ValueError("参考候选与角色、预设或记录不符")
            data=check_voice(refwav)
            spec.update(anchor=ref,anchor_text=meta["job"]["text"],anchor_sha=meta["sha"])
        info=dict(job=spec,env=env)
        path=out/(code+"-"+signature(info)[:16]+".wav")
        if path.exists() or path.with_suffix(".json").exists():
            old=load(path.with_suffix(".json"))
            if (not path.is_file() or sha(path)!=old.get("sha") or
                any(old.get(k)!=v for k,v in info.items())):
                raise ValueError(f"{path.name} 与记录不符，请保留现场并换候选编号")
        else:todo.append((path,info,data))
    if not seen or only-seen:raise ValueError("空任务或找不到指定的候选编号")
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
        print("录制",path.name,flush=True)
        mx.random.seed(j["seed"])
        model._prepare_generation_inputs=default
        model._decode_generated_codes=decode
        if pcm:
            # 仅承接本工程同预设的自产试音。依赖 mlx-audio 0.6.13 的内部接口。
            if info["env"]["mlx_audio"]!="0.6.13":raise ValueError("承接试音需已验证的 mlx-audio 0.6.13")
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
                temperature=j["temp"],lang_code=CODE,max_tokens=j["limit"],top_k=35,top_p=.9,
                repetition_penalty=1.05,verbose=False)
        result=list(stream)
        if len(result)!=1:raise ValueError("录音条数异常，请检查本地日志")
        y=np.array(result[0].audio,dtype="float32").reshape(-1)
        if len(y)<4800 or not np.isfinite(y).all() or max(abs(y))<.002:
            raise ValueError("候选为空或损坏，请改用另一条录音参数")
        if getattr(result[0],"sample_rate",24000)!=24000:raise ValueError("采样率有变化，检查引擎")
        peak=float(max(abs(y)))
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            with wave.open(f,"wb") as w:
                w.setparams((1,2,24000,0,"NONE","NONE"))
                w.writeframes(np.rint(y*(.91/peak)*32767).astype("<i2").tobytes())
        os.replace(f.name,path)
        info.update(sha=sha(path),duration=round(len(y)/24000,4),raw_peak=peak,near_limit=len(y)>=j["limit"]*1920-80)
        dump(path.with_suffix(".json"),info)
        print("已写",path.name,info["duration"],"检查截尾" if info["near_limit"] else "",flush=True)
        mx.clear_cache()

CODE="chinese"      # 引擎认的语言名；main 里按成片语言改。英文没有实录过

def main():
    global CODE
    p=argparse.ArgumentParser(description=__doc__);project_arg(p)
    p.add_argument("--lang",choices=("zh","en"),help="成片语言。不给就读公用设置里的“成片语言”，那里也没有按 en")
    p.add_argument("--engine",required=True,type=Path)
    p.add_argument("--jobs",required=True,type=Path)
    p.add_argument("--only",nargs="+",default=[])
    p.add_argument("--plan",action="store_true")
    a=p.parse_args()
    model=a.engine.resolve()/MODEL
    if not (model/"model.safetensors").is_file():raise ValueError("未找到本地模型。不会联网下载。")
    jobs=load(a.jobs)
    if not isinstance(jobs,list):raise ValueError("任务文件应为数组")
    root=a.project.expanduser().resolve()
    said=(a.lang or setting(root,"成片语言","en")).lower()
    CODE="chinese" if said.startswith(("zh","中")) else "english"
    out=root/"work"/"voice"/"takes"
    if not out.resolve().is_relative_to(root):raise ValueError("候选目录在工程外")
    with lock(out):
        todo,n=prepare(model,jobs,set(a.only),out)
        print(f"沿用 {n} 段，待录 {len(todo)} 段",flush=True)
        if not todo or a.plan:return
        os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
              HF_HUB_DISABLE_TELEMETRY="1",DO_NOT_TRACK="1",TOKENIZERS_PARALLELISM="false",
              HF_HOME=str(out.parent/"cache"),OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
        log=out.parent/"record.log"
        print("本机日志",log,flush=True)
        with log.open("a",encoding="utf-8") as f,contextlib.redirect_stdout(f),contextlib.redirect_stderr(f):
            try:generate(model,todo)
            except Exception as e:
                print(type(e).__name__,short(e,300))
                raise ValueError(f"未完成，见 record.log。{short(e,120)}") from e
        print("已新增",len(todo),"段。待试听。")
        for path,info,_ in todo[:4]:print(path.name,info["duration"],"检查截尾" if info["near_limit"] else "")

if __name__=="__main__":
    run(main)
