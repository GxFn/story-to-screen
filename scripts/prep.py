"""Pre-production checks: budget by running time; check the event table, scene list, voice script, design tables, shot list and acceptance checklist against each other; list the assets the shot list needs."""
from project import argparse, Path, clock, code, dump, folder, load, project_arg, rel, run, setting, short
import csv, math, os, re, statistics, sys, unicodedata

MARGIN=1.2      # allowance for silence when estimating running time
# Column names, English and Chinese in the same order. Rows are always keyed by the English name.
EVENTS="No,Chapter,Source location,Event,Category,Choice,Road not taken,Cause,Effect,Main chain,Handling,Loss if cut,Narrator's judgment,Notes"
EVENTS_ZH="号,章,原书位置,事件,类别,选择,另一条路,前因,后果,主链,处理,删后损失,叙述者判断,备注"
SCENES="Scene,Chapter,Name,Events,Location,Story day,Time,Key light,Weather,Value in,Value out,Intensity,Line budget,Key image"
SCENES_ZH="场,章,名,事件号,地点,故事日,钟点,主光,天气,进场值,出场值,强度,预算句,主意象"
PEOPLE="Name,Look,Relation,Fixed description,Invariants,Costume,Approved image,First shot"
PEOPLE_ZH="名,造型,关系,固定描述,不可变特征,服装,采用图,首次镜"
PLACES="Name,Provenance,Floor plan,Beyond doors and windows,Camera positions,Light sources,Light by time,Approved image"
PLACES_ZH="名,来历,平面关系,门窗外,机位,光源,各时段光,采用图"
PROPS="Name,Form,Owner,State changes,Motif,Approved image"
PROPS_ZH="名,外形,归属,状态变化,母题,采用图"
SHOTS="Shot,Scene,Lines,Change,Picture adds,Picture vs words,Action moment,Framing,Eyelines,People,Location,Props,Object states,Time and key light,First look,Text space,Motion,Cut point,Link from previous,Sound,Exclusions,Est seconds,Base image,Status,Narrative layer"
SHOTS_ZH="镜,场,条号,变化,画面多说,图文,动作瞬间,景别机位,左右视线,人物,地点,道具,物件状态,时段主光,首看点,文字空位,运动,切点,接上镜,声音,禁项,估秒,底图,状态,叙事层"
ACCEPT="No,Step,Target,Check action,Pass condition,Result,Record"
ACCEPT_ZH="号,工序,对象,检查动作,通过条件,结果,记录"
FILES={"Event table":("work/adapt/events.csv",EVENTS),"Scene list":("work/adapt/scenes.csv",SCENES),
       "Voice script":("work/adapt/script.json",None),"People":("work/design/people.csv",PEOPLE),
       "Places":("work/design/places.csv",PLACES),"Props":("work/design/props.csv",PROPS),
       "Shot list":("work/board/shots.csv",SHOTS),"Acceptance checklist":("work/accept.csv",ACCEPT)}

TIMELINE="work/timeline.json"

HEADERS={}      # any accepted header, lower case → English column name
CHINESE={}      # English column name → Chinese one, for error messages
for en,zh in ((EVENTS,EVENTS_ZH),(SCENES,SCENES_ZH),(PEOPLE,PEOPLE_ZH),(PLACES,PLACES_ZH),(PROPS,PROPS_ZH),(SHOTS,SHOTS_ZH),(ACCEPT,ACCEPT_ZH)):
    for a,b in zip(en.split(","),zh.split(",")):
        HEADERS[a.lower()]=HEADERS[b]=a;CHINESE[a]=b
# Fixed values: Chinese → English, by column. Unknown values are left as written.
VALUES={"Main chain":{"是":"yes","否":"no"},"Category":{"核心":"core","填充":"filler"},
        "Handling":{"留":"keep","并":"merge","概述":"summarize","删":"cut"},
        "Picture vs words":{"同":"same","补":"adds","对":"counter"},
        "Result":{"通过":"pass","不过":"fail","未检查":"unchecked"}}
ROLES={"自述":"narration","对白":"dialogue"}
VOICE_KEYS={"场次":"scene","说给谁":"to","当下意图":"intent","作用":"job","强弱":"level","停顿":"pause","出处":"source"}
NARRATORS=("narrator","旁白","叙述者")      # third-person narrator, not in the people table
# What a narration line is for. A line that fits none of these is describing the picture.
JOBS={"时间":"time","心思":"thought","不在眼前":"unseen","评断":"judgment","转场":"link","讲述人":"voice"}
# Words that mark a line as subjective
SUBJECTIVE=re.compile(r"觉得|看上去|看起来|好像|似乎|仿佛|像是|\b(?:I\s+think|I\s+thought|I\s+feel|I\s+felt|seems|seemed|looks\s+like|looked\s+like|as\s+if|appears|appeared)\b",re.I)
# Words in Framing that mark an establishing shot. "wide" counts only when it is the whole cell: "wide eyes" is a close-up.
ESTABLISHING=re.compile(r"全景|远景|大全|大远|定场|\b(?:establishing|(?:wide|full|long)\s+shot)\b|^\s*wide\s*$",re.I)
STATIC=("","static","静")
# How a shot moves, cheapest first; written in Motion before a colon. See references/picture-motion.md.
MEANS={"取景":"frame","程序":"effect","加层":"overlay","长卷":"scroll","分层":"layers","逐帧":"frames","生成":"video"}
INNER=("effect","overlay","layers","frames","video")
def means(cell):
    """The means a Motion cell names before its colon, in English; '' if it names none."""
    head=re.split("[:：]",cell,maxsplit=1)[0].strip() if re.search("[:：]",cell) else ""
    m=fixed(head,MEANS)
    return m if m in MEANS.values() else ""
NO_MOTIF=("","no","none","-","否","无")

def fixed(v,known):
    """A fixed value in its English form, whichever language it was written in."""
    return known.get(v) or (v.lower() if v.lower() in known.values() else v)

def table(path,columns):
    """Read a CSV into a list of dicts keyed by the English column names, whether its header is
    English or Chinese. Trims cells and skips blank rows; the row number goes in "_line".
    Two headers that mean the same column are refused: picking one would hide what the other says."""
    try:
        with path.open(encoding="utf-8-sig",newline="") as f:
            reader=csv.reader(f)
            written=[c.strip() for c in next(reader,[])]
            head=[HEADERS.get(c.lower(),c) for c in written]
            twice=[c for c in dict.fromkeys(head) if c and head.count(c)>1]
            if twice:
                raise ValueError(f"Duplicate column{'s' if len(twice)>1 else ''}: "+"; ".join(
                    c+(f" ({CHINESE[c]})" if c in CHINESE else "")+": "+" and ".join(repr(w) for w,h in zip(written,head) if h==c) for c in twice))
            missing=[c for c in columns.split(",") if c not in head]
            if missing:raise ValueError(f"Missing column{'s' if len(missing)>1 else ''}: "+", ".join(f"{c} ({CHINESE[c]})" for c in missing))
            rows=[]
            for cells in reader:
                cells=[c.strip() for c in cells]
                if not any(cells):continue
                row=dict(zip(head,cells+[""]*(len(head)-len(cells))))
                for c,known in VALUES.items():
                    if c in row:row[c]=fixed(row[c],known)
                if row.get("Cause","").strip().lower() in NOT_GIVEN:row["Cause"]="";row["_gap"]=True
                row["_line"]=reader.line_num;row["_extra"]=any(cells[len(head):])
                rows.append(row)
            return rows
    except UnicodeDecodeError:
        raise ValueError("Not UTF-8: save it again as a UTF-8 CSV") from None
    except csv.Error as e:
        raise ValueError(f"CSV cannot be read: {e}") from None

