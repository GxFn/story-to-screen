# Re-listening without burning context

- **Facts it rests on**: context is limited and sessions break off (Fact 10), so take only the stretch you need, log it as soon as you have heard it, and keep the progress in the project. The maker cannot see what they left out (Fact 9), and measured is not the same as heard. Every piece of sound is generated independently (Fact 5), so first string together the opening, middle and end of the same character and check whether the voice has changed.
- **What it makes**: one state per line (to listen, passed, to fix, on hold, changed, re-listen) and one cursor for continuous listening. Each is recorded on its own.
- **What counts as done**: do only the kind the user wants this time. Checking the voice: the back-to-back listen is done and problems are registered. Line-by-line re-listening: "to listen" and "changed, re-listen" are empty, and "to fix" and "on hold" have been checked separately. Full listen-through: the cursor has reached the last sample of the master that is accepted, unless that listen is carried over as the hard constraints below allow. Clearing the whole script means the last two are both done; the picture is locked only after that.
- **Hard constraints** (Fact 9): only what was actually heard is registered; the whole of the voice master that is accepted is covered, a listen carried over from the version before only as "Lock picture to the voice master" in [Scene design and storyboard](storyboard.md) allows; every join between two pieces is heard again, and so is every changed line; progress is logged as it happened.

Read the progress first, then decide whether to listen at all. Line-by-line opinions record only the target line; the continuous-listening cursor records only how far you have listened from the start without skipping. The two are independent. Report machine checks, spot listening, full listen-throughs and review of the finished film separately.

## Shortest path

If an index exists, start with one command, which gives what is left to hear, to fix and to hear again, the cursor and the next step.

```sh
python3 -B "$S/scripts/project.py" -p "$P" resume
R="$S/scripts/review.py"
```

Build an index only for a new recording or a new version. Pass in the voice master and the cue sheet of the same version. `-p` names the project that holds the re-listening record; the original material can be elsewhere. Use one review folder per independent voice track.

```sh
M="$P/work/voice/mix/v01"    # assembly folder of the current version
python3 -B "$R" -p "$P" index --wav "$M/master.wav" --cues "$M/cues.json"
python3 -B "$R" -p "$P" next --who "Lin An" --limit 3
```

These commands read the voice master assembled in [Recording and assembling the voice master](voice.md), where `Lin An` speaks lines 1, 2 and 3. Give a name as it is written in the cue sheet; English capitals and spaces at the ends make no difference. `narrator`, `Narrator`, `旁白` and `叙述者` find each other, and no other names are merged. That holds only for looking someone up. The automatic hints and `--ab` compare lines under the exact spelling, so a narrator written two ways is measured as two people.

The sound is a PCM16 mono or two-channel WAV, at least 12 kHz. The cue sheet is one of two things:

- **JSON**, an array or an object containing `rows`. Each entry has `i, ch, who, role, a, b, line`; the take number `code` is optional. `i` is a number, not text; `ch` is a whole number or text. This is what `mix.py` writes.
- **CSV**, with the header below. The Take column can be left out altogether. English and Chinese names can be mixed, capitals do not matter, and spaces around a name are ignored.

```text
Line,Part and chapter,Speaker,Type,Take,Start,End,Text
```

```text
条号,部与章,人物,类型,选条,开口,收声,稿件
```

Start and end are seconds counted from the voice master's zero point. Frame numbers in the timeline include the opening sequence and cannot be used here.

What the script checks, stopping with an error: a missing or duplicated column; a line number that is not a positive integer or is repeated; an empty speaker, type, text or chapter; a type other than `narration` or `dialogue` (`自述` or `对白`); an end that does not come after its start; a line that overlaps the one before or runs past the end of the voice master. It takes narration or dialogue from the type alone and never guesses it from the speaker's name. Whether the text matches what is heard, only listening can tell.

## Pick one way of listening first

The example above has only three lines. Line numbers such as 12, 71, 124 and 169 below stand for a whole film; use numbers that are in your own cue sheet.

