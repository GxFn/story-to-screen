# Chinese names for tables, keys and values

Read this when the working language is Chinese (setting: Working language). The references give every header line in English. The scripts read the Chinese names below as the same columns, so a project can use either set. Use one set within a project: if a table has the same column under both names, or a line in `script.json` has the same key under both names with different values, the scripts report an error instead of choosing one.

Both languages are read in four places: the seven pre-production CSV files, seven keys of `script.json`, the older cue table for re-listening, and the must-answer table in `settings.md`. Everything else, in `jobs.json`, `picks.json`, `timeline.json` and `state.json`, uses the English keys shown in the references.

Do not mix this up with the film language. This file is about the language of the working tables; [Chinese](lang-zh.md) is about films whose voices and subtitles are Chinese.

## Tables

Each English header line is followed by its Chinese equivalent, column for column.

`events.csv`

`No,Chapter,Source location,Event,Category,Choice,Road not taken,Cause,Effect,Main chain,Handling,Loss if cut,Narrator's judgment,Notes`

`号,章,原书位置,事件,类别,选择,另一条路,前因,后果,主链,处理,删后损失,叙述者判断,备注`

`scenes.csv`

`Scene,Chapter,Name,Events,Location,Story day,Time,Key light,Weather,Value in,Value out,Intensity,Line budget,Key image`

`场,章,名,事件号,地点,故事日,钟点,主光,天气,进场值,出场值,强度,预算句,主意象`

`people.csv`

`Name,Look,Relation,Fixed description,Invariants,Costume,Approved image,First shot`

`名,造型,关系,固定描述,不可变特征,服装,采用图,首次镜`

`places.csv`

`Name,Provenance,Floor plan,Beyond doors and windows,Camera positions,Light sources,Light by time,Approved image`

`名,来历,平面关系,门窗外,机位,光源,各时段光,采用图`

`props.csv`

`Name,Form,Owner,State changes,Motif,Approved image`

`名,外形,归属,状态变化,母题,采用图`

`shots.csv`

`Shot,Scene,Lines,Change,Picture adds,Picture vs words,Action moment,Framing,Eyelines,People,Location,Props,Object states,Time and key light,First look,Text space,Motion,Cut point,Link from previous,Sound,Exclusions,Est seconds,Base image,Status,Narrative layer`

`镜,场,条号,变化,画面多说,图文,动作瞬间,景别机位,左右视线,人物,地点,道具,物件状态,时段主光,首看点,文字空位,运动,切点,接上镜,声音,禁项,估秒,底图,状态,叙事层`

`accept.csv`

`No,Step,Target,Check action,Pass condition,Result,Record`

`号,工序,对象,检查动作,通过条件,结果,记录`

## Keys in script.json

`i`, `ch`, `who`, `role`, `line` and `tag` are the same in both. The others:

| English | Chinese |
| --- | --- |
| `scene` | `场次` |
| `to` | `说给谁` |
| `intent` | `当下意图` |
| `job` | `作用` |
| `level` | `强弱` |
| `pause` | `停顿` |
| `source` | `出处` |

## Fixed values

| Where | English | Chinese |
| --- | --- | --- |
| Main chain | `yes` / `no` | `是` / `否` |
| Category | `core` / `filler` | `核心` / `填充` |
| Cause, only when the source gives no reason | `not given` | `原作未交代` |
| Handling | `keep` / `merge` / `summarize` / `cut` | `留` / `并` / `概述` / `删` |
| Picture vs words | `same` / `adds` / `counter` | `同` / `补` / `对` |
| Object states, whether it can be seen | `seen` / `unseen` | `见` / `不见` |
| Motion, when nothing moves | `static` | `静` |
| Motion, the means before the colon | `frame` / `effect` / `overlay` / `scroll` / `layers` / `frames` / `video` | `取景` / `程序` / `加层` / `长卷` / `分层` / `逐帧` / `生成` |
| Framing, for an establishing shot | `establishing` / `wide shot` / `full shot` / `long shot` | `定场` / `全景` / `大全` / `远景` / `大远` |
| Result | `pass` / `fail` / `unchecked` | `通过` / `不过` / `未检查` |
| `role` | `narration` / `dialogue` | `自述` / `对白` |
| `job`, on narration lines | `time` / `thought` / `unseen` / `judgment` / `link` / `voice` | `时间` / `心思` / `不在眼前` / `评断` / `转场` / `讲述人` |
| `who`, for a third-person narrator | `narrator` | `旁白`, `叙述者` |

Object states are written as name, state, a vertical bar, then whether it can be seen. Separate several entries with semicolons. The half-width and the full-width bar are both read:

```text
necklace=lost|unseen
项链=丢了｜不见
```

The spellings of the third-person narrator count as the same speaker. That covers counting lines and looking someone up; level comparison and recording anchors go by the exact spelling, so use one of them throughout. Names of characters are not merged; write each one the same way throughout.

## The older cue table read by review.py

`Line,Part and chapter,Speaker,Type,Take,Start,End,Text`

`条号,部与章,人物,类型,选条,开口,收声,稿件`

The `Take` (`选条`) column may be left out. The others are required. Here, unlike in the other tables, the two sets of names may be mixed; the same column under both names is still an error.

## Shared settings

The row names in the "Answer before starting" table of `settings.md`:

| English | Chinese |
| --- | --- |
| Release scope | 去处 |
| Film language | 成片语言 |
| Working language | 工作语言 |
| Project root | 工程放哪 |
| Image tool | 绘图工具 |
| Voice engine | 配音引擎 |

The scripts do not read the other settings. In “改过的默认” copy their English names; when talking with the user, call `Gates` 关卡, `Action animation` 动作动画, `Open style options` 画风备选数.

## Files the scripts write

The scripts used to write Chinese names into some files. They now write English ones whatever the working language is. A program of your own that reads these files by their Chinese names has to be changed; the skill's own scripts still read old projects. One thing changes for them: takes recorded before the language was stored in the take's JSON stay on disk but are not reused by `record.py`.

| File | What is in English now |
| --- | --- |
| `work/log/check.json` | Keys: `rough` (was `粗排`), `stats` (`统计`), and the names inside `files` and `stats`; table names such as `Shot list` (`镜头`); the text of errors and warnings. `length unit` is new, and so are `empty` and `unreadable` inside `files` |
| `work/log/need.json` | Keys: `shot count` (`镜数`), `assets` (`备料`), `not used in any shot` (`没有镜头用到`), `base images` (`底图`) and the keys inside them; values of `kind`: `person`, `place`, `prop` (`人物`, `地点`, `道具`) |
| `cues.json` of a voice master | Values of `role`: `narration`, `dialogue` (`自述`, `对白`). Keys are unchanged |
| `work/log/review/todo.csv` | Column names, status and automatic flags |
| `work/log/review/current.json` | Values of `role`, and automatic flags, which are stored as codes such as `same_speaker_switch` |
| `work/log/sheets/<name>/index.json` | Keys: `shot`, `frame`, `seconds` and the rest (`镜号`, `帧号`, `秒`). The index written by `cuts` had Chinese keys as well (`前镜`, `后镜`, `帧`, `秒`, `来源`) |

What you or the user wrote, such as names, notes and listening remarks, is never translated.

The scripts print in English whichever set is used. Step and state names in `resume` and the overview page `status.md` follow the working language.
