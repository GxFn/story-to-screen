"""前期数据检查：按片长估预算；核对事件表、场次、声音稿、设定表、镜头表和验收表；从镜头表反查备料。"""
from project import argparse, Path, clock, dump, folder, load, project_arg, rel, run, setting, short
import csv, math, re, statistics, sys

MARGIN=1.2      # 估时的留白系数
EVENTS="号,章,原书位置,事件,类别,选择,另一条路,前因,后果,主链,处理,删后损失,叙述者判断,备注"
SCENES="场,章,名,事件号,地点,故事日,钟点,主光,天气,进场值,出场值,强度,预算句,主意象"
PEOPLE="名,造型,关系,固定描述,不可变特征,服装,采用图,首次镜"
PLACES="名,来历,平面关系,门窗外,机位,光源,各时段光,采用图"
PROPS="名,外形,归属,状态变化,母题,采用图"
SHOTS="镜,场,条号,变化,画面多说,图文,动作瞬间,景别机位,左右视线,人物,地点,道具,物件状态,时段主光,首看点,文字空位,运动,切点,接上镜,声音,禁项,估秒,底图,状态,叙事层"
ACCEPT="号,工序,对象,检查动作,通过条件,结果,记录"
SUBJECTIVE=("觉得","看上去","看起来","好像","似乎","仿佛","像是")     # 主观句的记号
FILES={"事件表":("work/adapt/events.csv",EVENTS),"场次":("work/adapt/scenes.csv",SCENES),
       "声音稿":("work/adapt/script.json",None),"人物":("work/design/people.csv",PEOPLE),
       "场所":("work/design/places.csv",PLACES),"道具":("work/design/props.csv",PROPS),
       "镜头":("work/board/shots.csv",SHOTS),"验收":("work/accept.csv",ACCEPT)}

def table(path,columns):
    """读 CSV 为字典列表，去首尾空白，跳过空行；行号放在 "_行"。"""
    try:
        with path.open(encoding="utf-8-sig",newline="") as f:
            reader=csv.reader(f)
            head=[c.strip() for c in next(reader,[])]
            missing=[c for c in columns.split(",") if c not in head]
            if missing:raise ValueError("表头缺列："+"、".join(missing))
            rows=[]
            for cells in reader:
                cells=[c.strip() for c in cells]
                if not any(cells):continue
                row=dict(zip(head,cells+[""]*(len(head)-len(cells))))
                row["_行"]=reader.line_num;row["_多"]=any(cells[len(head):])
                rows.append(row)
            return rows
    except UnicodeDecodeError:
        raise ValueError("编码不是 UTF-8：请另存为 UTF-8 CSV") from None
    except csv.Error as e:
        raise ValueError(f"CSV 读不通：{e}") from None

def whole(v):
    if type(v)==int:return v if v>0 else None
    return int(v) if isinstance(v,str) and re.fullmatch(r"\d+",v.strip()) and int(v)>0 else None

def number(v):
    try:x=float(re.sub(r"\s*(秒|s)$","",str(v).strip()))
    except ValueError:return None
    return x if math.isfinite(x) and x>=0 else None

def names(s):
    return [x for x in re.split(r"[、,，;；\s]+",s) if x]

def items(s):       # 名字里可以有空格，只按顿号和逗号分
    return [x.strip() for x in re.split(r"[、,，;；]",s) if x.strip()]

def label(x):       # 设定表一行的叫法：名，或 名/造型
    return x["名"]+(f'/{x["造型"]}' if x.get("造型") else "")

def cast(people,text):
    """镜头里的 名 或 名/造型 归到人物表的行，返回 名、造型、同名行数、对上的行。"""
    name,_,look=(v.strip() for v in text.replace("／","/").partition("/"))
    same=[p for p in people if p["名"]==name]
    if look:hit=next((p for p in same if p["造型"]==look),None)
    else:hit=same[0] if len(same)==1 else None
    return name,look,len(same),hit

def states(s):
    """物件状态拆成 (名, 状态, 见不见) 的列表，和认不出的原文。"""
    good=[];bad=[]
    for part in filter(None,(v.strip() for v in re.split(r"[；;]",s))):
        m=re.fullmatch(r"([^=｜|]*[^=｜|\s])\s*=\s*([^｜|\s][^｜|]*)[｜|]\s*(见|不见)",part)
        good.append((m[1],m[2].strip(),m[3]=="见")) if m else bad.append(part)
    return good,bad

def onstage(x):
    """这一镜牵涉的道具 → 入不入画：道具栏里的和状态标“见”的入画，只标“不见”的不入画。"""
    got={}
    for n,_,seen in states(x["物件状态"])[0]:got[n]=got.get(n,False) or seen
    return {**got,**dict.fromkeys(items(x["道具"]),True)}

