# Recording and assembling the voice master

- **Facts it rests on**: every piece of sound is generated independently, and without constraints it sounds like a different person (Fact 5), so each person has one card, and later recordings are compared against a stable reference take. Without a concrete anchor the voice reads flat (Fact 6), so for every segment write where it happens, who is being addressed and what the speaker wants them to do. The length of the picture is set by the sound (Fact 7), so once the whole script is recorded it is assembled into one voice master, and the cue sheet is the clock for every step after it. The later a change, the more it costs (Fact 8), so whatever is wrong in the sound is found here and not in the finished film.
- **What it makes**: the locked voice script, voice cards, takes, the picks file `picks.json`, the voice master and the cue sheet.
- **What counts as done**: the voice audition has been audited, the user has approved it, and the script is locked; after the whole script is assembled, every item is cleared as described in [Re-listening without burning context](review.md), and the voice master has been listened to once from start to end in playback order. Do not lock the picture before that.
- **Hard constraints**: one person keeps one voice to the end (Fact 5); the whole script is recorded only from a locked script; the voice master is listened to once from start to end, and what was not heard is never reported as heard (Fact 9); changing a character's voice is the user's decision (the Premise); paying, sending the manuscript, images or audio to an outside service, and creating a persistent voice are each asked about in person, every time.

Engine paths and preset names are in the file for the engine you use.

The order of work in this step:

1. One sentence on each main character, read by the user unless they gave it; then a card for each person. "First decide which voice can carry the whole piece".
2. The audition, on a revised script. For a new engine it includes the comparison in "What the engine is told". It is audited, and the user approves it.
3. Lock the script and cut the recording jobs: "Script lock" in [Voice script](script.md).
4. Record the whole script, listen to every take, and record a reason for each one dropped. "Recording".
5. Pick the takes, assemble the voice master and index it. "Assemble a voice master you can re-listen to".
6. Clear the re-listening items, then listen to the voice master once from start to end. Only then is the picture locked.

## First decide which voice can carry the whole piece

The audition needs only a **revised** script, one that has been through its four passes; see "Script lock" in [Voice script](script.md). Before it, write one sentence for each main character on what kind of person they are, and have the user read it before you record (the Premise). Only the user can decide what kind of person this is, and a wrong direction wastes a whole audition round (observed: an old fisherman was first recorded with a frail, aged voice, and the user said he is a brave man).

Whatever the user has already supplied is recorded in their words and used, not asked again: sentences on the characters (those in `work/design/look.md` count), a description of a voice, or a voice itself. With a supplied voice the search for candidates is skipped, but the audition still shows whether it carries the relationships below, and making a persistent voice from it is still asked. Under "go straight to the finished film" the maker chooses the audition on the user's behalf and records it so, with `--decision`.

Write a short card for each person. Record the character, the sense of age, the distance from the listener, speaking rate, pauses and links, the most common sentence ending, the manner to avoid, the actor preset, a stable audition take and an audition take at an emotional extreme. Force 1–5 is compared only within the scene; do not convert it mechanically into volume.

By default try three relationships (convention), the ones most likely to break this voice, and record the lines of the sample scene with them, since its sound is made from audition takes. A private question and answer, to hear the subtext. Narration running into a public reply, to hear the voice itself. A conflict dying down, to hear whether the actor can return to the original way of speaking. Use the same lines and the same picture, and listen to the candidates blind with perceived loudness close to equal. For a first-person film, the protagonist's narration and dialogue share one character name, one preset and one reference take, because they are one person. By default a third-person narrator gets a separate voice, shared with no character, so that the audience can tell who speaks; a film in which one voice tells the whole story is a reason to do otherwise. Lines spoken on the spot change the person addressed, the breath and the force. Design each supporting role separately.

Choose voices afresh for each book, according to its people. For an existing film, its special mixing, directing instructions and chosen takes follow the original project.

## What the engine is told

**A voice engine hears a description as a list of things to sound like. Whatever in it cannot be heard gives the engine nothing to do, and it falls back on the most common reading (Fact 6) or speaks some of the description aloud.** So a segment has two sets of notes, written for two readers:

| | Written for | What it holds | Where it lives |
| --- | --- | --- | --- |
| The maker's notes | Whoever writes the direction and judges the take | Where it happens, who is addressed, what the speaker wants, which word carries the line | `to`, `intent` and `level` in the voice script; the person's card |
| The performance direction | The engine | How this segment should sound | The job sent to the engine |

The maker's notes are the anchor: without them the direction is a guess, and nobody can say whether a take is right. By default they are not sent. On one film the two were sent as one, seventy to eighty characters a segment, of which half described the picture and the motive, such as a bottle put back and a hand at the nose; on the films before it, wrong tone was the commonest recorded reason for dropping a take (observed). The engine's own documentation gives directions of a few words.

