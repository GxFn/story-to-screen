# Reading the book and writing the adaptation plan

This file covers source material that is a book or a finished manuscript. When the source is the user's own outline, still build the event table; "the source text" then means what the user wrote down. When the user brought the text, do not look for another: check that it is complete and note the edition.

- **Facts it rests on**: the source text is the only source of facts (Fact 4); events linked by cause and effect are remembered far more readily (Fact 2); the screen holds only what can be seen and heard (Fact 3); without an anchor, the result falls to the most common look (Fact 6); one viewing only (Fact 1); the later a change, the more it costs (Fact 8).
- **Hard constraints**: nothing is stated as fact, motive or cause that the source text does not give, and a gap it leaves is recorded, not filled (Fact 4); the original and the translation each pass the copyright check; what the user decided about the film stands (the Premise); a what-if version is never passed off as the original (Fact 4). The rest is default, every number included.
- **What it produces**: the event table, the core card and the adaptation plan, all in `work/adapt/`. Writing only: no drawing, no recording. Timing a read-through is not recording.
- **Done when**: the main chain holds when read aloud as "because … so …", the plan has been audited, and the user approves it.

## Read it twice: forwards filling the table, then backwards from the ending

**Because** the source text is the only source of facts (Fact 4). Summaries go wrong most easily on events and on the state people are in, and a wrong summary still reads smoothly.

**So**

- Confirm the edition, the volumes and chapters, the narrator, the tense, the target audience, and the scope of adaptation the user wants. Extract chapter by chapter; for scanned PDF pages, spot-check the recognition quality first. If page numbers are unreliable, locate by chapter title and plot. Save the original book, the excerpts and the rewritten text separately.
- Check the copyright of the original work and of the translation separately: an original out of copyright does not mean the translation may be used. Write the lines from the source text itself, paraphrasing or retranslating it yourself; do not take an existing Chinese translation and change words in it.
- The two readings are part of the breakdown, not a step before it. For a long work, fill in the event table event by event on the first reading. For a short one, read it straight through first, then write the tone and the motifs in the core card, and only then fill in the table (see the event table section below). On the second, check backwards from the ending: for every person, object and sentence the ending uses, find where it first appears, and add the setups you find to the table.
- Record three kinds of information separately: things the source text can be shown to say, what the narrator felt at the time, and choices made for the picture. The event table records only the first two. Picture choices go in the core card or the scene sheet, and in the design tables once those exist, never in the event table. Example: "the friends sat down opposite" is a fact, "I felt they had come to judge me" a feeling, two white lamps with a centred back view a picture choice.
- For courtrooms, quarrels and second-hand accounts, write down who makes each inference. Motives and causes must point to a place in the source text. List psychological analysis with no such basis separately, marked "to be checked".

**Check**

- Ask specific questions when checking: who first suggested opening the coffin, who felt he was on trial, how much money it was. A vague "is this accurate?" will not find local errors.
- The narrator never says something he could not have known at the time.

## Event table: find one main chain that holds

**Because** events linked by cause and effect are remembered far more readily than events in mere order (Fact 2); and because the audience goes through it only once (Fact 1), so running time goes to what matters.

**So** for a long work, build the event table first, then decide which single main chain to tell. A short work loses its tone most easily, so do the tone and motifs in the core card first. `events.csv` has one event per row, with a fixed header:

`No,Chapter,Source location,Event,Category,Choice,Road not taken,Cause,Effect,Main chain,Handling,Loss if cut,Narrator's judgment,Notes`
(Chinese headers are accepted too)