def whole(v):
    if type(v)==int:return v if v>0 else None
    return int(v) if isinstance(v,str) and re.fullmatch(r"\d+",v.strip()) and int(v)>0 else None

def number(v):
    try:x=float(re.sub(r"\s*(秒|s|sec|seconds)$","",str(v).strip()))
    except ValueError:return None
    return x if math.isfinite(x) and x>=0 else None

# Written in the Cause cell when the source deliberately gives no reason. Not the same as an empty cell.
NOT_GIVEN={"not given","原作未交代"}

def names(s):
    return [x for x in re.split(r"[、,，;；\s]+",s) if x]

def items(s):       # names may contain spaces, so split on commas and semicolons only
    return [x.strip() for x in re.split(r"[、,，;；]",s) if x.strip()]

def listing(xs):
    return ", ".join(xs)

def many(n,word):
    return f"{n} {word}{'' if n==1 else 's'}"

def label(x):       # how a design table row is called: name, or name/look
    return x["Name"]+(f'/{x["Look"]}' if x.get("Look") else "")

def cast(people,text):
    """Match "name" or "name/look" in a shot to a row of the people table. Returns name, look, number of rows with that name, matching row."""
    name,_,look=(v.strip() for v in text.replace("／","/").partition("/"))
    same=[p for p in people if p["Name"]==name]
    if look:hit=next((p for p in same if p["Look"]==look),None)
    else:hit=same[0] if len(same)==1 else None
    return name,look,len(same),hit

def states(s):
    """Split Object states into a list of (name, state, seen or not) and the parts that cannot be read."""
    good=[];bad=[]
    for part in filter(None,(v.strip() for v in re.split(r"[；;]",s))):
        m=re.fullmatch(r"([^=｜|]*[^=｜|\s])\s*=\s*([^｜|\s][^｜|]*)[｜|]\s*(见|不见|seen|unseen)",part,re.I)
        good.append((m[1],m[2].strip(),m[3].lower() in ("见","seen"))) if m else bad.append(part)
    return good,bad

# "in scene 3", "from scenes 2-4", "第 3 场后": where a state holds, not part of the state itself
SCENE_AT=(r"[(（\[]?\s*(?:\b(?:(?:in|from|at|by|since|until|after|before|during)\s+)?(?:the\s+)?scenes?\s*\d+(?:\s*(?:[-–—~～]|to|and)\s*\d+)?(?:\s+onwards?)?(?![A-Za-z0-9])"
          r"|[在从自到至于]?\s*(?:第\s*[\d一二三四五六七八九十百]+|(?<!\d)\d+)\s*(?:[-–—~～至到]\s*第?\s*[\d一二三四五六七八九十百]+\s*)?场戏?(?:以后|之后|以前|之前|开始|[里中内时起后前末初])?)\s*[)）\]]?")
SCENE_EDGE=re.compile(rf"^{SCENE_AT}|{SCENE_AT}$")
# "shot 12", "镜 1–4", or a bare "02" or "104–110" in front of a state: which shots it holds in
SHOT_NUMS=r"\d+(?:\s*(?:[-–—~～至到]|to|and)\s*\d+)*"
SHOT_SEEN=r"\s*[〔\[(（【]\s*(?:见|不见|seen|unseen)\s*[〕\])）】]\s*"
# with "shot" or "镜" in front the number may touch the state; a bare number needs a space or a seen mark after it, so "3 coins" is kept but "3枚" is not cut
SHOT_LEAD=re.compile(rf"^(?:(?:shots?|镜)\s*{SHOT_NUMS}(?![A-Za-z0-9])\s*(?:{SHOT_SEEN})?|{SHOT_NUMS}(?:\s+(?=\D)|{SHOT_SEEN}|$))",re.I)

def plain(s):
    return " ".join(s.split()).casefold()

def state_names(cell):
    """State names a State changes cell lists. Entries are split at commas, semicolons, full stops, slashes
    and arrows, and once more at full stops and semicolons only, so a state with a comma of its own is found;
    in "scene 3: lost", "lost=in scene 3" or "shots 1-4, 10 [seen] coiled", each side of the sign counts,
    with and without the scene or shot mark in front of it."""
    got=set()
    fine=re.split(r"[；;，,、。/／→\n]|->|\.(?=\s|$)",cell)
    whole=re.split(r"[；;。\n]|\.(?=\s|$)",cell)   # a state may have a comma of its own
    for item in fine+whole:
        for part in [item]+re.split(r"[=＝:：]",item):
            part=plain(part);got.add(part)
            while True:
                bare=SHOT_LEAD.sub("",SCENE_EDGE.sub("",part).strip(" .。:：=＝·")).strip(" .。:：=＝·")
                if bare==part:break
                part=bare
            got.add(part)
    return got-{""}

def mentions(cell,state):
    """Whether the state stands in the cell as words of its own, though not as a whole entry. "unopened" does not mention "open"."""
    cell,state=plain(cell),plain(state)
    if re.search(r"[\u3400-\u9fff]",state):return state in cell
    return bool(re.search(rf"(?<!\w){re.escape(state)}(?!\w)",cell))

def onstage(x):
    """Props this shot involves → on screen or not. On screen: listed in Props, or a state marked seen. Off screen: only marked unseen."""
    got={}
    for n,_,seen in states(x["Object states"])[0]:got[n]=got.get(n,False) or seen
    return {**got,**dict.fromkeys(items(x["Props"]),True)}

LANG={"zh":dict(unit="characters",rate=3.8,top=16,usual="8–14"),      # 3.8 characters per second comes from a finished Chinese film
      "en":dict(unit="words",rate=2.5,top=24,usual="10–18")}          # the English numbers are starting points, not verified on a finished film
lang="zh"
LATIN="A-Za-z0-9À-ÖØ-öø-ɏḀ-ỿ"

def chars(s):
    """Length of a line: words in English, characters in Chinese."""
    if lang=="en":      # letters with accents are part of the word: Naïve, café
        return len(re.findall(rf"[{LATIN}][{LATIN}\u0300-\u036f'’-]*",unicodedata.normalize("NFC",s)))
    return sum(c.isalnum() for c in s)

def mmss(s):
    return f"{int(round(s))//60}:{int(round(s))%60:02d}"

class Report:
    def __init__(self):self.errors=[];self.warnings=[];self.stats={}
    def err(self,file,where,msg):self.errors.append(dict(file=file,where=where,msg=msg))
    def warn(self,file,where,msg):
        """A message that starts with "Default: " is a departure from a default, cleared by a recorded reason.
        Any other is a doubt the script cannot settle: the table is fixed or the place is explained."""
        self.warnings.append(dict(file=file,where=where,msg=msg,sort="default" if msg.startswith("Default: ") else "check"))

def unique(r,file,lead,rows,key):
    seen=set()
    for x in rows:
        v=x[key]
        if not v:r.err(file,f'row {x["_line"]}',f"Column {key} is empty")
        elif v in seen:r.err(file,f"{lead}{v}",f"Duplicate {key}")
        seen.add(v)
    return seen-{""}

def unique_people(r,rows):
    seen=set();marks={}
    for x in rows:
        if not x["Name"]:r.err("People",f'row {x["_line"]}',"Column Name is empty");continue
        pair=(x["Name"],x["Look"])
        if pair in seen:r.err("People",label(x),"Duplicate Name and Look")
        seen.add(pair);marks.setdefault(x["Name"],{})[x["Invariants"] or "empty"]=1
    for name,kinds in marks.items():
        if len(kinds)>1:r.warn("People",name,f"Invariants differ between rows of the same person: {' / '.join(kinds)}")
    return set(marks)

