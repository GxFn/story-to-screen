# Independent audit

- **Facts it rests on**: the maker cannot see the steps they skipped, and cannot read where they failed to make things clear (Fact 9). So find someone who took no part to check. The four things it checks each answer to one fact: against a first-time viewer (Fact 1), against the source text (Fact 4), against its own stated commitments (Fact 9), against the average (Fact 6).
- **What it produces**: one audit record per audit point, with entries of three kinds: block, fix, note.
- **Done when**: every block is cleared, unverified items are reported separately, and the four counts are reported at handover.

Before the work at each audit point goes to the user, find someone who took no part in production to look for faults. The auditor first looks only at the finished work, then compares it with the source text and with what the production side wrote down, checks it against the list on this page, and writes an audit record. The production side answers entry by entry. What does not pass is not handed over.

The purpose is that the user does not have to check every step in person. Only two things reach the user: matters for the user to decide, and entries the two sides cannot settle.

## Who audits

- Open a separate session or subtask. It has not seen the conversation from production and does not read the production side's explanations.
- If another session cannot be opened, tell the user plainly that this step had no independent audit. Checking your own work does not count: the maker cannot see the steps they skipped.
- It only reads the project. The one thing it may write is an audit record. It does not edit the script, make images, or repair anything for the production side.

## When to send

Send only at the six audit points in the table below (convention). One of them comes after the user has already looked: the style options are shown once as they came out, unchecked, and the style audit runs on the round with the kept options marked, before round two. That first showing approves nothing, so it is not a handover. Small changes between two points, such as replacing an image, moving a subtitle or re-recording a line, are cleared by the production side with a before-and-after comparison, recorded in the process notes, and shown to the audit together at the next point. Six is a convention, not a measured optimum: what sending every round is known to add is back-and-forth over clearing items (see [Basis for the method](basis.md)).

## What the production side hands over

Write a handoff note and paste it to the audit session. It has only these lines:

```text
Project: (path of the project root)
Audit point: (one from the table below; if two steps are audited together, say so, e.g. "voice script and rough board")
Blind viewing first: (relative file paths, per the table below)
Then compare with: (relative file paths, per the table below)
Basis: (relative file paths of the measurements and sources behind any figure or claim in what is handed over, e.g. the timed read-through behind a running time; "none" if there are no such figures)
Questions to answer after the blind viewing: (for audit points with retelling questions, copy the five questions here as they are, questions only)
What the user has permitted: (what the user has said may be done at this step, quoted word for word, including what is recorded in the shared settings, e.g. "you may use my account to look at a certain platform that needs a login", "the release scope is friends only")
Write the record to: work/log/audit/03-board.md
```

- The record is named with the step number plus a short English name for the step: `01-plan.md`, `03-board.md`, `04-style.md`, `05-voice.md`, `04-sample.md`, `07-release.md`. When two steps are audited together, use the later number. For a repeat audit, add `-r2` at the end.
- At the release audit, Basis also lists where each earlier check is recorded: the version of the voice master that was listened through, the viewing of the sample scene, the cut strips. The rows for them are in `accept.csv`.
- Basis is evidence, not the story of how the work was made. A figure the audit cannot trace to a file is "unverified", so link the file from the work itself as well (observed: on one film the timing behind the running time was left off the note, and the audit could not check it).
- Do not give it: `work/process-notes.md`, the completed items and next step written in `work/log/state.json`, or the production side's comments on images and scripts. It has to see things for itself.
- The light track has no event table, scene list or shot list. Wherever the table below asks for them, or for `pace.csv`, use `work/adapt/beats.md` instead. For the blind viewing give what an audience would meet and no more: `plan.md` at the first point; at the second, the Narration column copied out as plain text, with the rest of the beat sheet as the comparison. Where the table asks for `core.md`, scene sheets, keys of `script.json` or `job`, answer from the beat sheet, or write that the item does not apply.

## What to look at, gate by gate

The order must not be reversed: view blind first, write down the three first-impression sentences, and only then open what is in the "Then compare with" column. Once you have read the explanations, you can no longer find the places that were not made clear.

