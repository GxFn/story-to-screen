# Independent audit

- **Facts it rests on**: the maker cannot see the steps they skipped, and cannot read where they failed to make things clear (Fact 9). So before the work at each audit point goes to the user, someone who took no part looks for faults: against a first-time viewer (Fact 1), against the source text (Fact 4), against its own stated commitments (Fact 9), against the average (Fact 6).
- **What it produces**: one audit record per audit point, with entries of three kinds: block, fix, note.
- **Done when**: every block is cleared, unverified items are reported separately, and the four counts are reported at handover.
- **Hard constraints**: the auditor took no part in production and changes nothing but its own record; the work is met before anything that explains it; every finding points to a place; only the auditor clears a block, and nothing is handed over while one stands; what could not be checked is written "unverified".

**What it blocks on.** The audit asks whether the film works, not whether a method was followed. It blocks on three things: a broken hard constraint, something that goes against what the user decided, and something a first-time viewer could not follow. A default the maker left with a recorded reason (`--decision`) is not a finding. A default left with no reason on record is a note, or a fix if something on screen suffers for it. Only two things reach the user: matters for the user to decide, and entries the two sides cannot settle.

**When the user said to go straight to the finished film**, the audits still run, at the same points. The auditor also checks that each gate choice is recorded as chosen on the user's behalf and not seen by them; one the user did not see, recorded as their approval, is a block. Entries the two sides cannot settle go into the delivery note, unless they are blocks: those are changed.

## Who audits

- Open a separate session or subtask. It has not seen the conversation from production.
- If another session cannot be opened, tell the user plainly that this step had no independent audit. Checking your own work does not count.
- It only reads the project. The one thing it may write is an audit record.

## When to send

By default, send at the six audit points in the table below (convention: sending every round is known to add back-and-forth over clearing items; see [Basis for the method](basis.md)). The style audit comes after the user has already looked: the options are shown once as they came out, which approves nothing, and the audit runs on the round with the kept ones marked, before round two.

Small changes between two points, such as a replaced image or a re-recorded line, are cleared by the production side with a before-and-after comparison, recorded in the process notes, and shown to the audit together at the next point. A re-issue of a delivered film that changes a few shots is cleared the same way. By default a full release audit is run again only when facts changed or a large part was remade: two films ran theirs to `-r5`, and `-r2` to `-r5` all reported zero (observed).

## What the production side hands over

Because whoever has read the questions or the user's words can no longer meet the work as a first-time viewer (Fact 1, Fact 9), the handoff note has three parts, and each goes to the same session only after the auditor has written down its answer to the one before; if that session cannot be written to again, put parts 2 and 3 in files it opens in turn. On three films the whole note went over at once with the answers in it, or the maker had to split it by hand (observed).

```text
Part 1, the work alone
Project: (path of the project root)
Audit point: (one from the table below)
Limits: open only the files named in the parts received so far; change and repair nothing; send nothing out
Blind viewing: (relative file paths, per the table below)
Write the record to: work/log/audit/03-board.md
Now: write your own retelling under "First impression", then ask for part 2

Part 2, the questions
Questions: (at the voice script and rough board, the five retelling questions, without answers; at the style point, the folder of source images and the matching task; elsewhere, skip this part)
Now: write the answers, then ask for part 3

Part 3, the comparison
Compare with: (relative file paths, per the table below)
Basis: (relative file paths of the measurements and sources behind any figure or claim in what is handed over; "none" if there are none)
What the user said: (what they decided, brought and permitted at this step, word for word, including what the shared settings record)
Recorded choices: (the `--decision` entries for defaults left, with their reasons, and for gates chosen on the user's behalf)
This production's conventions: (anything the files use that a reader would misread)
```

- The record is named with the step number plus a short English name for the step: `01-plan.md`, `03-board.md`, `04-style.md`, `05-voice.md`, `04-sample.md`, `07-release.md`. When two steps are audited together, use the later number. For a repeat audit, add `-r2`.
- At the release audit, Basis also lists where each earlier check is recorded: the version of the voice master that was listened through, the viewing of the sample scene, the cut strips. The rows for them are in `accept.csv`.
- A figure the audit cannot trace to a file is "unverified", so link the file from the work itself as well as from Basis.
- Do not give it: `work/process-notes.md`, the completed items and next step written in `work/log/state.json`, or the production side's comments on images and scripts.
- The light track has no event table, scene list or shot list. Wherever the table below asks for them, or for `pace.csv`, use `work/adapt/beats.md` instead. For the blind viewing give the cut copy of `plan.md` at the first point, as in the table; at the second, the Narration, Picture and Camera columns copied out as plain text, with the whole beat sheet as the comparison. Where the table asks for `core.md`, scene sheets, keys of `script.json` or `job`, answer from the beat sheet, or write that the item does not apply.