def ordered(r,file,rows,key):
    seen=set();last=0;at=key.lower()
    for x in rows:
        n=x["_n"]=whole(x[key])
        if n is None:r.err(file,f'row {x["_line"]}',f"{key} number is not a positive whole number: {x[key] or 'empty'}")
        elif n in seen:r.err(file,f"{at} {n}",f"Duplicate {at} number")
        elif n<last:r.err(file,f"{at} {n}",f"{key} number goes backwards: it comes after {last}")
        if n:seen.add(n);last=max(last,n)
    return seen

def check_chain(r,rows,main):
    """Join causes and effects into an undirected graph and see whether every main chain event can be reached from the first. Cut events are not on the path."""
    near={}
    rows=[x for x in rows if x["Handling"]!="cut"]
    for x in rows:
        for n in names(x["Cause"])+names(x["Effect"]):
            near.setdefault(x["No"],set()).add(n);near.setdefault(n,set()).add(x["No"])
    ids={x["No"] for x in rows}-{""};seen=set(main[:1]);todo=main[:1]
    while todo:
        new=(near.get(todo.pop(),set())&ids)-seen
        seen|=new;todo+=new
    for n in dict.fromkeys(main):
        if n not in seen:r.warn("Event table",f"event {n}",f"Main chain is broken: without the cut events, this cannot be reached from event {main[0]}")

def check_events(r,rows):
    F="Event table"
    ids=unique(r,F,"event ",rows,"No")
    main=[x for x in rows if x["Main chain"]=="yes"]
    by={x["No"]:x for x in rows if x["No"]}
    for x in rows:
        at=f'event {x["No"] or "?"}'
        for k in ("Category","Main chain","Handling"):
            if x[k] not in VALUES[k].values():r.err(F,at,f"{k} has an unknown value: {x[k] or 'empty'}")
        for k in ("Cause","Effect"):
            lost=[n for n in names(x[k]) if n not in ids]
            if lost:r.err(F,at,f"{k} points to events that do not exist: {listing(lost)}")
            if x["No"] in names(x[k]):r.err(F,at,f"{k} points to the event itself")
        for mine,theirs in (("Effect","Cause"),("Cause","Effect")):
            for n in names(x[mine]):
                other=by.get(n)
                if other and n!=x["No"] and x["No"] not in names(other[theirs]):
                    r.warn(F,f"event {n}",f"{theirs} does not list {x['No']}: event {x['No']} has {n} under {mine}, so only one side is filled in")
        if x["Handling"]=="cut":
            if x["Main chain"]=="yes":r.err(F,at,"A main chain event cannot be cut: set Main chain to no first")
            elif x["Category"]=="core":r.warn(F,at,"A core event is cut: put it in the adaptation plan for the user to decide")
            if not x["Loss if cut"]:r.err(F,at,"The event is cut but Loss if cut is empty")
        if x["Category"]=="core":
            gone=[k for k in ("Choice","Road not taken") if not x[k]]
            if gone:r.warn(F,at,f"Core event without a choice, empty cells: {listing(gone)}")
    for x in main[1:]:
        if not x["Cause"] and not x.get("_gap"):r.warn(F,f'event {x["No"]}',"Main chain event has no Cause. If the source deliberately gives none, write 'not given' (原作未交代) in the cell")
    for x in main[:-1]:
        if not x["Effect"]:r.warn(F,f'event {x["No"]}',"Main chain event has no Effect")
    check_chain(r,rows,[x["No"] for x in main if x["No"]])
    r.stats[F]={"total":len(rows),"main chain":len(main)}
    if any(x.get("_gap") for x in rows):r.stats[F]["cause not given"]=sum(1 for x in rows if x.get("_gap"))
    return ids

def check_scenes(r,rows,events,places):
    F="Scene list"
    ids=ordered(r,F,rows,"Scene")
    used=set()
    for x in rows:
        at=f'scene {x["Scene"] or "?"}'
        refs=names(x["Events"]);used.update(refs)
        if events is not None:
            lost=[n for n in refs if n not in {e["No"] for e in events}]
            if lost:r.err(F,at,f"Events not in the event table: {listing(lost)}")
        if places is not None and x["Location"] not in places:r.err(F,at,f"Location not in the places table: {x['Location'] or 'empty'}")
        gone=[k for k in ("Story day","Time","Key light","Value in","Value out","Key image") if not x[k]]
        if gone:r.warn(F,at,f"Empty cells: {listing(gone)}")
        if x["Value in"] and x["Value in"]==x["Value out"]:r.warn(F,at,"Default: a scene changes something: here Value in and Value out are the same. If this film means it, record why with --decision")
        if x["Intensity"] and whole(x["Intensity"]) not in range(1,6):r.warn(F,at,f"Intensity is not a whole number from 1 to 5: {x['Intensity']}")
        if x["Line budget"] and number(x["Line budget"]) is None:r.warn(F,at,f"Line budget is not a number: {x['Line budget']}")
    for e in events or []:
        if e["Main chain"]=="yes" and e["Handling"] in ("keep","merge") and e["No"] not in used:
            r.err("Event table",f'event {e["No"]}',"Main chain event is not in any scene")
    r.stats[F]=len(rows)
    return ids

def filled(v):
    return v is not None and str(v).strip()!=""

def equal(a,b):
    """Whether two ways of writing a value say the same: 1 and "1", 0.5 and "0.5 s"."""
    if str(a).strip()==str(b).strip():return True
    x,y=number(a),number(b)
    return x is not None and x==y

def voice_row(x):
    """One entry of script.json with English keys and role, and the pairs of twin keys that disagree.
    An English key that is filled in wins over its Chinese twin; if the two disagree the caller reports it."""
    x=dict(x);clash=[]
    for zh,en in VOICE_KEYS.items():
        if not filled(x.get(zh)):continue
        if not filled(x.get(en)):x[en]=x[zh]
        elif not equal(x[en],x[zh]):clash.append(f"{en}={short(x[en],20)}, {zh}={short(x[zh],20)}")
    if isinstance(x.get("role"),str):x["role"]=fixed(x["role"].strip(),ROLES)
    if isinstance(x.get("job"),str):x["job"]=fixed(x["job"].strip(),JOBS)
    return x,clash

def recorded(root):
    """What has been recorded, one entry for each file: name, lines in order, running time. The timeline comes first,
    because its voiceA and voiceB are what the film uses; then the cue sheets mix.py writes, newest first.
    A line whose times cannot be read is kept without them, so that it still counts as a line of that recording."""
    got=[]
    sheets=[p for p in (root/"work/voice/mix").glob("*/cues.json") if p.is_file()]
    good=lambda v:type(v) in (int,float) and math.isfinite(v) and v>=0
    for path in [root/TIMELINE]+sorted(sheets,key=lambda p:p.stat().st_mtime,reverse=True):
        try:doc=load(path)
        except (ValueError,OSError):continue
        final=path==root/TIMELINE
        rows=doc.get("subs" if final else "rows") if isinstance(doc,dict) else None
        if not isinstance(rows,list) or not rows:continue
        lines=[]
        for x in rows:
            x=x if isinstance(x,dict) else {}
            a,b=(x.get(k) for k in (("voiceA","voiceB") if final else ("a","b")))
            lines.append(dict(i=x.get("i"),line=str(x.get("line") or "").strip(),who=voice_name(x.get("who")),span=(a,b) if good(a) and good(b) and a<b else None))
        top,rate=(doc.get("frames"),doc.get("fps")) if final else (doc.get("dur"),1)
        got.append(dict(name=rel(path,root),lines=lines,at=path.stat().st_mtime,run=top/rate if good(top) and good(rate) and top and rate else None))
    return got

def voice_name(who):
    """One name for a speaker: the narrator's names all mean one voice."""
    who=str(who or "").strip()
    return "narrator" if who.lower() in NARRATORS else who

def same_line(c,x):
    """Whether a recorded line is this line of the script: number, words, and speaker where the recording names one."""
    return type(x["i"])==int and x["i"]==c["i"] and x["line"]==c["line"] and x["who"] in ("",c["who"])