LANG={"zh":dict(unit="字",rate=3.8,top=16,usual="8–14"),      # 每秒 3.8 字取自做完的中文片
      "en":dict(unit="词",rate=2.5,top=24,usual="10–18")}     # 英文的三个数是起点，没有做完的片子验过
lang="zh"

def chars(s):
    if lang=="en":return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*",s))
    return sum(c.isalnum() for c in s)

def mmss(s):
    return f"{int(round(s))//60}:{int(round(s))%60:02d}"

class Report:
    def __init__(self):self.errors=[];self.warnings=[];self.stats={}
    def err(self,file,where,msg):self.errors.append(dict(file=file,where=where,msg=msg))
    def warn(self,file,where,msg):self.warnings.append(dict(file=file,where=where,msg=msg))

def unique(r,file,lead,rows,key):
    seen=set()
    for x in rows:
        v=x[key]
        if not v:r.err(file,f'第 {x["_行"]} 行',f"{key}为空")
        elif v in seen:r.err(file,f"{lead}{v}",f"{key}重复")
        seen.add(v)
    return seen-{""}

def unique_people(r,rows):
    seen=set();marks={}
    for x in rows:
        if not x["名"]:r.err("人物",f'第 {x["_行"]} 行',"名为空");continue
        pair=(x["名"],x["造型"])
        if pair in seen:r.err("人物",label(x),"名和造型重复")
        seen.add(pair);marks.setdefault(x["名"],{})[x["不可变特征"] or "空"]=1
    for name,kinds in marks.items():
        if len(kinds)>1:r.warn("人物",name,f"同一人的不可变特征各行不一样：{' / '.join(kinds)}")
    return set(marks)

def ordered(r,file,rows,key):
    seen=set();last=0
    for x in rows:
        n=x["_n"]=whole(x[key])
        if n is None:r.err(file,f'第 {x["_行"]} 行',f"{key}号不是正整数：{x[key] or '空'}")
        elif n in seen:r.err(file,f"{key} {n}",f"{key}号重复")
        elif n<last:r.err(file,f"{key} {n}",f"{key}号没有递增：前面是 {last}")
        if n:seen.add(n);last=max(last,n)
    return seen

def check_chain(r,rows,main):
    """前因后果连成无向图，看主链事件能不能从第一个走到。删掉的事件不算在路上。"""
    near={}
    rows=[x for x in rows if x["处理"]!="删"]
    for x in rows:
        for n in names(x["前因"])+names(x["后果"]):
            near.setdefault(x["号"],set()).add(n);near.setdefault(n,set()).add(x["号"])
    ids={x["号"] for x in rows}-{""};seen=set(main[:1]);todo=main[:1]
    while todo:
        new=(near.get(todo.pop(),set())&ids)-seen
        seen|=new;todo+=new
    for n in dict.fromkeys(main):
        if n not in seen:r.warn("事件表",f"事件 {n}",f"主链断开：不经过已删的事件，从事件 {main[0]} 走不到这里")

def check_events(r,rows):
    ids=unique(r,"事件表","事件 ",rows,"号")
    main=[x for x in rows if x["主链"]=="是"]
    by={x["号"]:x for x in rows if x["号"]}
    for x in rows:
        at=f'事件 {x["号"] or "?"}'
        for k,ok in (("类别",("核心","填充")),("主链",("是","否")),("处理",("留","并","概述","删"))):
            if x[k] not in ok:r.err("事件表",at,f"{k}取值不对：{x[k] or '空'}")
        for k in ("前因","后果"):
            lost=[n for n in names(x[k]) if n not in ids]
            if lost:r.err("事件表",at,f"{k}指向不存在的号：{'、'.join(lost)}")
            if x["号"] in names(x[k]):r.err("事件表",at,f"{k}指向自己")
        for mine,theirs in (("后果","前因"),("前因","后果")):
            for n in names(x[mine]):
                other=by.get(n)
                if other and n!=x["号"] and x["号"] not in names(other[theirs]):
                    r.warn("事件表",f"事件 {n}",f"{theirs}里没有 {x['号']}：事件 {x['号']} 的{mine}写了 {n}，只填了一头")
        if x["处理"]=="删":
            if x["主链"]=="是":r.err("事件表",at,"主链事件不能删：要删先把主链改成否")
            elif x["类别"]=="核心":r.warn("事件表",at,"核心事件被删：列进改编方案请用户定")
            if not x["删后损失"]:r.err("事件表",at,"删了却没写删后损失")
        if x["类别"]=="核心":
            gone=[k for k in ("选择","另一条路") if not x[k]]
            if gone:r.warn("事件表",at,f"核心事件缺选择：{'、'.join(gone)}为空")
    for x in main[1:]:
        if not x["前因"]:r.warn("事件表",f'事件 {x["号"]}',"主链事件前因为空")
    for x in main[:-1]:
        if not x["后果"]:r.warn("事件表",f'事件 {x["号"]}',"主链事件后果为空")
    check_chain(r,rows,[x["号"] for x in main if x["号"]])
    r.stats["事件"]=dict(总数=len(rows),主链=len(main))
    return ids