By default write the performance direction as follows. This comes from the published guidance for several engines and from what makers report, not from listening tests on this skill's films (convention), and it fits the engine now in use; another may do better with more (Fact 11), which the comparison below finds out:

- **Only what can be heard.** Emotion, force, pace, breath, distance from the listener, how the sentence ends. Not what is in the picture, and not what the speaker wants: turn "is waiting for him to explain" into "low, puzzled, a little put out".
- **Short.** A phrase or two for a segment, plus any fixed phrase this film's language file asks for, such as naming the variety of the language. Several adjectives that mean the same, or two that pull apart, blur the reading.
- **The person's voice is not described here.** Age, register and texture belong to the voice that was chosen; with a preset or a cloned voice, describing them changes nothing or pulls against it. With an engine that designs a voice from a description, or generates speakers from one, write those traits once, per person, and keep them out of the segment's direction.
- **Timing goes into the text.** A pause, a word drawn out, a line broken off are written with a comma, a dash or an ellipsis in the text that is sent, which may differ from the subtitle; the subtitle keeps the script's wording.
- **The line is not quoted inside the direction.** A quoted word may be spoken twice or taken as text. For the word that carries the line, try punctuation or different wording first; on one trial, naming the stressed word in the direction moved almost nothing.
- **Say what is wanted, not what is not.** "Clear and warm", not "no nasal tone"; naming a fault can call it up.
- **Marks inside the text are the engine's own.** Bracketed tags for laughter, sighs or whispers are sounds in some engines and are read out as words in others. Use them only if this engine's file or the tools page says they work.

When one engine generates several speakers in one pass, by default add three things (convention, from the same kind of source):

- Give each speaker's voice in three or four audible traits, once, before the lines, and make two speakers differ in more than one trait.
- Name the speaker on every line and write each line once. Where the engine also makes the picture, name the speaker by something that can be seen.
- Count the words against the time. An engine that generates to a fixed length hurries or drops what does not fit; the rate it can carry is a number for the tools page.

**Check**: cover the lines and read only the direction. Could a listener tell, by ear alone, whether a take followed it?

Because nothing here was settled by listening, a new engine starts with a comparison, and a new film may: at the audition, record the same lines with a short direction and with the maker's notes sent whole, and have the user listen blind. Mark the second set in its job numbers and keep it apart until the listening is over. Once it is revealed, choose each take on how it sounds and whether it can be reproduced, whichever kind of direction made it, and note on the tools page which kind won for this engine.

## Recording

First check the tool the user named and the existing environment. The skill comes with wiring for one engine only, see [Engine: Qwen3-TTS](engine-qwen-mlx.md). To use another engine, wire it yourself by the rules below, and put the recorded WAV files and the JSON files of the same name into `work/voice/takes/`; the assembly and re-listening scripts then work as usual. If no engine is available, you can still assemble and review existing WAV files.

Record the whole script only after the audition is approved and the script is locked.

- Record one person's continuous meaning segment by segment; a segment can contain several lines. The number carries the line numbers it covers and which attempt it is, such as `s001-002a`. Cut the segment where a question and its answer change speakers, where the listener changes, or at a large action. A question and answer spoken by one person stay together. How many lines fit in a segment, and the length at which the ending gets cut off, depend on the engine; the figures are on the tools page in personal settings. Make a trial recording first, then schedule batches by chapter.
- For every segment write the maker's notes, then the performance direction; only the lines are meant to be read aloud.
- Keep the files already chosen, and use a new number for re-recordings. When you change parameters or the seed, or take another candidate, keep the old one for comparison.
- After recording, listen to every take. Hold the same person's basic tone and volume distance steady. Listen first to the first line, the last line, easily misread names, numbers, and switches between characters. For a problem with pronunciation, stress, pauses or a changed voice, first adjust the spoken wording, the punctuation or the performance direction, then try it and re-record it together with the neighbouring lines of the same meaning. For misreadings peculiar to one language, see the file for this film's language.

## Assemble a voice master you can re-listen to

Confirm the onset, the tail and the internal pauses by actually listening to the source WAV; arrange the breathing first and adjust gain afterwards. Choose a take for each segment, and record its source, cut points, overall gain and the silence after it. Leave room for consonants and breaths at the cut points. A slight loudness difference across a whole segment can be fixed with `gain_db`; for serious drift, prefer re-recording. When several people talk over each other, use a separate multitrack project and build a re-listening index for each dry voice.

The example below picks up the two takes recorded in [Engine: Qwen3-TTS](engine-qwen-mlx.md): the same numbers, the same speaker, the same Chinese lines. In English, line 1 is "That day, the rain had just stopped.", line 2 "In the station, only the two of us were left.", line 3 "The last bus was still forty minutes away." The times and the sixteen characters at the end of each file name are illustrative; use your own.