def match_recording(cues,sources):
    """Give each line of the script its recorded time in c["said"], always from one recording only. Returns that recording and
    whether it is the whole script as it stands: the same lines in the same order, none missing and none left over."""
    def whole(s):
        xs=s["lines"];at=[x["span"] for x in xs]
        return s["run"] and len(xs)==len(cues) and all(at) and all(map(same_line,cues,xs)) and all(p[0]<=q[0] for p,q in zip(at,at[1:])) and at[-1][1]<=s["run"]+.05
    def found(s):
        by={}
        for x in s["lines"]:
            if x["span"] and type(x["i"])==int:by.setdefault(x["i"],x)
        return [by[c["i"]]["span"] if c["i"] in by and same_line(c,by[c["i"]]) else None for c in cues]
    s=max(filter(whole,sources),key=lambda s:s["at"],default=None);full=s is not None      # of two recordings of this script, the newer file is the one in use
    if not full:s=max(sources,key=lambda s:sum(map(bool,found(s))),default=None)
    spans_=found(s) if s else [None]*len(cues)
    for c,span in zip(cues,spans_):c["said"]=span
    return (s,full) if any(spans_) else (None,False)

def check_voice(r,data,scenes,scene_ids,people,args,sources):
    F="Voice script"
    if not isinstance(data,list):
        r.err(F,"whole file","Wrong structure: it must be an array");return None
    seen=set();last=None;cues=[];streak=[];voice=[None]
    def close():
        if len(streak)>8:r.warn(F,f"line {streak[0]}–{streak[-1]}",f"Default: one speaker runs at most 8 lines without a change of speaker or a pause of 2 seconds or more: {len(streak)} here. If this film means it, record why with --decision")
        streak.clear()
    for k,x in enumerate(data,1):
        if not isinstance(x,dict):
            r.err(F,f"entry {k}","Wrong structure: it must be an object");continue
        x,clash=voice_row(x)
        wrong={}        # text fields that hold null, a number, an object or an array; they are not turned into text
        for key in ("who","role","line"):
            if key in x and (x[key] is None or isinstance(x[key],(dict,list,int,float))):
                wrong[key]="null" if x[key] is None else "an object" if isinstance(x[key],dict) else "an array" if isinstance(x[key],list) else "a number or true/false: put it in quotes";x[key]=None
        get=lambda key:"" if x.get(key) is None else str(x[key]).strip()
        i=x.get("i");good=type(i)==int and i>0
        at=f"line {i}" if good else f"entry {k}"
        if not good:r.err(F,at,f"i is not a positive whole number: {short(i,20)}")
        elif i in seen:r.err(F,at,"Duplicate i")
        seen.add(i if good else None)
        for key,kind in wrong.items():r.err(F,at,f"{key} must be text, not {kind}")
        for pair in clash:r.err(F,at,f"Two keys for the same thing disagree: {pair}")
        role,line,scene=get("role"),get("line"),whole(x.get("scene"))
        if "role" not in wrong and role not in ROLES.values():r.err(F,at,f"role has an unknown value: {role or 'empty'}")
        if not line and "line" not in wrong:r.err(F,at,"line is empty")
        if scene is None:r.err(F,at,f"scene is not a positive whole number: {get('scene') or 'empty'}")
        else:
            if scene_ids is not None and scene not in scene_ids:r.err(F,at,f"scene does not exist: {scene}")
            if last and scene<last:r.err(F,at,f"scene goes backwards: {last} → {scene}")
            last=scene
        n=chars(line);pause=number(x.get("pause")) or 0
        if n>args.max_chars:r.warn(F,at,f"Default: a line holds at most {args.max_chars} {LANG[lang]['unit']}: {n} here. If this film means it, record why with --decision")
        who=get("who");person=voice_name(who)
        if person!=voice[0]:close()      # count by person only: narration turning into dialogue is still the same voice
        voice[0]=person
        streak.append(i if good else f"entry {k}")
        if role=="dialogue" and not get("intent"):r.warn(F,at,"Dialogue without intent")
        job=get("job") if role=="narration" else ""
        if job and job not in JOBS.values():r.warn(F,at,f"job has an unknown value: {short(job,20)}. Use one of {', '.join(JOBS.values())}")
        if pause>=2:close()
        if not get("ch"):r.warn(F,at,"ch is missing: assembly and re-listening need the chapter number")
        elif whole(x.get("ch")) is None:r.err(F,at,f"ch is not a positive whole number: {get('ch')}")
        if get("pause") and number(x.get("pause")) is None:r.err(F,at,f"pause is not a number of seconds: {get('pause')}")
        if get("level") and whole(x.get("level")) not in (1,2,3,4,5):r.warn(F,at,f"level must be 1 to 5: {get('level')}")
        if not get("source"):r.warn(F,at,"source is empty")
        if not who:
            if "who" not in wrong:r.err(F,at,"who is empty")
        elif people is not None and who not in people and who.lower() not in NARRATORS:
            r.warn(F,at,f"who is not in the people table: {who}")
        cues.append(dict(i=i if good else None,at=at,role=role,scene=scene,n=n,line=line,who=person,
                         pause=pause,job=job))
    close()
    source,full=match_recording(cues,sources)
    for c in cues:c["locked"]=full and source["name"]==TIMELINE;c["whole"]=full
    if not cues:
        r.warn(F,"whole file","No lines yet");return cues
    total=sum(c["n"] for c in cues)
    if lang=="en" and total<len(cues):
        r.warn(F,"whole file",'The film language is taken as English, but the lines hold almost no English words: fill in "Film language" in shared settings, or add --lang zh')
    est=total/args.chars_per_sec*MARGIN+sum(c["pause"] for c in cues)      # the allowance applies to reading time only; written pauses are added as they are
    own=sum(c["role"]=="narration" for c in cues);talk=sum(c["role"]=="dialogue" for c in cues)
    told=[c for c in cues if c["role"]=="narration"];blank=[c["at"].split()[-1] for c in told if not c["job"]]
    if blank:r.warn(F,"narration",f"{many(len(blank),'narration line')} with no job: name its main job, one of {', '.join(JOBS.values())}; or, if the whole sentence is already told by the picture, cut the sentence. Line {', '.join(blank)}")
    jobs={j:sum(c["job"]==j for c in told) for j in JOBS.values()}
    r.stats[F]={"lines":len(cues),"narration":own,"dialogue":talk,"narration share":round(own/len(cues),3),
                "narration share by length":round(sum(c["n"] for c in told)/total,3) if total else 0,
                "narration by job":{**{j:n for j,n in jobs.items() if n},**({"none":len(blank)} if blank else {})},
                "length":total,"length unit":LANG[lang]["unit"],"estimated seconds":round(est,1)}
    length,how=est,"estimated"
    if full:
        length,how=source["run"],"measured"
        r.stats[F]["measured"]={"lines":len(cues),"running seconds":round(length,1),"from":source["name"]}
    elif source:
        length,how=sum(c["said"][1]-c["said"][0] if c["said"] else c["n"]/args.chars_per_sec*MARGIN for c in cues)+sum(c["pause"] for c in cues),"estimated, partly from recorded lines,"
        n=sum(bool(c["said"]) for c in cues)
        r.stats[F]["partly measured"]={"lines":n,"estimated running seconds":round(length,1),"from":source["name"],"recorded but not in the script as it stands":len(source["lines"])-n}
    if args.target_minutes:
        gap=length/(args.target_minutes*60)-1
        r.stats[F]["seconds off target"]=round(length-args.target_minutes*60,1)
        if abs(gap)>.1:r.warn(F,"whole file",f"Running time is off target: {how} {mmss(length)}, target {mmss(args.target_minutes*60)} ({gap:+.0%})")
    for s in scenes or []:
        want=number(s["Line budget"])
        if want and s["_n"]:
            got=sum(c["scene"]==s["_n"] for c in cues)
            if abs(got-want)/want>.3+1e-9:r.warn("Scene list",f'scene {s["_n"]}',f"Default: the number of lines stays within 30% of Line budget: {got} written, budget {want:g}. If this film means it, record why with --decision")
    return cues