| Audit point | Blind viewing first | Then compare with | Focus |
| --- | --- | --- | --- |
| Adaptation plan | `plan.md` | `source/`, `events.csv`, `core.md` | Take five events and check them in the source text; whether the main chain holds when read as "because … so …"; whether the "Road not taken" entries are invented; whether any core event was quietly cut |
| Voice script and rough board | `script.json`, read once only | `plan.md`, `core.md`, `scenes.csv`, `shots.csv`, scene sheets, `work/board/motion.md`, `source/` | After reading, first answer the five questions on the handoff note, and only then open the plan to compare; whether narrative layers and exclusions match; whether the free shots come from the source text; read only Framing, or the Camera column of a beat sheet: whether any scene is one size repeated, a pair from one camera aside, and whether the closest shot in the film is the action that decides the fate in the core card; read Motion: whether every shot says if the camera moves; go through the voice script line by line against the source text for what was left out and what changed meaning, not just a few samples; for every narration line, cover it and read the shot it sits on, and list each line the audience would not miss, each line whose `job` does not hold, and each `voice` line the core card does not name; for a film in episodes, whether someone who has not seen the previous episode can get in from the start of this one |
| Style | The single images of all options of the round, shuffled, with no labels, bets or marks; the folder of source images | The contact sheet with each option's bet and the ones the user kept marked; `look.md`, `refs.md`, the three things and the bet written for each version before drawing, the exclusions for this shot in `shots.csv`, the permissions on the handoff note | Whether the versions can be told apart at postage-stamp size with labels removed; whether each kept version's bet was delivered, the dropped ones being there only to be told apart from; blind matching, done before `refs.md`, the bets or any side-by-side sheet is opened: from the folder of source images alone, say which pieces each version learned from, then open the table and report how many you matched, a version passing with two; whether a version resembles only one of the artists; with faces and hands cut out and put side by side, whether the versions draw people differently; how many of the base styles sit in a medium an earlier film of this user used, going by the file names under `cases/`, more than one being a finding; whether a style dictionary was gone through before the search and the strands considered are listed; whether every platform the shared settings record as permitted has a line in `refs.md` with search terms and counts, one without them being a finding unless the line quotes the user's word to leave it out or names the login page or warning that stopped the search; whether the search says where it came back with nothing new; whether what each version took is on the list of what makes its source recognisable; whether the exclusions were kept; the number reported in the reference table against the actual number of items; whether the permitted channels were used; whether there is a machine look |
| Voice audition | Listen to the reference takes, if you can listen | `jobs.json`, the take records, the matching lines in `script.json`; `picks.json` if it exists, though its absence at this stage is not a gap | Whether the same character sounds like one person; whether narration and dialogue can be told apart. If you cannot listen, check only the tables and state that you did not listen. For ten jobs, or all of them if there are fewer, leaving out any marked as the control of a direction trial, cover the text and read only `direction`: whether each names only what can be heard, is a phrase or two, and quotes no word of its line; a direction that describes the picture or the motive is a finding |
| Sample scene (before the full production go-ahead) | The sample scene | `people.csv`, `places.csv`, `props.csv`, `shots.csv`, `accept.csv` | Whether people match the design tables; whether the layer switch can be seen; whether the acceptance checklist has checks specific to this film; whether the fastest camera move in the whole film and the closing transition are in the sample scene; for each moving shot, whether you can say with the sound off what changed, and whether the means in the shot list is the one used; for each shot that moves inside the picture, what it is that moves: a thing that moves on its own passes; an action a body performs, a hand, an arm or a mouth, must be at a place the plan names and be handed to the user as a clip beside the same shot in stills, any other being a finding; whether the size and frame rate proposed for the finished film are stated with where each comes from, and not carried over from a fit test without saying so; whether the same thing in two neighbouring shots keeps the right count, seating and lamp positions; go through the cut strips of the sample one by one |
| Release | The contact sheet, looked through once with no sound; then the cut strips from start to end | The finished film, the cover, `script.json`, `accept.csv`, `pace.csv`, `work/timeline.json`, the verification report | Spot-check five items of the acceptance checklist by actually doing the check action once; compare ten lines of subtitles with the voice script; whether listening through the voice master, the cut strips, and the sample's motion and text were each done at their own step: look at the acceptance checklist and the records, and where the production side says it was done, pick three places and do the same; go through the finished film by the "Three checks on the finished film" section of [Timeline and delivery](finish.md); whether the count of the same thing is right across shots; whether every picture that stands past about four seconds has its reason in the pace table, and whether the acceptance checklist has the row of hold counts |

If something needed for comparison is missing or will not open, write "unverified" and the reason for that item. Unverified does not count as a pass, and does not count as a block: it does not mean a fault was found, it means there was no way to check. At handover, report the number of unverified items separately; the user decides whether to go on with them open.