def check_scenes(r,rows,events,places):
    ids=ordered(r,"场次",rows,"场")
    used=set()
    for x in rows:
        at=f'场 {x["场"] or "?"}'
        refs=names(x["事件号"]);used.update(refs)
        if events is not None:
            lost=[n for n in refs if n not in {e["号"] for e in events}]
            if lost:r.err("场次",at,f"事件号不存在：{'、'.join(lost)}")
        if places is not None and x["地点"] not in places:r.err("场次",at,f"地点不在场所表：{x['地点'] or '空'}")
        gone=[k for k in ("故事日","钟点","主光","进场值","出场值","主意象") if not x[k]]
        if gone:r.warn("场次",at,f"有空项：{'、'.join(gone)}")
        if x["进场值"] and x["进场值"]==x["出场值"]:r.warn("场次",at,"这一场没有变化：进场值与出场值相同")
        if x["强度"] and whole(x["强度"]) not in range(1,6):r.warn("场次",at,f"强度不是 1–5 的整数：{x['强度']}")
        if x["预算句"] and number(x["预算句"]) is None:r.warn("场次",at,f"预算句不是数字：{x['预算句']}")
    for e in events or []:
        if e["主链"]=="是" and e["处理"] in ("留","并") and e["号"] not in used:
            r.err("事件表",f'事件 {e["号"]}',"主链事件没有进入任何一场")
    r.stats["场"]=len(rows)
    return ids

def check_voice(r,data,scenes,scene_ids,people,args):
    F="声音稿"
    if not isinstance(data,list):
        r.err(F,"整份","结构不对：应为数组");return None
    seen=set();last=None;cues=[];streak=[];voice=[None]
    def close():
        if len(streak)>8:r.warn(F,f"句 {streak[0]}–{streak[-1]}",f"同一个人连说过长：{len(streak)} 句没换人，也没有 2 秒以上的停顿")
        streak.clear()
    for k,x in enumerate(data,1):
        if not isinstance(x,dict):
            r.err(F,f"第 {k} 项","结构不对：应为对象");continue
        get=lambda key:"" if x.get(key) is None else str(x[key]).strip()
        i=x.get("i");good=type(i)==int and i>0
        at=f"句 {i}" if good else f"第 {k} 项"
        if not good:r.err(F,at,f"i 不是正整数：{short(i,20)}")
        elif i in seen:r.err(F,at,"i 重复")
        seen.add(i if good else None)
        role,line,scene=get("role"),get("line"),whole(x.get("场次"))
        if role not in ("自述","对白"):r.err(F,at,f"role 不对：{role or '空'}")
        if not line:r.err(F,at,"line 为空")
        if scene is None:r.err(F,at,f"场次不是正整数：{get('场次') or '空'}")
        else:
            if scene_ids is not None and scene not in scene_ids:r.err(F,at,f"场次不存在：{scene}")
            if last and scene<last:r.err(F,at,f"场次回退：{last} → {scene}")
            last=scene
        n=chars(line);pause=number(x.get("停顿")) or 0
        if n>args.max_chars:r.warn(F,at,f"句子过长：{n} {LANG[lang]['unit']}，上限 {args.max_chars}")
        if get("who")!=voice[0]:close()      # 只按人算：自述转成对白还是同一个人的声音
        voice[0]=get("who")
        streak.append(i if good else f"第{k}项")
        if role=="对白" and not get("当下意图"):r.warn(F,at,"对白缺当下意图")
        if pause>=2:close()
        if not get("ch"):r.warn(F,at,"缺 ch：合稿和复听要用章号")
        elif whole(x.get("ch")) is None:r.err(F,at,f"ch 不是正整数：{get('ch')}")
        if get("停顿") and number(x.get("停顿")) is None:r.err(F,at,f"停顿不是秒数：{get('停顿')}")
        if get("强弱") and whole(x.get("强弱")) not in (1,2,3,4,5):r.warn(F,at,f"强弱应为 1 到 5：{get('强弱')}")
        if not get("出处"):r.warn(F,at,"出处为空")
        who=get("who")
        if not who:r.err(F,at,"who 为空")
        elif people is not None and who not in people and who not in ("旁白","叙述者"):
            r.warn(F,at,f"who 不在人物表：{who or '空'}")
        cues.append(dict(i=i if good else None,at=at,role=role,scene=scene,n=n,line=line,
                         pause=pause))
    close()
    if not cues:
        r.warn(F,"整份","还没有句子");return cues
    total=sum(c["n"] for c in cues)
    if lang=="en" and total<len(cues):
        r.warn(F,"整份","成片语言按英文算，句子里却数不出英文词：公用设置的“成片语言”填了没有，或加 --lang zh")
    est=total/args.chars_per_sec*MARGIN+sum(c["pause"] for c in cues)      # 留白系数只乘念字的时间，写明的停顿照实加
    own=sum(c["role"]=="自述" for c in cues);talk=sum(c["role"]=="对白" for c in cues)
    r.stats[F]=dict(句数=len(cues),自述=own,对白=talk,自述占比=round(own/len(cues),3),总字数=total,估计秒=round(est,1))
    if args.target_minutes:
        gap=est/(args.target_minutes*60)-1
        r.stats[F]["与目标差秒"]=round(est-args.target_minutes*60,1)
        if abs(gap)>.1:r.warn(F,"整份",f"时长偏离目标：估 {mmss(est)}，目标 {mmss(args.target_minutes*60)}（{gap:+.0%}）")
    for s in scenes or []:
        want=number(s["预算句"])
        if want and s["_n"]:
            got=sum(c["scene"]==s["_n"] for c in cues)
            if abs(got-want)/want>.3+1e-9:r.warn("场次",f'场 {s["_n"]}',f"句数偏离预算：实有 {got}，预算 {want:g}")
    return cues