- **Main chain** is `yes` or `no`. Ask only: if you take it out, does what follows collapse?
- **Cause** and **Effect** hold the numbers of other events, filled in at both ends: if the effect of 7 lists 9, the cause of 9 must list 7. Being next to each other in time is not a cause. For events told later in flashback, look for the cause by when they happened, not by where you read them. Where two events can only be joined by "and then", supply the cause or cut. What you supply is "how one thing leads to the next", and it must have a basis in the source text. Where the original deliberately gives no reason, do not supply one: write `not given` (`原作未交代`) in the Cause cell. An empty cell means you have not filled it in yet; `not given` means you looked and the source has none, and the check stops reminding you. List each such gap in the core card, so that nobody fills it later.
- **Category** is `core` or `filler`. Ask only: does the character face two or more roads here?
- For a core event, write what the character chose and which road was given up. When the source text does not say the character thought of another road, **Road not taken** states only what was objectively still possible, such as the letter still being in hand, and Notes says that this was not the character's own thought. Do not invent hesitation for a character.
- **Handling** is `keep`, `merge`, `summarize` or `cut`. Give running time to choices and their cost; cover process in one summarizing sentence. Play a repeated event only once.
- Whether something can be cut depends on the main chain and **Loss if cut**, not on the category. Nothing on the main chain may be marked `cut`, filler included, such as a dream at the end that the character does not choose. Write the loss for every event you cut: cutting filler does not hurt the logic, but it makes the work thinner. Keep the small pauses that change how the audience sees the person.
- To cut a core event, first change its Main chain to `no`, then list it separately in the adaptation plan, together with any core events added or reordered, for the user to decide.

**Check**

- Reading only the main chain, you can go from start to end using "because … so …" and "but …".
- At every key choice, the audience can see the other road.

## Core card: what makes this book stand

**Because** without a concrete anchor the result falls to the most common look (Fact 6): follow only the plot, and a classic shrinks to a news item. The screen also holds only what can be seen and heard (Fact 3), so the assertions in the source text cannot be carried over as they are.

**So** `core.md` is one page in three groups, and every later step is checked against it.

**What this book is**

- **The story in one sentence.** Who the narrator is, at what point in time they tell it, and how much they knew then.
- **The action that decides the fate.** Mark the one action in the whole book that can be seen and cannot be undone. The later scenes, lists of options and fit tests are all built around it first. Example: in The Necklace, she writes to say the clasp is broken; she does not say the necklace is lost.
- **Controlling idea.** One cause-and-effect judgment: what the character did, and what was gained or lost as a result. For internal checking only; it goes into no line.
- **The question the original does not answer.** This blank must stay in the film. Do not explain it on the author's behalf.

**How it could be told badly**

- **What it easily turns into.** A moral lesson, a joke, a case report, an inspirational story. Write how this film avoids it.
- **People without a voice.** Where the victims, servants and colonised people stand in the events. Do not let harsh light, fate or one line from the narrator carry all of the cause and effect on the characters' behalf.
- **Picture constraints.** What must not be drawn anywhere in the film, item by item: give nothing away before the reversal, do not invent details the source text does not state, do not draw the other people as villains. These go into the exclusions in the shot list and into the acceptance checklist.

**What carries it across**

- **Tone rules.** Turn the voice of the source text into rules that can be followed: how long the sentences are, whether connectives and emotion words are used, where it pauses. Then list the ways of writing that are forbidden.
- **Equivalents.** List, item by item, what the source text achieves by assertion, such as adjectives, inner monologue and narrator's comments, and find a substitute for each: evidence in the picture, a prop, another person's reaction, a pause, a line of narration. Mood and atmosphere cannot be moved across; something else has to be found for them.
- **Motifs.** By default one or two visible objects or states. Each appears, changes and returns with its meaning changed: plant, change, payoff. No count is fixed; the viewer should recognise it when it returns. Decide the payoff first, then plant backwards from it. Cut any conspicuous prop that has no payoff.
- **Sentences that must be kept**, with their locations, in your own translation.
- **Which characters stay.** By default keep those who change the main character's situation (Fact 1). Merge the rest, or give them a role but no name.

Example: film only the outside of The Stranger and Meursault looks like a medical case; let a narrator explain his motives and it becomes a defence. So keep the first person, but have him report only what he sees, does and feels, without explaining. The audience must see that he loved his mother, and that he did not mourn as others expected. The cup at the wake is at first a small action; in court it returns as a layer of memory, and the audience must not think the prosecution produced it as an exhibit. In The Necklace, what is most easily lost is the weight of the ten years of labour, and her pride when she speaks of them. Other books have their own.