def check_assets(r,root,file,rows,required,hidden=()):
    ids=unique_people(r,rows) if file=="People" else unique(r,file,"",rows,"Name")
    for x in rows:
        at=x["Name"] and label(x) or f'row {x["_line"]}'
        gone=[k for k in required if not x[k]]
        if gone:r.warn(file,at,f"Empty cells: {listing(gone)}")
        if not x["Approved image"]:
            if x["Name"] not in hidden:r.warn(file,at,"Approved image is empty")
        elif not (root/x["Approved image"]).is_file():r.warn(file,at,f"Approved image file not found: {x['Approved image']}")
    r.stats[file]=len(rows)
    return ids

def check_light(r,places,scenes):
    for p in places:
        here=[x for x in scenes if p["Name"] and x["Location"]==p["Name"]]
        if not p["Light by time"] and any(len({x[k] for x in here if x[k]})>1 for k in ("Time","Key light")):
            when=dict.fromkeys(f'{x["Time"]} {x["Key light"]}'.strip() for x in here)
            r.warn("Places",p["Name"],f"Light by time is empty, but the scene list uses this place at several times: {listing(filter(None,when))}")

def check_motifs(r,props,shots):
    for p in props:
        if not p["Name"] or p["Motif"].lower() in NO_MOTIF:continue
        n=sum(p["Name"] in onstage(x) for x in shots)
        if n<3:r.warn("Props",p["Name"],f"Default: a motif appears, changes and returns: {many(n,'shot')} here, so see whether it does all three. If this film means it, record why with --decision")

def check_accept(r,rows):
    F="Acceptance checklist";kinds=("pass","fail","unchecked")
    unique(r,F,"item ",rows,"No")
    for x in rows:
        at=f'item {x["No"]}' if x["No"] else f'row {x["_line"]}'
        x["Result"]=x["Result"] or "unchecked"
        if x["Result"] not in kinds:r.err(F,at,f"Result has an unknown value: {x['Result']}, use unchecked, pass or fail")
        gone=[k for k in ("Check action","Pass condition") if not x[k]]
        if gone:r.warn(F,at,f"Empty cells: {listing(gone)}")
    r.stats[F]=dict(total=len(rows),**{k:sum(x["Result"]==k for x in rows) for k in kinds})

def spans(r,rows,cues):
    """Turn Lines into positions in the voice script, stored in x["_c"]; then check coverage, order and overlap."""
    F="Shot list";where={}
    for k,c in enumerate(cues or []):
        if c["i"]:where.setdefault(c["i"],k)
    owners={};before=-1
    for pos,x in enumerate(rows):
        x["_c"]=[];at=f'shot {x["Shot"] or "?"}'
        if not x["Lines"]:continue
        m=re.fullmatch(r"(\d+)(?:\s*[-–—~～]\s*(\d+))?",x["Lines"])
        if not m:
            r.err(F,at,f"Lines cannot be read: {x['Lines']}, write 12 or 12-15");continue
        if cues is None:continue
        a=int(m[1]);b=int(m[2] or a)
        lost=[str(n) for n in dict.fromkeys((a,b)) if n not in where]
        if lost:
            r.err(F,at,f"Lines not in the voice script: {listing(lost)}");continue
        a,b=where[a],where[b]
        if b<a:
            r.err(F,at,f"Lines range is reversed: {x['Lines']}");continue
        if a<before:r.err(F,at,f"Lines go backwards: {x['Lines']} comes after {cues[before]['at']}")
        before=a
        x["_c"]=list(range(a,b+1))
        for k in x["_c"]:owners.setdefault(k,[]).append(pos)
        off=[str(cues[k]["i"]) for k in x["_c"] if cues[k]["scene"]!=x["_scene"]]
        if off:r.err(F,at,f"Shot and lines are in different scenes: shot in scene {x['Scene'] or '?'}, line {listing(off[:5])}")
    for k,own in sorted(owners.items()):
        for p,q in zip(own,own[1:]):
            if not (q==p+1 and rows[p]["_c"][-1]==k==rows[q]["_c"][0]):
                r.warn(F,f'shot {rows[q]["Shot"]}',f"Lines covered twice: {cues[k]['at']} is already in shot {rows[p]['Shot']}")
    run_=[]
    for k in range(len(cues or [])+1):
        if k<len(cues or []) and k not in owners:run_.append(cues[k]["at"])
        elif run_:
            r.err("Voice script",run_[0]+("" if len(run_)==1 else f"–{run_[-1].removeprefix('line ')}"),f"Not covered by any shot: {many(len(run_),'line')}")
            run_=[]
    return owners

def shared_lines(rows):
    """Rows in groups: neighbouring shots that share a line stand together, every other shot alone."""
    groups=[]
    for x in rows:
        if groups and set(groups[-1][-1]["_c"])&set(x["_c"]):groups[-1].append(x)
        else:groups.append([x])
    return groups

def check_recorded(r,group,cues):
    """Recorded lines against Est seconds, for one shot or for neighbouring shots a line runs across, taken together.
    Once the whole script is in the timeline, that decides durations and Est seconds is only a record."""
    lines=[cues[c] for c in sorted({c for x in group for c in x["_c"]})];secs=[number(x["Est seconds"]) for x in group]
    if not group[0]["_recorded"] or lines[0]["locked"] or None in secs:return
    # A recording of another version of the script may have had other lines in between, so there only the lines themselves count.
    need=lines[-1]["said"][1]-lines[0]["said"][0] if lines[0]["whole"] else sum(c["said"][1]-c["said"][0] for c in lines)
    if sum(secs)<need-.05:
        at=f'shot {group[0]["Shot"] or "?"}'+(f'–{group[-1]["Shot"] or "?"}' if len(group)>1 else "")
        r.warn("Shot list",at,f"Est seconds is shorter than the recorded lines: {sum(secs):g} s{' for these shots together' if len(group)>1 else ''}, the recording takes {need:.1f} s")

