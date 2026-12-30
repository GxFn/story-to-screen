# Voice script: from scenes to recordable lines

- **Facts it rests on**: the audience goes through the film once, with picture, sound and subtitles competing (Fact 1); people remember a story by cause and effect (Fact 2); the screen holds only what can be seen and heard (Fact 3); without an anchor, work lands on the most common look (Fact 6); the maker cannot read out what they failed to make clear (Fact 9). The fields and the time estimate also use Facts 4, 7, 8 and 10.
- **What it makes**: the scene list and the line-by-line voice script.
- **What counts as done**: it has been through the four passes below, and someone who hears it once can answer the five retelling questions. The script is then **revised**, which is all that the rough board in step 3 and the voice audition in step 5 need. It becomes **locked** only in step 5, once the user has approved the audition, and the whole script is recorded only from a locked script.

Write only after the adaptation plan is approved. A short film of three minutes or less, with about ten beats or fewer and one person voicing it, needs only the beat sheet, see [Book or manuscript](source-book.md). Three sections below still apply to it: "What narration does and what dialogue does", "Write for the ear" and "Opening and ending".

## Lay out the scenes first

`work/adapt/scenes.csv` has one row per scene and a fixed header:

`Scene,Chapter,Name,Events,Location,Story day,Time,Key light,Weather,Value in,Value out,Intensity,Line budget,Key image`

Because people remember a story by cause and effect (Fact 2), every scene must change something and push the next scene into being:

- Each scene answers three questions: who wants what, what happens if they do not get it, and why now. If it cannot, merge it into a neighbouring scene or reduce it to one line of summary.
- **Value in** and **Value out** say what changed, such as "safe → being watched" or "loved → scrutinised". If both ends are the same, there is no drama.
- Leave one gap in each scene between what the audience expects and what happens. Connect scenes with "so" or "but".
- Enter late, leave early: start where the conflict is already present, and go as soon as the turn has landed.

Because the audience goes through the film once (Fact 1), they must be able to recognise things and have time to recover:

- However late you enter, establish where the person is and who is with them.
- After a heavy scene, leave room for the aftermath: how the person reacts and what they do next. What can be seen of it goes to shots and a pause; a narration line stays only for what a face cannot say (`thought`) or for time passing (`time`).
- **Intensity** is 1–5, and only one or two scenes in the whole film reach 5 (convention). **Line budget** adds up to the budget for the whole film. Concentrate dialogue in three or four scenes; do not spread it evenly.

Because a change early on means changing everything after it (Fact 8), fill these in accurately now:

- Story day, time, key light, weather: the light in every later image and every line that mentions time are checked against them.
- When a scene contains memory, imagination or dream, fill in location, time and light for where the character physically is. Leave the other layers to the narrative layer column of the shot list.
- For a short piece with no chapters, write 1 for every chapter, the same in the event table, the scene list and the voice script. When a scene covers several events, separate the event numbers with a semicolon, such as `2;3`.

## What narration does and what dialogue does

Narration handles "how I went through it". Dialogue handles "what others did to me".

Because the screen holds only what can be seen and heard (Fact 3), what is acted out is more believable than what is reported. So say the important things on the spot, and let narration keep to the narrator's blind spots:

- Words that change a relationship, such as a refusal, an accusation, a declaration of love or a verdict, must be spoken on the spot.
- Keep the narrator's blind spots. A cold person reports only facts; do not add "actually I was very sad".
- "I felt" and "it seemed" separate what happened from how the narrator felt about it. Do not cut them and turn the line into an assertion. The voice says them lightly but audibly, and the shot list records the exclusions.

Because the three channels compete (Fact 1) and each holds something different (Fact 3), every thing the audience needs has one carrier, and narration is the carrier only for what the other two cannot hold. In a book the narrator is the reader's eyes; on screen the picture is. A sentence the book could not do without, such as "there were gold letters on the glass door", becomes a repeat the moment the door is drawn. A third-person source is made mostly of such sentences, and carrying them over one by one gives a film that is told from start to end while the picture stands by.