**Check**

- No line states the controlling idea or a moral, and none answers for the original a question it deliberately leaves unanswered (Fact 6).
- With the inner life removed, the ending is still believable. The cost is acted out, not announced (Fact 3).
- Every motif is planted, changes and pays off. In a work with a reversal, the setups are fair and nothing is given away early (Fact 1).

## Three minutes or less: one beat sheet only

**Because** the separate tables trace how words, shots and assets affect one another (Fact 8), and for a short film one table shows it all.

**So** for a fairy tale, one chapter or one scene, three minutes or less, about ten beats or fewer, with one person voicing it (convention), do not build an event table, a scene list or a shot list. If it goes over any one of these limits, by default return to the full set of tables. `work/adapt/beats.md` contains, in order:

1. One sentence giving the running time, the number of beats, and what makes this version stand.
2. The core card reduced to a few lines. The action that decides the fate, the tone rules and where the ending stops cannot be left out. The position the ending takes is still decided by the user first: on the light track, also write a one-page `plan.md`, containing only the items the user must decide from "Adaptation plan" below and the five retelling questions.
3. One table, one beat per row: `Beat｜Time in film｜Source location｜Narration｜Picture｜Camera｜Layer that changes`
   - **Time in film** gives start, end and number of seconds, such as `00:17–00:27　10 s`.
   - **Narration** is what is spoken in this beat, and may be several sentences. Number the sentences in order through the whole film; by default one sentence is one subtitle. Write them as described in the "Write for the ear" section of [Voice script](script.md).
   - **Camera** gives the shot size, the angle and whether the camera moves, with the reason for the size: `Full shot, her eye height, fixed: the girl, the wall and her feet`. A camera that holds is written `fixed`. Choose them as the "Shot design" section of [Scene design and storyboard](storyboard.md) says: the size follows the one thing the beat must show, the heaviest moment can be told from the rest, by default as the closest beat, and neighbouring beats differ. Where one figure among several the same size must be picked out, say which is sharp. A beat left without this tends to come out full figure, level and still (Fact 6).
   - Fill in the last column only when something appears or disappears on the same base image, such as what shows up in the firelight and what is left after it goes out. It is drawn as a second still from the same camera position and cut to; see [Motion](picture-motion.md).
4. The people, places and objects to prepare, listed by beat, with the beat where each first appears.
5. Three paragraphs: the source text you checked against (which edition, which places follow the source text, which are picture choices); the rules for picture and subtitles; the exclusions for the whole film.

Example: a fairy tale told in eight beats and under a minute and a half. One row of it:

```text
03 First match · the stove｜00:17–00:27　10 s｜Page 1, second half of paragraph 4｜She struck a match, and a big iron stove appeared before her. She had just stretched out her feet when the flame went out.｜She faces the wall, fingers cupped around a match. After the light is gone, her feet are still stretched out there.｜Full shot from her side, her eye height, fixed: the girl, the wall and her stretched feet in one frame｜The coals inside the stove door glow red; she smiles and stretches out her feet.
```

The seven steps, the gates and the audit points stay as they are; only the tables are fewer. Wherever a later reference or the independent audit calls for the event table, the scene list, the shot list or the asset list, use the beat sheet and the preparation list below it, keeping the beat numbers and line numbers.

