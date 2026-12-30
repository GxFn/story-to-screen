# Language: English

The film language is a setting (setting: Film language). Read this file when the language is English, together with [Voice script](script.md), [Recording and assembling the voice master](voice.md) and [Timeline and delivery](finish.md).

**This file is an empty frame.** Every film made with this skill so far is in Chinese; no English film has been made with it. All that can be written below is what the scripts do today and which parts you have to test yourself. When you make the first English film, add what you find out here and to `tools.md` in personal settings.

## What the scripts do today

- When the film language is `en`, `prep.py` measures line length in words. By default `budget` suggests 10–18 words per line, the limit is 24 words, and time is estimated at 2.5 words per second. These three figures are starting points (convention) and have not been tested by reading aloud, which `budget` also says; after a test recording, change them with `check --max-chars` and `--chars-per-sec`.
- Words are counted by spaces and punctuation: contractions and hyphenated words count as one, and so do words with accented letters, such as `Naïve` or `café`.
- The lines-per-minute and shots-per-minute defaults, and the one measured split between narration and dialogue, 70/30, come from one first-person film in Chinese; `budget` applies no split unless one is given. They are not English figures either.
- `record.py` passes the language name to the engine as `english`. This has not been tested with an actual recording.
- Column names, JSON keys and fixed values are accepted in English, and the scripts print in English. The English forms were checked against test tables only; no film has been planned with them.

## What you have to test yourself

- Writing for the ear: follow the rules in [Voice script](script.md) that stand in any language (one line says one thing, name the person before what happens, leave pauses for action). Which written words need replacing in spoken English, and how long a line can be before it tires the listener, have not been tested.
- Recording: which words the engine misreads, and how to correct them, have not been tested.
- Subtitles: how many words go on a line, and which typeface and size to use, have not been tested. The type size in [Chinese](lang-zh.md) was set for Chinese characters and cannot be carried over.