| What the audience needs | Carrier |
| --- | --- |
| Something a still can show: a thing, a place, a face, a piece of writing, who stands where | The picture, in a shot close enough to read it |
| A change: something appears, is gone, will not open | The picture, as two stills from one camera position with only that thing changed. A still holds a state and not a process, so one image cannot do it |
| Something heard: a bark, wind, a lock. Silence too: the quietest place in the film has no narration | Sound, when this film has a way to make that sound; otherwise narration keeps it |
| Something neither seen nor heard | Narration |

So what narration is for is a short list. Every narration line names one of these in `job`, and does only that one:

| `job` | What the line does |
| --- | --- |
| `time` | Compresses or skips time, or says how long something took |
| `thought` | Says what someone thinks, wants or gets wrong, where a face could not say it exactly |
| `unseen` | Says what is not in front of us: someone absent, something earlier or elsewhere, a smell, a temperature, a price, and a sound this film has no way to make |
| `judgment` | Passes the narrator's judgment or irony on what we are looking at |
| `link` | Carries us from one scene to the next |
| `voice` | Is the teller's own voice, where the source has one: a direct address to the audience, a refrain. Only for lines the core card names under tone or motifs |

- A line that fits none of the six is pointing at the picture: "on the door there were gold letters", "they took off their guns". Give what it says to a shot and cut the line. `intent` does not catch these. "Draws attention to the door" is an intent, and the picture still makes the line unnecessary: on one film every narration line had an intent and half of them were of this kind (observed).
- The test: cover the line and picture the shot it sits on. If the audience would still know it, the line goes. Do it here while writing, and again at the rough board, where the shot exists.
- Moving a line to the picture is not free in a film of stills. Each thing moved needs a shot and each change needs a pair, so when narration comes down, shots and images go up. Give both numbers when you propose it.
- How much the narrator speaks is taste, so the user decides it (the Premise); the plan states the share. There is no right figure. A first-person film can be mostly narration and stand, because its narration is thought and judgment; one ran 70/30 (observed). A third-person film at the same share is usually describing its own pictures.

Because three channels compete and the audience goes through once (Fact 1), do not repeat, do not drift, and leave room to rest:

- Narration does not announce what is about to be played: dialogue, or writing that someone is about to read aloud. Dialogue does not restate narration that was just spoken.
- Fix the point in time of the telling, whether as it happens or many years later, and do not drift from it anywhere in the film.
- When one person has spoken about eight lines in a row (convention), give another person's voice or a pause of two seconds or more. Reading a letter and monologue count too. `check` counts consecutive lines by `who`, narration and dialogue together, and warns only above 8; the count restarts when the speaker changes or when the pause after a line reaches 2 seconds.

## Write for the ear

The audience goes through the film once, while also watching the picture and reading subtitles (Fact 1). How many words a line holds and what sounds like speech follow the film language; see the file for this film's language. For Chinese it is [Chinese](lang-zh.md).

Where the subtitles cannot be read in time, write shorter and split:

- One line, one meaning, one subtitle. For the usual length, and the length above which you split, see the file for this film's language.
- Break up long modifiers and clear out translationese. For how to do it, see the file for this film's language.

Where the ear cannot tell things apart, say it another way:

- The first time a person appears, say their role together with their name. If the core card gives only a role and no name, use the same role for them all the way through. When two people of the same sex share a scene, use names or roles, and use "he" and "she" sparingly.
- Replace words that are easily misheard. For which words those are, see the file for this film's language.

What is missed by ear cannot be recovered, so give it early and give little of it:

- Tell things in the order they happened, cause before effect. Put time and place at the start of the line.
- The first time a proper name appears, give the information needed to understand it. The first time an important person appears, let a newcomer know their relation to the protagonist and what they want whom to do.
- Round numbers, and use few of them.