def check_assets(r,root,file,rows,required,hidden=()):
    ids=unique_people(r,rows) if file=="人物" else unique(r,file,"",rows,"名")
    for x in rows:
        at=x["名"] and label(x) or f'第 {x["_行"]} 行'
        gone=[k for k in required if not x[k]]
        if gone:r.warn(file,at,f"有空项：{'、'.join(gone)}")
        if not x["采用图"]:
            if x["名"] not in hidden:r.warn(file,at,"采用图为空")
        elif not (root/x["采用图"]).is_file():r.warn(file,at,f"采用图文件不存在：{x['采用图']}")
    r.stats[file]=len(rows)
    return ids

def check_light(r,places,scenes):
    for p in places:
        here=[x for x in scenes if p["名"] and x["地点"]==p["名"]]
        if not p["各时段光"] and any(len({x[k] for x in here if x[k]})>1 for k in ("钟点","主光")):
            when=dict.fromkeys(f'{x["钟点"]} {x["主光"]}'.strip() for x in here)
            r.warn("场所",p["名"],f"各时段光为空，场次表里却有几个时段：{'、'.join(filter(None,when))}")

def check_motifs(r,props,shots):
    for p in props:
        if not p["名"] or p["母题"] in ("","否","无","-"):continue
        n=sum(p["名"] in onstage(x) for x in shots)
        if n<3:r.warn("道具",p["名"],f"母题物件只出现 {n} 镜，埋、变、收不够三处")

def check_accept(r,rows):
    F="验收";kinds=("通过","不过","未检查")
    unique(r,F,"项 ",rows,"号")
    for x in rows:
        at=f'项 {x["号"]}' if x["号"] else f'第 {x["_行"]} 行'
        x["结果"]=x["结果"] or "未检查"
        if x["结果"] not in kinds:r.err(F,at,f"结果取值不对：{x['结果']}，应为 未检查/通过/不过")
        gone=[k for k in ("检查动作","通过条件") if not x[k]]
        if gone:r.warn(F,at,f"有空项：{'、'.join(gone)}")
    r.stats[F]=dict(总数=len(rows),**{k:sum(x["结果"]==k for x in rows) for k in kinds})