def check_shots(r,rows,cues,scene_ids,sets,people,props,cps,rough):
    F="Shot list"
    ordered(r,F,rows,"Shot")
    for x in rows:x["_scene"]=whole(x["Scene"])
    owners=spans(r,rows,cues)
    groups=shared_lines(rows)
    for g in groups:
        for x in g:x["_recorded"]=bool(x["_c"]) and all(cues[c]["said"] for y in g for c in y["_c"])
    secs=[];opening={};first={}
    for k,x in enumerate(rows):
        at=f'shot {x["Shot"] or "?"}';scene=x["_scene"]
        if scene is None:r.err(F,at,f"Scene is not a positive whole number: {x['Scene'] or 'empty'}")
        elif scene_ids is not None and scene not in scene_ids:r.err(F,at,f"Scene does not exist: {scene}")
        if people is not None:
            lost=[];odd=[];vague=[]
            for text in items(x["People"]):
                name,look,same,p=cast(people,text)
                if not name or not same:lost.append(name or text)
                elif p is None:(odd if look else vague).append(f"{name}/{look}" if look else name)
                elif x["_n"]:first[label(p)]=min(first.get(label(p),x["_n"]),x["_n"])
            if lost:r.err(F,at,f"People not in the people table: {listing(lost)}")
            if odd:r.err(F,at,f"Look not in the people table: {listing(odd)}")
            if vague:r.warn(F,at,f"Look not given: {listing(vague)}")
        for col,file in (("Location","Places"),("Props","Props")):
            if sets.get(file) is None:continue
            lost=[n for n in ([x[col]] if col=="Location" else items(x[col])) if n and n not in sets[file]]
            if lost:r.err(F,at,f"{col} not in the {file.lower()} table: {listing(lost)}")
        held=items(x["Props"]);things,bad=states(x["Object states"])
        for part in bad:r.warn(F,at,f"Object state cannot be read: {short(part,20)}, write name=state|seen or name=state|unseen")
        lost=[n for n,_,_ in things if sets.get("Props") is not None and n not in sets["Props"]]
        if lost:r.err(F,at,f"Object states name props not in the props table: {listing(lost)}")
        lost=[n for n,_,seen in things if seen and n not in held]
        if lost:r.warn(F,at,f"Marked seen in Object states but not listed in Props: {listing(lost)}")
        extra=[n for n,_,seen in things if not seen and n in held]
        if extra:r.warn(F,at,f"Marked unseen in Object states but listed in Props: {listing(extra)}")
        if sets.get("Props") is not None:
            lost=[];unsure=[]
            for n,v,seen in things:
                cells=[p["State changes"] for p in props if p["Name"]==n]
                if not seen or not cells or any(plain(v) in state_names(c) for c in cells):continue
                (unsure if any(mentions(c,v) for c in cells) else lost).append(f"{n}={v}")
            if lost:r.warn(F,at,f"Object state not in State changes of the props table: {listing(lost)}")
            if unsure:r.warn(F,at,f"State cannot be matched exactly: {listing(unsure)}; in State changes of the props table, write each state as an entry of its own")
        felt=[cues[c]["at"] for c in x["_c"] if SUBJECTIVE.search(cues[c]["line"])]
        if felt and not x["Exclusions"]:r.warn(F,at,f"Shot of a subjective line has no Exclusions: {listing(felt)}")
        for col in ("Change","Picture adds","Picture vs words","Action moment","Framing","Location"):      # columns due at the rough pass
            if not x[col] and not (col=="Picture vs words" and not x["Lines"]):r.warn(F,at,f"{col} is empty")      # a shot with no lines has no words to compare with
        if not rough and x["Lines"] and not x["Text space"]:r.warn(F,at,"Shot has lines but Text space is empty")
        if x["Picture vs words"] and x["Picture vs words"] not in VALUES["Picture vs words"].values():r.warn(F,at,f"Picture vs words has an unknown value: {x['Picture vs words']}")
        if x["Narrative layer"] and not x["Exclusions"]:r.warn(F,at,"Narrative layer is set but Exclusions is empty: write what this layer must not be taken for")
        if x["Motion"].lower() not in STATIC and "→" not in x["Motion"]:r.warn(F,at,f"Motion does not give start→end: {short(x['Motion'],20)}")
        x["_means"]="not set" if not x["Motion"] else "static" if x["Motion"].lower() in STATIC else means(x["Motion"]) or "no means"
        if not rough and k<len(rows)-1 and not x["Cut point"]:r.warn(F,at,"Cut point is empty")
        if not rough and k and not x["Link from previous"]:r.warn(F,at,"Link from previous is empty")
        if k and x["Change"] and x["Change"]==rows[k-1]["Change"] and scene==rows[k-1]["_scene"]:
            r.warn(F,at,f"Change is the same as in the previous shot: {short(x['Change'],20)}")
        sec=number(x["Est seconds"])
        if sec is None:r.warn(F,at,f"Est seconds is not a number: {x['Est seconds'] or 'empty'}")
        else:
            secs.append(sec)
            if sec<.5:r.warn(F,at,f"Default: a shot lasts at least 0.5 s: Est seconds is {sec:g} s. If this film means it, record why with --decision")
            need=sum((cues[c]["n"]/cps+cues[c]["pause"] if not cues[c]["said"] else cues[c]["said"][1]-cues[c]["said"][0]+cues[c]["pause"])/len(owners[c]) for c in x["_c"])     # a line that spans shots is split evenly
            if not x["_recorded"] and sec<need-.05:r.warn(F,at,f"Est seconds cannot hold the lines, by an estimate that ends once they are recorded: {sec:g} s, reading and pauses need about {need:.1f} s")
        opening.setdefault(scene,[]).append(x["Framing"])
    for g in groups:
        check_recorded(r,g,cues)
    for scene,views in opening.items():
        if scene and not any(ESTABLISHING.search(v) for v in views[:2]):
            r.warn(F,f"scene {scene}","Default: one of the first two shots of a scene establishes the place, its Framing saying establishing, wide, full shot or long shot. If this film means it, record why with --decision")
    voiced=[x for x in rows if x["Lines"]];same=sum(x["Picture vs words"]=="same" for x in voiced)
    if voiced and same/len(voiced)>.3:r.warn(F,"whole file",f"Default: at most 30% of the shots that have lines say the same as the words: {same} of {len(voiced)} here. If this film means it, record why with --decision")
    for p in people or []:
        if not p["First shot"] or not p["Name"]:continue
        real=first.get(label(p))
        if whole(p["First shot"])!=real:
            r.warn("People",label(p),f"First shot does not match: the table says {p['First shot']}, the shot list {f'says {real}' if real else 'never shows them'}")
    total=sum(secs)
    bare=[str(x["_shot"]) if x.get("_shot") else x["Shot"] for x in rows if x.get("_means")=="no means"]
    if bare:r.warn(F,"motion",f"{many(len(bare),'moving shot')} with no means: write one of {', '.join(MEANS.values())} before a colon, then start→end. Shot {', '.join(bare)}")
    unset=[str(x["_shot"]) if x.get("_shot") else x["Shot"] for x in rows if x.get("_means")=="not set"]
    if unset:r.warn(F,"motion",f"{many(len(unset),'shot')} with nothing in Motion: write static, or the means, a colon, start→end and the reason. A camera that holds is written too. Shot {', '.join(unset)}")
    moves={m:sum(x.get("_means")==m for x in rows) for m in ("static",*MEANS.values(),"no means","not set")}
    inner=[str(x["_shot"]) if x.get("_shot") else x["Shot"] for x in rows if x.get("_means") in INNER]
    if inner:r.warn(F,"motion",f"Default: an action a body performs is shown by a cut. It may be animated at a place the user named, or one the maker proposed and the user kept (told to go straight to the finished film: one the maker chose and recorded as chosen on their behalf), by default at most three in a film (setting: Action animation). A thing that moves on its own may move. {many(len(inner),'shot')} to look at, with motion inside the picture: {', '.join(inner)}")
    r.stats[F]={"shots":len(rows),"estimated seconds":round(total,1),"shots per minute":round(len(rows)/total*60,1) if total else 0,
                "median seconds":statistics.median(secs) if secs else 0,"past 4 seconds":sum(s>4 for s in secs),
                "motion":{m:n for m,n in moves.items() if n}}

def kind(x):
    """What an entry is about: its table, and its message up to the details, without the numbers."""
    return x["file"],re.sub(r"\d+","",x["msg"].removeprefix("Default: ").split(": ")[0])

def show_warnings(rows):
    """One line for each kind: how many, the first few places, the message once. Doubts to check come before departures from a default."""
    groups={}
    for x in rows:groups.setdefault((x["sort"],*kind(x)),[]).append(x)
    for (sort,file,_),xs in sorted(groups.items(),key=lambda g:g[0][0]!="check"):
        at=list(dict.fromkeys(x["where"] for x in xs))
        print(f"{sort.capitalize()}: {file}, "+(at[0] if len(xs)==1 else f"{len(xs)} of this kind ({listing(at[:4])}{', …' if len(at)>4 else ''})")
              +f": {'for the first, ' if len({x['msg'] for x in xs})>1 else ''}{short(xs[0]['msg'].removeprefix('Default: '),700)}")
    return len(groups)<len(rows)