| Step | On the light track |
| --- | --- |
| 1 | `beats.md` and the one-page `plan.md`. The questions asked before writing, the audit and the user's approval are as on the full track |
| 2 | The Narration column is the voice script. From [Voice script](script.md), three sections apply to it: "What narration does and what dialogue does" (one carrier for each thing, and the cover test against the Picture column; there is no `job` key to fill), "Write for the ear", and "Opening and ending" |
| 3 | The page of direction is a few lines in `beats.md`, above the table. The Picture and Camera columns are the board. From [Scene design and storyboard](storyboard.md), do "Shot design" and "The hardest shot: list the options before drawing". The preparation list is the asset list |
| 4 | As on the full track, with one design image for each person and place: [Still illustration](picture-stills.md) |
| 5 | One voice. Audition, lock, record, assemble and listen through as in [Recording and assembling the voice master](voice.md) |
| 6 | In the timeline every still is a shot of its own, numbered in order: a beat with a second still gives two shots, and the cut to the second falls on the sentence its change belongs to. A silent version with subtitles, timed from the estimates, may be made first to look at the order of the pictures; it is a preview and passes no check that needs sound. Lock when the voice master exists. `sheet.py board` reads a shot list and does not run here; `sheet.py cuts` reads the timeline and does |
| 7 | As on the full track: [Timeline and delivery](finish.md) |
| Audit | The same six points. What the blind reader is given at each is in "What the production side hands over" in [Independent audit](audit.md) |

This track is for a film of stills with a voice, where the voice sets how long each beat lasts (Fact 7). A film made of generated clips, where the tool sets it, is not covered; what is known and not known about that is listed at the end of [Basis for the method](basis.md).

**Check**: `prep.py` does not read the beat sheet. Without the other tables `check` has nothing to look at, so its zero errors mean nothing, and `need` stops because there is no shot list. Check consistency yourself, beat by beat, and read the Camera column from the top as the first check under "Shot design" in [Scene design and storyboard](storyboard.md) says, and do its two picture checks on the base images as they are made.

## Adaptation plan: the one page the user decides

**Because** the later a change, the more it costs (Fact 8), and taste and direction are the user's (the Premise).

**Before writing, ask the user once for ideas of their own, unless they have already given a way of telling it.** Ideas about the story are the user's alone (the Premise), and one that comes up after the plan is approved means rewriting the voice script and the storyboard (Fact 8). When they have given one, the question is not asked: record their words with `--decision`, write the plan to them, and say in it where the source pulls against them. Otherwise ask after the two readings and the core card and before writing `plan.md`, everything together, without pressing. While waiting, record the state as `ask`, not `owner`: this is not the approval of the plan, which comes later:

- What do you most want people to remember from this story?
- Is there anything you want to change: the ending, who tells it, a scene added, a line of the story taken out?
- Is there a sentence or a scene that must stay?

If the user says there is nothing, or says to follow your recommendation, go on from the core card and record that with `--decision`. If they do have ideas, write them down in their own words and do not enlarge on them; which scene each one lands in goes into item 7 below. If an idea changes a core event, handle it as described in "Treat a what-if adaptation as a different film" at the end of this file.

**So** `plan.md` contains the following, staying at the level of goals and not going into detail:

1. Running time and budget. `python3 -B "$S/scripts/prep.py" -p "$P" budget --minutes 9` gives a starting point for the number of lines, shots and scenes. Its lines and shots per minute come from one film of 9 min 20 s (observed). A shot there is a row of the shot list; the stills to draw are more, up to twice as many on the one film that was paced as "Pace" in [Scene design and storyboard](storyboard.md) describes, and the command prints that figure too. It does not split narration from dialogue unless you give `--narration-share`: the only measured split, 70/30, comes from one first-person film in Chinese (observed). For a story with much talk, letters, diaries or a third-person narrator, measure. Mark in the source which words would be narration, which dialogue and which writing read aloud, and have any local speech program read a passage of each kind while you keep only the seconds. No audio is kept, no voice is judged and the film's voice engine is not used. Put the passages, the seconds and the command in `work/log/plan-timing.json`, link it from the plan, and say in the plan that the real rate comes from the audition (Fact 7).
2. The conflict that runs through the whole film, in one sentence. Who is telling it, at what point in time, and how much: the narrator's share of the words (by length, as `check` reports it; `budget --narration-share` takes a share of lines, which is a different number), and what the picture and the sound carry instead; see "What narration does and what dialogue does" in [Voice script](script.md). Say here whether the film makes sounds of its own, and where they come from. This skill has no worked method for sound effects yet, so each one has to be found or made, and until the user agrees to that, a sound the story needs is told by the narrator.
3. How many scenes, with one sentence each. Where the major scenes are, and where the quietest place is. How much the film moves: how much the framing moves, how much moves on its own inside the picture (wind, water, light, an animal, eyes), and whether any action a body performs, a hand, an arm, a mouth, is animated. By default none is (setting: Action animation); if the user wants to try, name the places, by default at most three, with the extra images each costs. See "What may move inside the picture" and "Choose by the size of the film" in [Motion](picture-motion.md).
4. What the first 30 seconds give the audience. Which picture the ending stops on. What makes the opening and the ending echo each other.
5. The objects that run through the whole film, and where each is planted, changes and pays off.
6. The position the ending takes: follow the original, or rewrite it. Decide it here, not after images are made.
7. Changes from the original, listing only those that touch core events or meaning. The ideas the user gave before writing go here in their own words, each with the scene it lands in; for any that was not used, write why.
8. Five retelling questions (convention): what the audience should be able to answer after watching, from words and picture together. Step 3 and the test screening use these five.
9. Release scope: private (self and friends) or public. It sets how strictly copyright must be checked, and how far the work of living artists may be used; see [Still illustration](picture-stills.md). If the shared settings hold a default, list it as already decided and do not ask the user to choose again. Ask only when there is none; if the user has not decided, work as for public release.

By default, for each item the user must choose (running time, how much the narrator speaks, how much the film moves, position of the ending, changes from the original, release scope), write three things (setting: Decision format): your recommendation, what has to be done once it is decided, and what it costs to change later. List the retelling questions and anything already decided directly, without the three things. Record what the user approves with `--decision`, and what the user has not answered with `--open`. When the user said to go straight to the finished film, the question above is not asked either: make these choices, release scope excepted, and record each as chosen on their behalf; see "Gates" in the main skill file.

**Check**: someone who has not read the book can say, after reading the plan, who it is about, what they choose and what it costs them, and can also name one question they still want to ask.

## Check it yourself before handing over

Go through the "Check" of every section. If there is an event table, also run the command below; the light track has no such table, so check beat by beat yourself:

```sh
python3 -B "$S/scripts/prep.py" -p "$P" check
```

The command compares what you filled in; it does not read the book.

- **What the script reports as errors**: a missing or duplicated column; a missing or repeated event number; a value other than the fixed ones in Category, Main chain or Handling; a Cause or Effect that points to an event that does not exist or to the event itself; an event on the main chain marked `cut`; a cut with no Loss if cut. Once the scene list exists, also a main chain event marked `keep` or `merge` that is in no scene.
- **What it reports as warnings, which do not block**: a link filled in at only one end; a main chain event with an empty Cause or Effect (the first and the last are exempt, and so is a Cause marked `not given`); a main chain that cannot be followed through its links; a core event with no Choice or no Road not taken; a core event that has been cut.
- **What a person has to look at**: whether each link runs in the right direction, whether the cause is really the cause, whether the category is right.

The summary at the end names the tables as `Checked` (at least one row was read), `Empty` (a header and no rows), `Unreadable` or `Not created`. Only those under `Checked` were looked at, so read that line before trusting a zero.

For where the method comes from, see [Basis for the method](basis.md); open it only when the user asks why it is done this way.

## Treat a what-if adaptation as a different film

**Because** speculation is not a fact of the original (Fact 4), and the audience cannot look back (Fact 1).

**So** mark the point where the story branches, work out the consequences of each branch separately, and do not write them as facts of the original. Before the branch, the lines, base images and shot numbers are identical in both versions. From its first shot to the end of the film, the hypothetical line permanently shows an "IF hypothesis" label; the label is a text layer belonging to the hypothetical version, which is released as a separate film. Give the hypothetical version its own project folder, and copy the line numbers and shot numbers of the shared part exactly.

**Check**: the hypothetical line uses nothing that belongs only to the original line.