def spans(r,rows,cues):
    """条号换成声音稿里的位置，写进 x["_c"]；再查覆盖、倒退和重复。"""
    where={}
    for k,c in enumerate(cues or []):
        if c["i"]:where.setdefault(c["i"],k)
    owners={};before=-1
    for pos,x in enumerate(rows):
        x["_c"]=[];at=f'镜 {x["镜"] or "?"}'
        if not x["条号"]:continue
        m=re.fullmatch(r"(\d+)(?:\s*[-–—~～]\s*(\d+))?",x["条号"])
        if not m:
            r.err("镜头",at,f"条号写法不对：{x['条号']}，应为 12 或 12-15");continue
        if cues is None:continue
        a=int(m[1]);b=int(m[2] or a)
        lost=[str(n) for n in dict.fromkeys((a,b)) if n not in where]
        if lost:
            r.err("镜头",at,f"条号不在声音稿：{'、'.join(lost)}");continue
        a,b=where[a],where[b]
        if b<a:
            r.err("镜头",at,f"条号范围颠倒：{x['条号']}");continue
        if a<before:r.err("镜头",at,f"条号倒退：{x['条号']} 排在 {cues[before]['at']} 之后")
        before=a
        x["_c"]=list(range(a,b+1))
        for k in x["_c"]:owners.setdefault(k,[]).append(pos)
        off=[str(cues[k]["i"]) for k in x["_c"] if cues[k]["scene"]!=x["_scene"]]
        if off:r.err("镜头",at,f"镜头与句子不在同一场：镜在场 {x['场'] or '?'}，句 {'、'.join(off[:5])}")
    for k,own in sorted(owners.items()):
        for p,q in zip(own,own[1:]):
            if not (q==p+1 and rows[p]["_c"][-1]==k==rows[q]["_c"][0]):
                r.warn("镜头",f'镜 {rows[q]["镜"]}',f"条号重复覆盖：{cues[k]['at']} 已在镜 {rows[p]['镜']}")
    run_=[]
    for k in range(len(cues or [])+1):
        if k<len(cues or []) and k not in owners:run_.append(cues[k]["at"])
        elif run_:
            r.err("声音稿",run_[0]+("" if len(run_)==1 else f"–{run_[-1].removeprefix('句 ')}"),f"没有镜头覆盖：{len(run_)} 句")
            run_=[]
    return owners

def check_shots(r,rows,cues,scene_ids,sets,people,props,cps,rough):
    F="镜头"
    ordered(r,F,rows,"镜")
    for x in rows:x["_scene"]=whole(x["场"])
    owners=spans(r,rows,cues)
    secs=[];opening={};first={}
    for k,x in enumerate(rows):
        at=f'镜 {x["镜"] or "?"}';scene=x["_scene"]
        if scene is None:r.err(F,at,f"场不是正整数：{x['场'] or '空'}")
        elif scene_ids is not None and scene not in scene_ids:r.err(F,at,f"场不存在：{scene}")
        if people is not None:
            lost=[];odd=[];vague=[]
            for text in items(x["人物"]):
                name,look,same,p=cast(people,text)
                if not name or not same:lost.append(name or text)
                elif p is None:(odd if look else vague).append(f"{name}/{look}" if look else name)
                elif x["_n"]:first[label(p)]=min(first.get(label(p),x["_n"]),x["_n"])
            if lost:r.err(F,at,f"人物不在人物表：{'、'.join(lost)}")
            if odd:r.err(F,at,f"造型不在人物表：{'、'.join(odd)}")
            if vague:r.warn(F,at,f"没写是哪一套造型：{'、'.join(vague)}")
        for col,file in (("地点","场所"),("道具","道具")):
            if sets.get(file) is None:continue
            lost=[n for n in ([x[col]] if col=="地点" else items(x[col])) if n and n not in sets[file]]
            if lost:r.err(F,at,f"{col}不在{file}表：{'、'.join(lost)}")
        held=items(x["道具"]);things,bad=states(x["物件状态"])
        for part in bad:r.warn(F,at,f"物件状态认不出：{short(part,20)}，应为 名=状态｜见 或 名=状态｜不见")
        lost=[n for n,_,_ in things if sets.get("道具") is not None and n not in sets["道具"]]
        if lost:r.err(F,at,f"物件状态里的名不在道具表：{'、'.join(lost)}")
        lost=[n for n,_,seen in things if seen and n not in held]
        if lost:r.warn(F,at,f"物件状态标了见，道具栏里却没有：{'、'.join(lost)}")
        extra=[n for n,_,seen in things if not seen and n in held]
        if extra:r.warn(F,at,f"物件状态标了不见，道具栏里却有：{'、'.join(extra)}")
        if sets.get("道具") is not None:
            lost=[f"{n}={v}" for n,v,seen in things if seen and n in sets["道具"] and not any(p["名"]==n and v in p["状态变化"] for p in props)]
            if lost:r.warn(F,at,f"物件状态不在道具表的状态变化里：{'、'.join(lost)}")
        felt=[cues[c]["at"] for c in x["_c"] if any(w in cues[c]["line"] for w in SUBJECTIVE)]
        if felt and not x["禁项"]:r.warn(F,at,f"主观句的镜头没写禁项：{'、'.join(felt)}")
        for col in ("变化","画面多说","图文","动作瞬间","景别机位","地点"):      # 粗排就要填的栏
            if not x[col]:r.warn(F,at,f"{col}为空")
        if not rough and x["条号"] and not x["文字空位"]:r.warn(F,at,"有句子却没留文字空位")
        if x["图文"] not in ("","同","补","对"):r.warn(F,at,f"图文取值不对：{x['图文']}")
        if x["叙事层"] and not x["禁项"]:r.warn(F,at,"标了叙事层却没写禁项：写明这一层不许被当成什么")
        if x["运动"] not in ("","静") and "→" not in x["运动"]:r.warn(F,at,f"运动没写起点→终点：{short(x['运动'],20)}")
        if not rough and k<len(rows)-1 and not x["切点"]:r.warn(F,at,"切点为空")
        if not rough and k and not x["接上镜"]:r.warn(F,at,"接上镜为空")
        if k and x["变化"] and x["变化"]==rows[k-1]["变化"] and scene==rows[k-1]["_scene"]:
            r.warn(F,at,f"变化与上一镜相同：{short(x['变化'],20)}")
        sec=number(x["估秒"])
        if sec is None:r.warn(F,at,f"估秒不是数字：{x['估秒'] or '空'}")
        else:
            secs.append(sec)
            need=sum((cues[c]["n"]/cps+cues[c]["pause"])/len(owners[c]) for c in x["_c"])     # 跨镜的句子平分
            if sec<3:r.warn(F,at,f"估秒太短：{sec:g} 秒，不足 3 秒")
            if sec<need-.05:r.warn(F,at,f"估秒装不下：{sec:g} 秒，念完加停顿约需 {need:.1f} 秒")
        opening.setdefault(scene,[]).append(x["景别机位"])
    for scene,views in opening.items():
        if scene and not any(w in v for v in views[:2] for w in ("全景","远景","大全","大远","定场")):
            r.warn(F,f"场 {scene}","这一场没有定场图：前两镜的景别机位里没有 全景、远景 或 定场")
    same=sum(x["图文"]=="同" for x in rows)
    if rows and same/len(rows)>.3:r.warn(F,"整份",f"图文=同 偏多：{same}/{len(rows)} 镜，应不超过三成")
    for p in people or []:
        if not p["首次镜"] or not p["名"]:continue
        real=first.get(label(p))
        if whole(p["首次镜"])!=real:
            r.warn("人物",label(p),f"首次镜不符：写的 {p['首次镜']}，镜头表里{f'是 {real}' if real else '没有出现'}")
    total=sum(secs)
    r.stats[F]=dict(镜数=len(rows),估秒总和=round(total,1),每分钟镜数=round(len(rows)/total*60,1) if total else 0,
                    估秒中位数=statistics.median(secs) if secs else 0)