def show(title,rows,limit):
    """Print one of each kind first, then fill up in order, so that one kind does not flood the screen."""
    if not rows:return
    count={};lead=[];rest=[]
    for x in rows:
        count[kind(x)]=count.get(kind(x),0)+1
        (lead if count[kind(x)]==1 else rest).append(x)
    for x in (lead+rest)[:limit]:
        more=f" ({count[kind(x)]} of this kind)" if x in lead and count[kind(x)]>1 else ""
        print(f"{title}: {x['file']}, {x['where']}: {short(x['msg'],150)}{more}")

def check(root,args):
    r=Report();got={}
    status={k:[] for k in ("checked","empty","unreadable","not created")}
    for file,(path,columns) in FILES.items():
        if not (root/path).exists():status["not created"].append(file);continue
        try:
            got[file]=table(root/path,columns) if columns else load(root/path)
        except (ValueError,OSError) as e:
            status["unreadable"].append(file)
            r.err(file,"whole file",short(e,700) if columns else "Not UTF-8" if isinstance(e,UnicodeDecodeError) else f"JSON cannot be read: {short(e,90)}");continue
        status["unreadable" if not isinstance(got[file],list) else "checked" if got[file] else "empty"].append(file)
        if columns:
            for x in got[file]:
                if x["_extra"]:r.err(file,f'row {x["_line"]}',"More cells than headers: put double quotes around a cell that contains a comma")
    sets={};seen={}
    for x in got.get("Shot list") or []:
        for n,s in onstage(x).items():seen[n]=seen.get(n,False) or s
    hidden={n for n,s in seen.items() if not s}      # props only ever marked unseen need no image
    for file,need in (("People",["Fixed description"]),("Places",["Floor plan","Beyond doors and windows","Camera positions"]),("Props",["Form"])):
        sets[file]=check_assets(r,root,file,got[file],need,hidden if file=="Props" else ()) if file in got else None
    events,scenes=got.get("Event table"),got.get("Scene list")
    if events is not None:check_events(r,events)
    scene_ids=check_scenes(r,scenes,events,sets["Places"]) if scenes is not None else None
    cues=check_voice(r,got["Voice script"],scenes,scene_ids,sets["People"],args,recorded(root)) if "Voice script" in got else None
    if "Shot list" in got:check_shots(r,got["Shot list"],cues,scene_ids,sets,got.get("People"),got.get("Props"),args.chars_per_sec,args.rough)
    if "Places" in got and scenes is not None:check_light(r,got["Places"],scenes)
    if "Props" in got and "Shot list" in got:check_motifs(r,got["Props"],got["Shot list"])
    if "Acceptance checklist" in got:check_accept(r,got["Acceptance checklist"])
    out=folder(root)/"check.json"
    dump(out,dict(time=clock(),rough=args.rough,files=status,stats=r.stats,errors=r.errors,warnings=r.warnings))
    print(f"{'(rough) ' if args.rough else ''}Checked: {listing(status['checked']) or 'nothing'}"
          +(" | Empty: "+listing(f"{f} (0 rows)" for f in status["empty"]) if status["empty"] else "")
          +"".join(f" | {k.capitalize()}: {listing(status[k])}" for k in ("unreadable","not created") if status[k])
          +f" | {many(len(r.errors),'error')}, {many(len(r.warnings),'warning')}"
          +(f" ({sum(x['sort']=='check' for x in r.warnings)} to check, {sum(x['sort']=='default' for x in r.warnings)} against a default)" if r.warnings else ""))
    v,s,a=(r.stats.get(k) for k in ("Voice script","Shot list","Acceptance checklist"))
    if v:
        gap=f", {v['seconds off target']:+.0f} s against the target" if "seconds off target" in v else ""
        print(f"Voice script: {many(v['lines'],'line')} (narration {v['narration']}, dialogue {v['dialogue']}), {v['length']} {v['length unit']}, estimated {mmss(v['estimated seconds'])}{'' if 'measured' in v or 'partly measured' in v else gap}")
        if "measured" in v:print(f"Recorded: all {many(v['lines'],'line')}, in {v['measured']['from']}; running time measured {mmss(v['measured']['running seconds'])}{gap}")
        if "partly measured" in v:
            m=v["partly measured"];more=m["recorded but not in the script as it stands"]
            print(f"Recorded: {m['lines']} of {many(v['lines'],'line')}, in {m['from']}"+(f", which also holds {many(more,'line')} not in the script as it stands" if more else "")
                  +f"; not a recording of this whole script, so running time is an estimate, partly from recorded lines: {mmss(m['estimated running seconds'])}{gap}")
        if v["narration"]:print(f"Narration: {v['narration share by length']:.0%} of the script by length"+("; by job: "+", ".join(f"{j} {n}" for j,n in v["narration by job"].items()) if v["narration by job"] else ""))
    if s:print(f"Shot list: {many(s['shots'],'shot')}, estimated {mmss(s['estimated seconds'])}, {s['shots per minute']} shots per minute, median {s['median seconds']:g} s"
                  +(f"; {many(s['past 4 seconds'],'row')} past 4 s, a default to look at in the pacing pass" if "past 4 seconds" in s else ""))
    if s and set(s["motion"])-{"not set"}:print("Motion: "+", ".join(f"{m} {n}" for m,n in s["motion"].items()))
    if a:print(f"Acceptance checklist: {many(a['total'],'item')}, pass {a['pass']}, fail {a['fail']}, unchecked {a['unchecked']}")
    show("Error",r.errors,8);more=show_warnings(r.warnings)
    print("The rest is in" if len(r.errors)>8 or more else "Full result in",rel(out,root))
    if r.errors:sys.exit(1)

def listed(ns,limit=12):
    return listing(map(str,ns[:limit]))+(f"…, {len(ns)} in all" if len(ns)>limit else "")

def no_shots(root,why):
    """Without a shot list there is no asset list. The old one belongs to earlier shots, so it is set aside where it cannot be taken for the new one."""
    print("Shot list cannot be read; no asset list made");print(why)
    old=folder(root)/"need.json"
    if old.is_file():
        aside=old.with_name("need.stale.json");os.replace(old,aside)
        print("The asset list made earlier is out of date, renamed to",rel(aside,root))
    sys.exit(1)