## What to look at, gate by gate

Each row says where faults are likely; where an item names a default, a recorded reason settles it. Where the user brought the thing, the items about finding or comparing it fall away; check that it was used as they gave it and gives the next step what it needs.

| Audit point | Blind viewing first | Then compare with | Focus |
| --- | --- | --- | --- |
| Adaptation plan | A copy of `plan.md` with the retelling questions and the user's words cut out | The whole `plan.md`, `source/`, `events.csv`, `core.md` | Take five events and check them in the source text; whether the main chain holds when read as "because … so …"; whether the "Road not taken" entries are invented; whether any core event was quietly cut |
| Voice script and rough board | The lines of `script.json` and, beside them, what each shot shows: the contact sheet if the board is drawn, otherwise the Lines, Change, Picture adds and Framing columns copied out. Read once, in order | `plan.md`, `core.md`, `script.json`, `scenes.csv`, `work/board/direction.md`, `shots.csv`, scene sheets, `work/board/motion.md`, `source/` | Whether the five questions can be answered from words and board together. An answer carried by the picture alone counts: do not ask for narration to be put back because the script by itself does not give it; whether narrative layers and exclusions match; whether the free shots come from the source text; from Framing alone, or the Camera column of a beat sheet: whether the film's heaviest moment can be told from the rest, and whether a scene sits at one size with no reason; whether every shot says if the camera moves; go through the voice script line by line against the source text for what was left out and what changed meaning, without sampling; for every narration line, cover it and read the shot it sits on, and list each line the audience would not miss, each line whose `job` does not hold, and each `voice` line the core card does not name; for a film in episodes, whether someone who has not seen the previous episode can get in from the start of this one |
| Style | The single images of all options of the round, shuffled, with no labels, bets or marks | The contact sheet with each option's bet and the ones the user kept marked; `look.md`, `refs.md`, the three things and the bet written for each version before drawing, the exclusions for this shot in `shots.csv` | Whether the versions can be told apart at postage-stamp size; whether what each seems to be about is the thesis it was given; whether each kept version's bet was delivered, the dropped ones being there only to be told apart from. In part 2, blind matching: from the folder of source images alone, say which pieces each version learned from, and report how many you matched once the table is open. It is a diagnosis and not a pass mark: a low count, recorded as a note, says a version may sit nearer the average than it looks. Whether a version resembles only one of the artists; with faces and hands cut out and put side by side, whether the versions draw people differently; whether the exclusions were kept; whether there is a machine look. For an open style, also how it was found, where only an untrue report or a channel used beyond its permission is a finding, and the way of searching is not: how many base styles sit in a medium an earlier film of this user used, going by the file names under `cases/`; whether the strands considered are listed; whether every platform the shared settings record as permitted has a line in `refs.md` with search terms and counts, or the reason it has none; whether the number of references reported is the actual number. For a style the user brought: whether the test image holds up beside theirs, and whether the faces, sizes and light it had not shown were tried |
| Voice audition | Listen to the reference takes, if you can listen | `jobs.json`, the take records, the matching lines in `script.json`; `picks.json` if it exists, though its absence at this stage is not a gap | Whether the same character sounds like one person; whether narration and dialogue can be told apart. If you cannot listen, check only the tables and state that you did not listen. For about ten jobs, leaving out the comparison set of a direction trial unless it was chosen, cover the text and read only `direction`: whether a listener could tell by ear that a take followed it. One that describes the picture or the motive is a note, unless the record shows it was chosen by listening |
| Sample scene (before the full production go-ahead) | The sample scene | `people.csv`, `places.csv`, `props.csv`, `shots.csv`, `accept.csv` | Whether people match the design tables; whether the layer switch can be seen; whether the acceptance checklist has checks specific to this film; whether the fastest camera move in the whole film and the closing transition are in it; for each moving shot, whether you can say with the sound off what changed, and whether the means in the shot list is the one used; for each shot that moves inside the picture, whether what moves looks right, and whether an action a body performs (a hand, an arm, a mouth) is animated only where the plan or the user allows it (setting: Action animation), with the same shot in stills beside it when the user is to choose; whether the size and frame rate proposed for the finished film are stated with where each comes from; whether the same thing in two neighbouring shots keeps the right count, seating and lamp positions; go through the cut strips of the sample one by one |
| Release | The contact sheet, looked through once with no sound; then the cut strips from start to end | The finished film, the cover, `script.json`, `accept.csv`, `pace.csv`, `work/timeline.json`, the verification report | Spot-check five items of the acceptance checklist by actually doing the check action once; compare about ten lines of subtitles with the voice script; whether listening through the voice master, the cut strips, and the sample's motion and text were each done at their own step: where the records say so, pick about three places and do the same; go through the finished film by the "Three checks on the finished film" section of [Timeline and delivery](finish.md); whether the count of the same thing is right across shots; whether the holds that depart from the film's own stated pace basis have a reason in the pace table, and whether the acceptance checklist has the row of hold counts |