| Intent | Append to `python3 -B "$R" -p "$P"` | What it takes, and only that |
| --- | --- | --- |
| Does the character sound like one person from start to end? | `compare --who "Lin An" --role narration` | Automatically strings together three lines of the same character, from the opening, middle and end, at their original level. |
| Does the voice change when the emotion shifts? | `compare --who "Lin An" --ids 12 71 124 169` | 2–4 original recordings of the same person, with short edges and separators. Over the limit below the script refuses; split it into groups or raise the limit. |
| Check transitions and reading | `listen 124` | The target line and as much neighbouring context as fits, 16 seconds by default. You can set `--seconds 20`, or `--offset 12` to start from second 12 inside the line. |
| Which line was fixed, and which version to hear | `next --state again`, then `listen 124 --ab` | The previous version A and this version B, each taking its own timecodes for the same line number. Check the character and the text; the old material must still be there. |
| Full review | `listen --walk --seconds 18` | Takes the next stretch from the confirmed cursor, including the opening, the pauses between lines and the silence at the end. |

**How long a piece may be.** The lengths here are defaults (convention), set by what the model and the audio interface at hand take in at once (Fact 11): one film hit a capacity limit with long audio, a later one was heard in 28-second pieces (observed). The number for this machine is in `tools.md`. When the tool takes more, a whole scene or one character's continuous performance may be heard in longer pieces: `--max-seconds` raises the limit of 20 for `compare` and `listen`, and `--max-items` the limit of 4 takes for `compare`, as in `listen --walk --seconds 28 --max-seconds 28`. When a piece ends inside a line, hear that line again whole.

The script produces only local WAV files and short summaries. Pass the model only the WAV you need to hear now, through a channel that can actually be heard as audio. If you need to transcode for listening, keep the original file, convert only this clip and hand over the bytes directly; do not print encoded text into the chat. Keep the original quality when judging stereo, hiss and joins. When there is no usable listening channel, deliver the clips and record that they were not heard. The joins made by `compare` change the gaps between lines, so it cannot be used to judge the full rhythm.

## Log as you listen, resume next time

The last line of `listen` output carries the `--ticket` value for this clip. After listening again, take the new ticket. `fix` and `hold` are refused without a reason in `--note`.

```sh
python3 -B "$R" -p "$P" mark 124 ok --ticket "$TOKEN" --note "Short reply on the spot, follows on from the previous line"
python3 -B "$R" -p "$P" mark 124 fix --ticket "$TOKEN" --note "Ending suddenly rises. Re-record together with the previous line, keep the pause between question and answer"
python3 -B "$R" -p "$P" mark 124 hold --ticket "$TOKEN" --note "Emotional difference between A and B needs confirming"
python3 -B "$R" -p "$P" heard --ticket "$WALK_TOKEN"
```

- For a continuous listen of the whole film, repeat `listen --walk` → listen → `heard` until it reports that the last sample has been reached. When you meet a problem, fetch `listen <line number>` separately and register it. The cursor does not tick off each line. When a single clip does not cover the whole of an overlong line, cover it by continuous listening before marking it as passed.
- `next` by default lists only 3 items that changed or have not been heard, with a maximum of 5. You can use `--chapter 1`, `--who "Lin An"` and `--role dialogue`. For items to fix use `--state fix`, for items in doubt use `--state hold`. After the to-hear queue is empty, go back over "to fix" and "on hold".
- The automatic hints are reasons to listen, not verdicts: clipping, very weak sound, long pauses, level deviating from similar lines by the same person, a level jump between neighbouring lines, frequency-band differences, replies that come in too tightly, and switches between narration and dialogue. The RMS of the active part is not LUFS, and the high-to-low frequency ratio is affected by the speech sounds. Trust the ear: listen for a sense that the actor has changed, missing words at the start, dragged endings, sibilance, noise, sudden changes of room, and an obvious mechanical beat.
- When the index is rebuilt, earlier judgments are checked against the original line, its two neighbours, the recording in the gaps and the speaker information. An index made by an earlier version keeps its opinions, notes and cursor when it is rebuilt; if an old entry has a type other than the two allowed, rebuilding stops and names the line to correct. When only one place changes, lines that were reviewed and are affected return to `again`. When a whole segment shifts by an equal amount and its content and neighbouring recordings are the same, the line-by-line opinions can be kept. Readjusting the gain of the whole track, re-encoding or changing line numbers may mean many lines have to be heard again. The continuous-listening cursor of a new version is counted separately, and returning to the original version restores the original cursor.
- `work/log/review/` holds `marks.json` (the judgments and the cursor), `todo.csv`, `marks-history.jsonl`, `current.json`, `previous.json` and `clips/`. Look up one item by its line number rather than opening the whole table. After each batch write back with `project.py save`, keeping only the next file to handle, the line number and the reason. After a context compaction, restore first.