def show(title,rows,limit):
    """每类问题先出一条，再按顺序补满，免得一类刷屏。"""
    if not rows:return
    kind=lambda x:(x["file"],re.sub(r"\d+","",x["msg"].split("：")[0]))
    count={};lead=[];rest=[]
    for x in rows:
        count[kind(x)]=count.get(kind(x),0)+1
        (lead if count[kind(x)]==1 else rest).append(x)
    for x in (lead+rest)[:limit]:
        more=f"（同类共 {count[kind(x)]} 条）" if x in lead and count[kind(x)]>1 else ""
        print(title,x["file"],x["where"],short(x["msg"],60)+more)

def check(root,args):
    r=Report();got={}
    for file,(path,columns) in FILES.items():
        if not (root/path).exists():continue
        try:
            got[file]=table(root/path,columns) if columns else load(root/path)
        except ValueError as e:
            r.err(file,"整份",short(e,120) if columns else "编码不是 UTF-8" if isinstance(e,UnicodeDecodeError) else f"JSON 读不通：{short(e,90)}");continue
        if columns:
            for x in got[file]:
                if x["_多"]:r.err(file,f'第 {x["_行"]} 行',"格子多于表头：内容里有逗号时整格要加英文双引号")
    sets={};seen={}
    for x in got.get("镜头") or []:
        for n,s in onstage(x).items():seen[n]=seen.get(n,False) or s
    hidden={n for n,s in seen.items() if not s}      # 全片只标“不见”的道具，不用出图
    for file,need in (("人物",["固定描述"]),("场所",["平面关系","门窗外","机位"]),("道具",["外形"])):
        sets[file]=check_assets(r,root,file,got[file],need,hidden if file=="道具" else ()) if file in got else None
    events,scenes=got.get("事件表"),got.get("场次")
    if events is not None:check_events(r,events)
    scene_ids=check_scenes(r,scenes,events,sets["场所"]) if scenes is not None else None
    cues=check_voice(r,got["声音稿"],scenes,scene_ids,sets["人物"],args) if "声音稿" in got else None
    if "镜头" in got:check_shots(r,got["镜头"],cues,scene_ids,sets,got.get("人物"),got.get("道具"),args.chars_per_sec,args.rough)
    if "场所" in got and scenes is not None:check_light(r,got["场所"],scenes)
    if "道具" in got and "镜头" in got:check_motifs(r,got["道具"],got["镜头"])
    if "验收" in got:check_accept(r,got["验收"])
    out=folder(root)/"check.json"
    exists=[f for f,(p,_) in FILES.items() if (root/p).exists()]
    absent=[f for f in FILES if f not in exists]
    dump(out,dict(time=clock(),粗排=args.rough,files=dict(已查=exists,未建=absent),统计=r.stats,errors=r.errors,warnings=r.warnings))
    print(f"{'（粗排）' if args.rough else ''}已查 {'、'.join(exists) or '无'}{' ｜ 未建 '+'、'.join(absent) if absent else ''} ｜ 错 {len(r.errors)} 条，提醒 {len(r.warnings)} 条")
    v,s,a=(r.stats.get(k) for k in ("声音稿","镜头","验收"))
    if v:
        gap=f"，与目标差 {v['与目标差秒']:+.0f} 秒" if "与目标差秒" in v else ""
        print(f"声音稿 {v['句数']} 句（自述 {v['自述']}，对白 {v['对白']}），{v['总字数']} {LANG[lang]['unit']}，估 {mmss(v['估计秒'])}{gap}")
    if s:print(f"镜头 {s['镜数']} 镜，估 {mmss(s['估秒总和'])}，每分钟 {s['每分钟镜数']} 镜，中位 {s['估秒中位数']:g} 秒")
    if a:print(f"验收 {a['总数']} 项：通过 {a['通过']}，不过 {a['不过']}，未检查 {a['未检查']}")
    show("错",r.errors,8);show("提醒",r.warnings,6)
    print("其余见" if len(r.errors)>8 or len(r.warnings)>6 else "完整结果",rel(out,root))
    if r.errors:sys.exit(1)

