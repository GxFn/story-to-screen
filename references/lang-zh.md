# Language: Chinese

The film language is a setting (setting: Film language). Read this file when the language is Chinese, together with [Voice script](script.md), [Recording and assembling the voice master](voice.md) and [Timeline and delivery](finish.md): those three hold the rules that stand in any language, and this one holds only the rules and figures specific to Chinese.

`prep.py` reads "Film language" from the shared settings and calculates as English when it is not filled in, so for a Chinese film fill it in first, or add `--lang zh`, as in `prep.py -p "$P" --lang zh check`. When the language is Chinese, the script estimates time at 3.8 Chinese characters per second by default; if a test recording measures differently, change it with `check --chars-per-sec`.

## Write for the ear

- A line is usually 8–14 characters (convention); above 16 characters, split it (taken from the standard for the number of characters in one subtitle line, see [Basis for the method](basis.md)). `check` reports lines over 16 characters by default; change this with `--max-chars`.
- Break up long modifiers. Change “那个穿着黑大衣站在门口的男人” (the man wearing a black overcoat standing in the doorway) to “门口站着个男人，穿黑大衣” (a man stood in the doorway, in a black overcoat).
- Clear out translationese. Change “当……的时候” (at the time when …) to telling things in the order they happened; change “做出决定” (make a decision) to “决定” (decide); turn “被” (the passive marker) into the active wherever you can; split a line that has two or more “的” (the modifier particle).
- Replace words that are easily misheard because they sound like others. Where a two-character word can replace a single-character one, use it.

## Recording

- State in the performance direction that Mandarin is to be used; for the wording see the example in [Engine: Qwen3-TTS](engine-qwen-mlx.md).
- For characters with several readings and characters that are misread, first adjust the spoken wording, the punctuation or the performance direction, then try it and re-record it together with the neighbouring lines of the same meaning.

## Subtitles

- Words that go on screen are written in Chinese, not carried over from the English examples in the other references. The standing mark of a hypothesis line is “IF 假设”. The values of `tag` are 画外, 电话, 信中 (a letter being written), 来信 (a letter that has already arrived) and 默念; the subtitle credit then reads like `名字 · 信中`.

- One subtitle is one line, with the length given under "Write for the ear" above: 8–14 characters, limit 16.
- Reference values for 1080p: narration in 53 px bold Song typeface, with an outline and a shadow close to the characters (observed on one film).