If something needed for comparison is missing or will not open, write "unverified" and the reason for that item. It is neither a pass nor a block. Report the number separately at handover; the user decides whether to go on with them open.

In the shot list, an empty Narrative layer cell means that what the shot shows is happening in front of us. The village as he imagines it at this very moment is happening now but not in front of us, so it is marked. Record an entry only when the content shows that it is not in front of us and the cell is still empty.

## Check four things

Every finding must point to a file, a shot number, a line number or a position in the image. If it cannot, do not record it.

**Against a first-time viewer.** Before any question is seen, write an unprompted retelling in your own words: who this is, what they chose, what followed, what you expect next, and where you were lost. Where the work is single images or sound alone, say what you see or hear. Then answer the questions, then open the comparison. Where the retelling and the production side's intent do not match is where it was not made clear.

**Against the source text.** Take several places and check them there. Whether events, numbers of people, sums of money or order are wrong. Whether a character was given thoughts the source text does not state. Whether anything that was cut is needed later.

**Against its own stated commitments.** Whether what the user decided or brought was followed. Whether something written as not to be drawn is in the image. Whether the reported numbers match the actual ones. Whether skipped steps and defaults left were stated. Findings come most easily here.

**Against the average.** Whether the versions can still be told apart when shrunk. Whether an image looks machine-made. Whether a sentence reads like one anyone would write. Anything that would hold just as well for a different book counts as having said nothing.

## How to write the audit record

```text
# Step 04  Style  Independent audit

What was audited: (project path, date and time the audit began, which files were looked at)

## First impression
(the unprompted retelling, then the answers to the questions, kept as they were, not changed afterwards)

## Findings
No | Which of the four | Target | What was seen | Why it is a problem | Severity
1 | Against its own stated commitments | singles/04.png | The text says the eyes are not drawn; the image has eyes | The bet was not delivered, and this was not said | block

## Not checked
(which of the four, or which files, were not checked, and why)

## Problems with the skill itself
(rules that are unclear, that contradict each other, or that cause errors when followed; these are not the production side's fault)
```

- **Block**: one of the three things in "What it blocks on"; cannot go to the user until it is changed. **Fix**: should be changed; if there is no time it may be handed over as it is, but this must be stated. **Note**: kept on record only.
- A factual error, a broken exclusion, or a report that is not true (a wrong number, a bet not delivered and not said) is always a block: the user decides on what is reported.
- If no problems were found, write the record all the same, without padding.

## How the production side responds

- Under each entry in the same record, answer in one sentence: changed (point to where), not changed (give the reason, or the `--decision` that records it), or ask the user to decide.
- After the blocks are changed, send them back to be looked at again: to the original audit session if it still exists, otherwise to a new one that looks only at these entries.
- For entries that cannot be settled, set out both sides' words for the user as they are; do not choose on the user's behalf.
- Hand over the audit record with the work, and report the four counts: how many blocks, how many fixes, how many for the user to decide, how many unverified.

## What the audit does not judge

- **Whether it looks good.** That is for the user's eye. The audit may say "these four cannot be told apart"; it may not say "this one looks better".
- **Problems with the skill itself.** Record them in the section at the end.

## Its limits

- The auditor and the maker are mostly the same kind of model and share blind spots: an image neither finds machine-made may look so to the user at a glance. It has already read the famous works and cannot truly pass for a first-time viewer.
- Most of what it looks at is still, so it finds few of the faults that exist in time: films whose audit reported all zeros have been issued again afterwards (observed). So listening in order or watching at normal speed, where it cannot do them, is written down as unverified.
- What it reports is accurate; what it finds is little. When two delivered films were audited again (observed), every problem reported beyond the known list proved real, yet of the dozen or more places changed later, each audit found only one to three. What the user changes later is mostly a matter of how it feels to watch: the picture getting ahead of the words, pauses, an action left unexplained. Giving it the cut strips, or telling it how many places were changed later, made little difference.
- So passing the audit only means that this check found nothing, not that the film has no problems or that the user will approve it.