def listed(ns,limit=12):
    return "、".join(map(str,ns[:limit]))+(f"…（共 {len(ns)} 个）" if len(ns)>limit else "")

def need(root,only):
    path=FILES["镜头"][0]
    if not (root/path).exists():return print(f"还没有镜头表 {path}，先排镜头再列备料")
    try:shots=table(root/path,SHOTS)
    except ValueError as e:return print(f"镜头表读不了，没有列备料：{short(e,120)}")
    book={}
    for file in ("人物","场所","道具"):
        where,columns=FILES[file];book[file]=[]
        if not (root/where).exists():continue
        try:book[file]=table(root/where,columns)
        except ValueError as e:print(f"{file}表读不了，按未建行算：{short(e,120)}")
    found={};used=set();base=dict(已有=[],没填=[],文件不在=[])
    for x in shots:
        n=whole(x["镜"]);at=n or x["镜"] or "?"
        base["没填" if not x["底图"] else "已有" if (root/x["底图"]).is_file() else "文件不在"].append(at)
        here={}         # 同一镜里重复写的只算一次；值是 表里的行、是否没写造型、入不入画
        for text in items(x["人物"]):
            name,look,same,p=cast(book["人物"],text)
            here["人物",label(p) if p else f"{name}/{look}" if look else name]=(p,bool(same and not look),True)
        for kind,file,ns in (("地点","场所",{x["地点"]:True}),("道具","道具",onstage(x))):
            for name,seen in ns.items():
                if name:here[kind,name]=(next((p for p in book[file] if p["名"]==name),None),False,seen)
        for (kind,name),(p,vague,seen) in here.items():
            if p:used.add((kind,name))
            image=p["采用图"] if p else "";ready=bool(image) and (root/image).is_file()
            lack=("" if ready else f"采用图文件不存在：{image}" if image else "采用图为空") if p else "没写是哪一套造型" if vague else "未建行"
            row=found.setdefault((kind,name),dict(类=kind,名=name,镜数=0,首次镜=n,镜号=[],已建行=bool(p),采用图=image,图在=ready,入画=False,缺=lack,注=""))
            row["镜数"]+=1;row["镜号"].append(at);row["入画"]|=seen
            if n:row["首次镜"]=min(row["首次镜"] or n,n)
    rows=sorted(found.values(),key=lambda x:-x["镜数"])
    for x in rows:
        if not x["入画"]:x.update(缺="" if x["已建行"] else x["缺"],注="不入画，不用出图")
    idle={kind:[label(p) for p in book[file] if p["名"] and (kind,label(p)) not in used]
          for kind,file in (("人物","人物"),("地点","场所"),("道具","道具"))}
    say=lambda x:"；".join(filter(None,(x["缺"],x["注"])))
    if only is not None:
        only=only.strip();person="/".join(v.strip() for v in only.replace("／","/").split("/")).rstrip("/")
        mine=lambda kind,name:name==only or kind=="人物" and person in (name,name.partition("/")[0])
        hit=[x for x in rows if mine(x["类"],x["名"])]
        for x in hit:print(x["类"],x["名"],f"{x['镜数']} 镜：{listed(x['镜号'],len(shots))}"+(f" ｜ {say(x)}" if say(x) else ""))
        rest=[(kind,name) for kind,ns in idle.items() for name in ns if mine(kind,name)]
        for kind,name in rest:print(kind,name,"没有镜头用到")
        if not hit+rest:print(f"没有镜头用到 {only}，设定表里也没有")
        return
    out=folder(root)/"need.json"
    dump(out,dict(time=clock(),镜数=len(shots),备料=rows,没有镜头用到=idle,底图=base))
    n=lambda kind:sum(x["类"]==kind for x in rows)
    vague=sum(x["缺"].startswith("没写") for x in rows);unseen=sum(not x["入画"] for x in rows)
    print(f"人物 {n('人物')} 项，地点 {n('地点')} 处，道具 {n('道具')} 件 ｜ 未建行 {sum(x['缺']=='未建行' for x in rows)}，"
          f"有行缺采用图 {sum(x['缺'].startswith('采用图') for x in rows)}"
          +(f"，没写造型 {vague}" if vague else "")+(f"，不入画 {unseen}" if unseen else ""))
    todo=[x for x in rows if x["缺"]]+[x for x in rows if x["注"] and not x["缺"]]
    for x in todo[:12]:print("缺" if x["缺"] else "注",x["类"],short(x["名"],24),f"{x['镜数']} 镜，首见镜 {x['首次镜'] or '?'}：{short(say(x),50)}")
    for kind,ns in idle.items():
        if ns:print(f"没有镜头用到 {kind} {len(ns)}：{short('、'.join(ns),60)}")
    print(f"底图 已有 {len(base['已有'])} 镜"+"".join(f"；{k} {len(base[k])} 镜"+(f"：{listed(base[k])}" if base[k] else "") for k in ("没填","文件不在")))
    print("其余见" if len(todo)>12 else "完整结果",rel(out,root))