Making it sound spoken does not mean making it glib. So that it does not land on the most common tone (Fact 6), the core card's rules on tone override the word choice and sentence patterns above: if the source text is cold, stay cold; if it is hard, stay hard; if it likes repetition, let it repeat. One line per subtitle and the length limit per line still hold. Split overlong lines by sense group and keep the tone.

## Opening and ending

Because the audience goes through once and follows by cause and effect (Facts 1 and 2), the opening raises a question and the ending shows a change:

- In the first 5 seconds, give an abnormal picture, sound or line. Within 30 seconds, put an unanswered question in the audience's mind. Within one minute, the conflict shows its face. These timings are starting points (convention).
- Do not talk about the author's life or the historical background. Place the title after the hook, or keep it as short as three seconds.
- Show the consequence first and then go back only when "how did it come to this" grips more than "what will happen".
- Use the same object, the same sound or the same line at the opening and the ending, with its meaning changed.
- End on an action, a picture or one concrete thing, and do not explain the theme (Fact 3). Leave a few seconds without any voice after the last line.

## Fields per line

`work/adapt/script.json` is an array in playback order. Each line records:

`i / ch / who / role / line / scene / to / intent / level / pause / source`, optional `tag`, and `job` on narration lines (seven of the keys may also be written in Chinese, see [Chinese names for tables, keys and values](names-zh.md)).

Because sessions break off (Fact 10), numbers are how you find your way back:

- `i` is a positive integer, unique across the film. Revisions keep the original number and inserted lines get a new one, so playback order can be 12, 37, 13. Line numbers and shot numbers are independent of each other.
- `ch` is the chapter number, a positive integer, separate from the scene, and filled in on every line. Assembly and re-listening divide chapters by it.

Because the audience hears it only once (Fact 1), who is speaking and to whom must be clear:

- In first person, `who` is the character's own name and `role` is `narration` or `dialogue`; both kinds of the protagonist's lines share one voice. For a third-person narrator, `who` is `narrator` and `role` is `narration`, with a separate voice chosen for it. Write any name one way through the whole film: the recording jobs, the cue sheet and the re-listening commands all look people up by it. `check` and `--who` take `narrator`, `Narrator`, `旁白` and `叙述者` for the same narrator, but comparing levels between lines, comparing two versions and anchoring a recording go by the exact spelling, so use only one of the four in a film. Names of characters are never merged. `role` takes only the two values above (or `自述` and `对白`), and the scripts read it from this field alone, never from the name. It depends on who is being addressed: words said to someone in the film are dialogue, and writing a letter or leaving a message counts too; words said to the audience are narration.
- Fill in `tag` only when the line is not spoken face to face: off-screen, phone, in the letter (a letter being written), letter received (a letter that has already arrived), silent thought. The subtitle credit carries it, such as `Vanka · in the letter`, so do not let it give away something that has not happened yet.

Because a line without an anchor is read flat (Fact 6), write the delivery into the script:

- Write `intent` as a verb, such as "wants to shut him up" or "is waiting for an answer".
- A narration line also carries `job`, one of the six in "What narration does and what dialogue does" above. `intent` says what the speaker wants with the line; `job` says why the line exists at all.
- `level` is 1–5. It is the force used in recording, and is compared only within the scene. `pause` is the number of seconds to leave after the line, giving time for action and reaction.

Because the source text is the only origin (Fact 4), `source` records the location in the original book and marks the line as paraphrase, own translation or original writing, for fact-checking and rights registration.

`check` reads these fields as follows:

- **Errors**: `i` that is not a positive integer (text such as `"3"` does not count) or is repeated; `who`, `role` or `line` that is empty, null, a number, an object or an array; a `role` other than the two values; a `scene` that is not a positive integer, does not exist or goes backwards; a `ch` that is not a positive integer; a `pause` that is not a number of seconds; an English key and its Chinese twin that are both filled in with different values.
- **Warnings**: `ch` or `source` left empty; dialogue with no `intent`; narration with no `job`, given as one warning that lists the line numbers; a `job` that is not one of the six; a `level` outside 1 to 5; a `who` that is neither in the people table nor the narrator, once that table exists.
- **Not reported**: an empty `pause`, which is estimated as 0, and an empty `level`. `to` and `tag` are never checked, and neither is whether an `intent` is any good or whether the `job` a line claims is true. A person has to look at those; for `job`, the cover test at the rough board and the independent audit do.

## Four revision passes, one layer per pass

Because you cannot read out for yourself what you failed to make clear (Fact 9), check layer by layer. Do not start a pass until the one before it has passed.

1. **Structure.** Three sentences can state what the protagonist wants, what blocks them, and who sees what clearly at the end. Every scene connects to the next with "so" or "but".
2. **Scenes.** The three questions, the value change and the gap are all there. Try cutting two lines from the start and two from the end of each scene; if it still holds without them, cut them for real.
3. **Lines.** No line directly announces emotion, motive or theme: do not label a character's emotion for them, do not assert a motive they have not spoken, do not state the point of the whole book. Feelings that the source text supports and that the narrator could have known at the time, and judgments carrying "I felt", are exempt. Try cutting line by line, starting with the ones you are proudest of. Do the cover test on every narration line, and read the `voice` lines against the core card. Cover the speaker names: the wording alone should identify most of the speakers.
4. **Sound.** Read the whole script aloud and record it; a rough read by the local engine or by yourself will do. Change every line that trips the tongue, needs two breaths or is not understood in one hearing. Then listen once with your eyes closed and ask yourself the five retelling questions from the adaptation plan. If someone is available, have a person who has not read the source text listen without looking, then tell the story back. Where they tell it wrong, there is a hole; where they say only "then" and never "because", the cause and effect is not connected.

```sh
python3 -B "$S/scripts/prep.py" -p "$P" check --target-minutes 9
```

Across the whole script, `check` warns about overlong lines, one person speaking too long in a row, a scene whose number of lines is more than 30% away from its line budget (scenes with no budget, or a budget of 0, are skipped), and, when `--target-minutes` is given, an estimated duration more than 10% away from the target. Smaller differences are not listed as warnings, so add up the budget yourself if it matters. The summary gives the narrator's share of the script by length and the number of narration lines under each `job`; read them, and put the share in what you hand the user. Whether picture and words repeat each other is checked again at the rough board, in the "Picture vs words" column of the shot list and by the cover test there.

Estimated duration is the reading time multiplied by 1.2 (the breathing-room factor in the script, convention) plus the pauses you wrote down. For reading speed, see the file for this film's language. Before recording it can only be an estimate (Fact 7); the measured time of a test recording takes precedence.

## Script lock

Changes cost more the later they come (Fact 8), and once the whole script is recorded, a changed word means a re-recording. The audition is the last cheap place to find a line that cannot be spoken. So the script goes through two states:

- **Revised**: the four passes are done. Lay out the rough board and hold the audition from this. The audition uses the three hardest relationships in the script; see [Recording and assembling the voice master](voice.md).
- **Locked**: the user has approved the audition. Put in the wording the audition changed, lock, and only then record the whole script. If any words changed, go back to the shots that hold those lines and to the assets prepared for them, and check them again.

After locking:

- Cut the recording jobs from the voice script: put one person's continuous layer of meaning into one segment, and keep `to`, `intent` and `level` as that segment's notes, and write its performance direction from them, naming only what can be heard; see "What the engine is told" in [Recording and assembling the voice master](voice.md).
- The job number carries the line numbers it covers, such as `s019-020a`, so that lines and recordings can be looked up from each other.
- To change wording after script lock, first see which shot the line is in and which lines share its recording, then decide what to re-record, and note the shot numbers affected.