In the shot list, an empty Narrative layer cell means that what the shot shows is actually happening in front of us in the scene. Happening now is not enough: the village as he imagines it at this very moment is taking place now, but it is not in front of us, so it must be marked. Record an entry only when the content shows that it is not in front of us and the cell is still empty.

## Check four things

Every finding must point to a file, a shot number, a line number or a position in the image. If it cannot, do not record it.

**Against a first-time viewer.** During the blind viewing write three sentences: who this is, what happened, what will happen next. After opening the comparison material, compare them with the production side's intent and the retelling questions. Where the two do not match is where it was not made clear.

**Against the source text.** Take several places and check them in the source text. Whether events, numbers of people, sums of money or order are wrong. Whether thoughts the source text does not state were invented for a character. Whether anything that was cut is needed later.

**Against its own stated commitments.** Whether the production side did what it wrote it would do. Whether something it wrote would not be drawn is in the image. Whether the reported numbers match the actual ones. Whether the channels the user permitted were used. Whether skipped steps were stated. This is where findings come most easily.

**Against the average.** Whether the versions can still be told apart when shrunk. Whether an image looks machine-made. Whether a sentence reads like one anyone would write. Whether there is filler that follows the rules but does no work. Anything that would hold just as well for a different book counts as having said nothing.

Check all four. If one was not checked, say why at the end of the record.

## How to write the audit record

```text
# Step 04  Style  Independent audit

What was audited: (project path, date and time the audit began, which files were looked at)

## First impression
(the three sentences written during the blind viewing, kept as they were, not changed afterwards)

## Findings
No | Which of the four | Target | What was seen | Why it is a problem | Severity
1 | Against its own stated commitments | singles/04.png | The text says the eyes are not drawn; the image has eyes | The bet was not delivered | block

## Not checked
(which of the four, or which files, were not checked, and why)

## Problems with the skill itself
(rules that are unclear, that contradict each other, or that cause errors when followed; these are not the production side's fault)
```

- Three levels of severity. **Block**: cannot go to the user until it is changed. **Fix**: should be changed; if there is no time it may be handed over as it is, but this must be stated. **Note**: kept on record only.
- A factual error, a broken exclusion, a false reported number, or a bet that was not delivered but handed over anyway is always a block.
- If no problems were found, write the record all the same and state what was looked at. Do not pad it with entries to seem thorough.

## How the production side responds

- Under each entry in the same record, answer in one sentence: changed (point to where), not changed (give the reason), or ask the user to decide.
- After the blocks are changed, send them back to be looked at again: to the original audit session if it still exists, otherwise to a new one that looks only at these entries. A block is cleared only when the auditor has looked and says so. The production side cannot clear it itself.
- While a block is not cleared, do not hand over.
- For entries that cannot be settled, set out both sides' words for the user as they are; do not choose on the user's behalf.
- Hand over the audit record with the work, and report the four counts: how many blocks, how many fixes, how many for the user to decide, how many unverified.

## What the audit does not judge

- **Whether it looks good.** That is for the user's eye. The audit may say "these four cannot be told apart"; it may not say "this one looks better".
- **Problems with the skill itself.** Record them in the section at the end; they are collected and fixed on the user's side.

## Its limits

- The auditor and the maker are mostly the same kind of model and share blind spots. An image that neither side finds machine-made may look so to the user at a glance.
- It has already read the famous works and cannot truly pass for someone meeting them for the first time.
- Most of what it looks at is still: tables, contact sheets, a few sampled frames and lines. It finds few of the faults that exist in time: films whose audit reported all zeros have been issued again afterwards (observed). So whatever it cannot do, such as listening through the voice master in order or watching the sample at normal speed, is written down plainly as unverified and does not count as a pass.
- What it reports is accurate; what it finds is little. Two delivered films were audited again as a test (observed). Every problem it reported beyond the known list proved real when looked at again, yet of the dozen or more places that had really been changed later, each audit found only one to three. It checks whether what the table says is in the picture. What the user changes later is mostly a matter of how it feels to watch: the picture getting ahead of the words, pauses, subtitles jumping position, an action left unexplained. Giving it the cut strips, or telling it that more than ten places were changed later, did not make it find noticeably more.
- So passing the audit only means that checking against the list found nothing. It does not mean the film has no problems, or that the user will approve it. The matters that are for the user to decide are still decided by the user.