def budget(args):
    m=args.minutes;lines=round(m*args.lines_per_min);own=round(lines*.7)
    print(f"{m:g} 分钟：约 {lines} 句，{round(m*args.shots_per_min)} 镜，{max(3,round(m/1.3))} 场")
    print(f"自述约 {own} 句，对白约 {lines-own} 句（七三开，取自第一人称的成片；有信、日记、第三人称旁白的另按实读估）")
    print(f"每句常规 {LANG[lang]['usual']} {LANG[lang]['unit']}，上限 {LANG[lang]['top']} {LANG[lang]['unit']}")
    print(f"按每分钟 {args.lines_per_min:g} 句、{args.shots_per_min:g} 镜估（默认值取自 9 分 20 秒、181 句、77 镜的成片），以试音实测为准")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    project_arg(p)
    sub=p.add_subparsers(dest="action",required=True)
    b=sub.add_parser("budget",help="按片长估句数、镜数、场数，不写文件")
    b.add_argument("--minutes",type=float,required=True,help="目标片长，分钟")
    b.add_argument("--lines-per-min",type=float,default=19.5,help="每分钟句数，默认 19.5")
    b.add_argument("--shots-per-min",type=float,default=8.2,help="每分钟镜数，默认 8.2")
    c=sub.add_parser("check",help="核对前期各表，结果写 work/log/check.json；有错退出码 1")
    c.add_argument("--max-chars",type=int,help="每句长度上限。中文按字，默认 16；英文按词，默认 24")
    c.add_argument("--chars-per-sec",type=float,help="语速。中文每秒字数，默认 3.8；英文每秒词数，默认 2.5")
    c.add_argument("--target-minutes",type=float,help="目标片长，分钟；给了就报差距")
    c.add_argument("--rough",action="store_true",help="粗分镜阶段用，先不查切点、接上镜和文字空位")
    n=sub.add_parser("need",help="从镜头表反查要备的人物、地点、道具，结果写 work/log/need.json；缺料不影响退出码，工程或参数不对仍会失败")
    n.add_argument("--name",help="只看这一项的全部镜号，不写文件；人物可写 名 或 名/造型")
    p.add_argument("--lang",choices=sorted(LANG),help="成片语言。不给就读公用设置里的“成片语言”，那里也没有按 en")
    args=p.parse_args()
    for k,v in vars(args).items():
        if type(v) in (int,float) and not (math.isfinite(v) and v>0):raise ValueError(f"--{k.replace('_','-')} 须为正数")
    root=args.project.expanduser().resolve()
    global lang
    said=(args.lang or setting(root,"成片语言","en")).lower()
    lang="zh" if said.startswith(("zh","中")) else "en"
    if args.action=="check":
        args.max_chars=args.max_chars or LANG[lang]["top"]
        args.chars_per_sec=args.chars_per_sec or LANG[lang]["rate"]
    if not root.is_dir():raise ValueError("工程目录不存在")
    if args.action=="budget":budget(args)
    elif args.action=="need":need(root,args.name)
    else:check(root,args)

if __name__=="__main__":
    run(main)