```json
{
  "lead":0.35,"lufs":-19,"tp":-2,
  "takes":[
    {"file":"takes/s001-002a-4f1c9a2b7d3e8f60.wav","start":0.04,"end":4.86,"gain_db":-0.5,"gap":0.65,
     "cues":[
       {"i":1,"ch":1,"who":"Lin An","role":"narration","a":0.12,"b":1.85,"line":"那天，雨刚停。"},
       {"i":2,"ch":1,"who":"Lin An","role":"narration","a":2.14,"b":4.70,"line":"车站里，只剩下我们两个人。"}
     ]},
    {"file":"takes/s003a-90b7e25d1c64fa38.wav","start":0.05,"end":3.10,"gap":1.13,
     "cues":[
       {"i":3,"ch":1,"who":"Lin An","role":"narration","a":0.15,"b":2.75,"line":"末班车还要等四十分钟。"}
     ]}
  ]
}
```

What to write in `work/voice/picks.json`:

- File paths are relative to the picks file. `start/end` and each line's `a/b` are counted from second 0 of that take's source WAV. `end` can be omitted to use the file to its end.
- `gap` is added only after the whole segment. One take can list several lines and keeps the natural breaths between them. To leave a stretch of silence for the picture between two lines, split at the breath into two takes and give the first one a `gap`.
- `i` is the line number in the voice script, a positive integer written without quotes, used once. `ch`, `who` and `line` cannot be empty, and `role` is `narration` or `dialogue` (or `自述`, `对白`) and nothing else. The script stops at the first entry that breaks these rules. It cannot tell whether the times and the words are right; that takes listening.

```sh
python3 -B "$S/scripts/mix.py" -p "$P" --plan "$P/work/voice/picks.json" --name v01
M="$P/work/voice/mix/v01"
python3 -B "$S/scripts/review.py" -p "$P" index --wav "$M/master.wav" --cues "$M/cues.json"
```

With the example above, the voice master is 10 seconds long and its `cues.json` puts line 1 at 0.43–2.16 seconds, line 2 at 2.45–5.01 and line 3 at 5.92–8.52. These are the seconds used when locking the picture; the timeline made from them is in [Timeline and delivery](finish.md).

The output is 48 kHz two-channel centred PCM16, a cue sheet in voice master seconds, and `measure.json`. Each segment gets only a fade of about 3 ms at the cut points and the gain you specified; the whole track gets one overall gain, set by the loudness target and the true-peak ceiling. When loudness and peak conflict, protect the peak first. Balance between individual lines is decided by choosing takes and by listening. The voices across one whole film came to about −18.7 LUFS and −2.6 dBTP (observed), which can serve as a reference. Be cautious about adding sound; first make the voices alone, and silence that means something, hold up. Keep the dry voice master. If you add ambience or music, put it on its own track and check the final mix separately.

Clear the problems through the re-listening process before you lock the picture. Use a new folder for each version, and keep the previous version's WAV and cue sheet for A/B comparison.

## Record one reason for every take you drop

If a take is dropped with no reason recorded, next time nobody knows whether to change the direction, the phrasing or the voice (Fact 9). On films made so far, nearly half of the takes that were not used had no reason recorded; among those that had one, the most common was wrong tone (observed).

So by default, for every take dropped, write one line beside your picks or in the listening notes. Choose from these: clipped tail; misread; wrong tone; changed voice (does not sound like the same person as before); casting alternative; other (say what). Keep dropped takes out of `takes` in `picks.json`, because everything listed there is assembled. By default, when the same reason has come up three times for the same person (convention), change that person's direction or phrasing before re-recording rather than trying your luck take by take.

## Listen to the voice master once from start to end

Whether one person sounds like the same person throughout is settled the moment the voice master is assembled, and has nothing to do with the picture. The later a change, the more it costs (Fact 8), so check it here and do not wait for the finished film. Line-by-line re-listening plays one line and its neighbours at a time; it cannot let you hear distance and timbre drifting across dozens of lines (Fact 9). So before locking the picture, listen to the voice master once from start to end, in playback order.

- First fix one reference for each person who speaks: the stretch approved at the audition.
- Listen to one person's lines back to back in playback order, and compare every line with that reference for distance, timbre and loudness. Do not sample. For the ways of listening and how to record where you have got to, see "Pick one way of listening first" in [Re-listening without burning context](review.md).
- Register misread words, clipped tails and cut-off sentence endings in the same pass.
- Where there is a problem, re-record and reassemble through the re-listening process, and listen again to the lines affected. Lock the picture only when all are cleared.
- If the current session cannot hear audio, mark this `unchecked` in the acceptance checklist and say so when handing over to the user. Do not let loudness figures stand in for it.

A narrator's voice that drifts near and far has been found only after a film was handed over, and most of the lines then had to be changed (observed). The fault was already in the voice master.