def need(root,only):
    path=FILES["Shot list"][0]
    if not (root/path).exists():no_shots(root,f"{path} not found. Lay out the shots first, then list the assets")
    try:shots=table(root/path,SHOTS)
    except (ValueError,OSError) as e:no_shots(root,f"{path}: {short(e,700)}")
    book={}
    for file in ("People","Places","Props"):
        where,columns=FILES[file];book[file]=[]
        if not (root/where).exists():continue
        try:book[file]=table(root/where,columns)
        except ValueError as e:print(f"The {file.lower()} table cannot be read, its entries count as having no row: {short(e,700)}")
    NO_ROW,NO_LOOK="no row in the table","look not given"
    found={};used=set();base={"present":[],"empty":[],"file not found":[]}
    for x in shots:
        n=whole(x["Shot"]);at=n or x["Shot"] or "?"
        base["empty" if not x["Base image"] else "present" if (root/x["Base image"]).is_file() else "file not found"].append(at)
        here={}         # repeats within one shot count once; the value is: table row, look missing, on screen
        for text in items(x["People"]):
            name,look,same,p=cast(book["People"],text)
            here["person",label(p) if p else f"{name}/{look}" if look else name]=(p,bool(same and not look),True)
        for kind,file,ns in (("place","Places",{x["Location"]:True}),("prop","Props",onstage(x))):
            for name,seen in ns.items():
                if name:here[kind,name]=(next((p for p in book[file] if p["Name"]==name),None),False,seen)
        for (kind,name),(p,vague,seen) in here.items():
            if p:used.add((kind,name))
            image=p["Approved image"] if p else "";ready=bool(image) and (root/image).is_file()
            lack=("" if ready else f"approved image file not found: {image}" if image else "approved image is empty") if p else NO_LOOK if vague else NO_ROW
            row=found.setdefault((kind,name),{"kind":kind,"name":name,"shot count":0,"first shot":n,"shots":[],"has row":bool(p),"approved image":image,"image exists":ready,"on screen":False,"missing":lack,"note":""})
            row["shot count"]+=1;row["shots"].append(at);row["on screen"]|=seen
            if n:row["first shot"]=min(row["first shot"] or n,n)
    rows=sorted(found.values(),key=lambda x:-x["shot count"])
    for x in rows:
        if not x["on screen"]:x.update(missing="" if x["has row"] else x["missing"],note="never on screen, no image needed")
    idle={kind:[label(p) for p in book[file] if p["Name"] and (kind,label(p)) not in used]
          for kind,file in (("person","People"),("place","Places"),("prop","Props"))}
    say=lambda x:"; ".join(filter(None,(x["missing"],x["note"])))
    if only is not None:
        only=only.strip();person="/".join(v.strip() for v in only.replace("／","/").split("/")).rstrip("/")
        mine=lambda kind,name:name==only or kind=="person" and person in (name,name.partition("/")[0])
        hit=[x for x in rows if mine(x["kind"],x["name"])]
        for x in hit:print(x["kind"],x["name"],f"in {many(x['shot count'],'shot')}: {listed(x['shots'],len(shots))}"+(f" | {say(x)}" if say(x) else ""))
        rest=[(kind,name) for kind,ns in idle.items() for name in ns if mine(kind,name)]
        for kind,name in rest:print(kind,name,"is not used in any shot")
        if not hit+rest:print(f"{only} is not used in any shot and is not in the design tables")
        return
    out=folder(root)/"need.json"
    dump(out,{"time":clock(),"shot count":len(shots),"assets":rows,"not used in any shot":idle,"base images":base})
    n=lambda kind:sum(x["kind"]==kind for x in rows)
    vague=sum(x["missing"]==NO_LOOK for x in rows);unseen=sum(not x["on screen"] for x in rows)
    print(f"People {n('person')}, places {n('place')}, props {n('prop')} | no row in the table {sum(x['missing']==NO_ROW for x in rows)}, "
          f"row without an approved image {sum(x['missing'].startswith('approved image') for x in rows)}"
          +(f", look not given {vague}" if vague else "")+(f", never on screen {unseen}" if unseen else ""))
    todo=[x for x in rows if x["missing"]]+[x for x in rows if x["note"] and not x["missing"]]
    for x in todo[:12]:print("Missing:" if x["missing"] else "Note:",x["kind"],short(x["name"],24)+",",f"{many(x['shot count'],'shot')}, first in shot {x['first shot'] or '?'}: {short(say(x),100)}")
    for kind,ns in idle.items():
        if ns:print(f"Not used in any shot, {kind}: {len(ns)} ({short(listing(ns),60)})")
    print(f"Base images: present {len(base['present'])}"+"".join(f"; {k} {len(base[k])}"+(f" (shots: {listed(base[k])})" if base[k] else "") for k in ("empty","file not found")))
    print("The rest is in" if len(todo)>12 else "Full result in",rel(out,root))

def budget(args):
    m=args.minutes;lines=round(m*args.lines_per_min);L=LANG[lang];share=args.narration_share
    if share is not None and not 0<=share<=1:raise ValueError("--narration-share must be from 0 to 1")
    print(f"{m:g} min: about {many(lines,'line')}, {many(round(m*args.shots_per_min),'shot')}, {max(3,round(m/1.3))} scenes")
    if share is None:print("Narration and dialogue: not split. The one measured split, 70/30, comes from one first-person film in Chinese; for a third-person narrator, much talk, letters or diaries, time a read-through of each kind of text, then give --narration-share")
    else:
        own=round(lines*share);print(f"Narration about {many(own,'line')}, dialogue about {many(lines-own,'line')} (a {share:.0%}/{1-share:.0%} split, as given)")
    print(f"Usual line length {L['usual']} {L['unit']}, limit {L['top']} {L['unit']}"+(" (English figures not yet tested by reading aloud)" if lang=="en" else ""))
    print(f"Based on {args.lines_per_min:g} lines and {args.shots_per_min:g} shots per minute (the defaults come from one film of 9 min 20 s, 181 lines, 77 shots); go by what the voice audition measures")
    print(f"A shot here is a row of the shot list. Paced as Pace in references/storyboard.md says, allow for up to twice as many stills, about {round(m*args.shots_per_min)*2}; one film was counted")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    project_arg(p)
    LANG_HELP='film language; may stand before or after the subcommand. If not given, "Film language" in shared settings is used, and en if that is unanswered'
    p.add_argument("--lang",choices=sorted(LANG),help=LANG_HELP)
    sub=p.add_subparsers(dest="action",required=True)
    b=sub.add_parser("budget",help="estimate lines, shots and scenes from the running time; writes no file")
    b.add_argument("--minutes",type=float,required=True,help="target running time in minutes")
    b.add_argument("--lines-per-min",type=float,default=19.5,help="lines per minute, default 19.5")
    b.add_argument("--shots-per-min",type=float,default=8.2,help="shots per minute, default 8.2")
    b.add_argument("--narration-share",type=float,help="share of the lines that are narration, from 0 (no narration) to 1 (nothing else); if not given, lines are not split. One first-person film in Chinese ran 0.7")
    c=sub.add_parser("check",help="check the pre-production tables and write work/log/check.json. Errors are hard constraints and give exit code 1. Warnings are printed one line per kind: Check is a doubt the script cannot settle, so fix the table or explain the place; Default is a departure from a default, cleared by a reason recorded with --decision. Running time is measured only from a recording of the whole script as it stands (work/timeline.json or work/voice/mix/*/cues.json)")
    c.add_argument("--max-chars",type=int,help="longest line before a warning: characters in Chinese, default 16; words in English, default 24")
    c.add_argument("--chars-per-sec",type=float,help="speaking rate: characters per second in Chinese, default 3.8; words per second in English, default 2.5")
    c.add_argument("--target-minutes",type=float,help="target running time in minutes; if given, the difference is reported")
    c.add_argument("--rough",action="store_true",help="for the rough board: skip Cut point, Link from previous and Text space")
    n=sub.add_parser("need",help="list the people, places and props the shot list needs and write work/log/need.json; missing assets do not change the exit code. If the shot list is missing or cannot be read, exit code 1, and an earlier need.json is renamed to need.stale.json")
    n.add_argument("--name",help="show every shot number for this one item and write no file; for a person, write name or name/look")
    for q in (b,c,n):q.add_argument("--lang",choices=sorted(LANG),default=argparse.SUPPRESS,help=LANG_HELP)      # SUPPRESS: a value given before the subcommand stays
    args=p.parse_args()
    for k,v in vars(args).items():
        if k!="narration_share" and type(v) in (int,float) and not (math.isfinite(v) and v>0):raise ValueError(f"--{k.replace('_','-')} must be a positive number")
    root=args.project.expanduser().resolve()
    global lang
    lang=args.lang or code(setting(root,"Film language"))
    if args.action=="check":
        args.max_chars=args.max_chars or LANG[lang]["top"]
        args.chars_per_sec=args.chars_per_sec or LANG[lang]["rate"]
    if not root.is_dir():raise ValueError("The project folder does not exist")
    if args.action=="budget":budget(args)
    elif args.action=="need":need(root,args.name)
    else:check(root,args)

if __name__=="__main__":
    run(main)
