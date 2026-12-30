# Engine: Qwen3-TTS on Apple silicon (mlx-audio)

This is the only voice engine wiring that comes with the skill, and the only one `scripts/record.py` recognises. The user writes where the engine is installed in the shared settings (setting: Voice engine); it is written as `E` below. The script does not download models.

To use another engine, wire it yourself by the rules in [Recording and assembling the voice master](voice.md). Once the recorded WAV files and the JSON files of the same name are in `work/voice/takes/`, the assembly and re-listening scripts work as usual.

## Environment

Confirm that a trusted `venv/bin/python3`, Apple Metal, `mlx-audio 0.6.13` and `Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit` are in place, with both `venv` and the model folder under `E`. Only reuse that environment and model; write the output to the new book. If the platform does not match, you can still assemble and review existing WAV files.

`record.py` tells the model which language to use: the one given with `--lang`, or else the film language in the shared settings, or English if that is unanswered. The language goes into each take's fingerprint and its JSON file, so the same job recorded in another language is a new take. Older takes whose JSON names no language stay on disk but are not reused: run the whole jobs file again and every one of them is recorded anew under a new file name. The same happens when the engine, the model or `record.py` itself has changed. To record only a few lines of such a film, name them with `--only`. Chinese has been recorded for real on the films made so far. For English, only the language name was changed to `english`, and it has not been tested with an actual recording, so try one line before first use.

Fill `voice` with a preset voice name, such as `Ryan`. If you give a name that does not exist, the script lists the ones available on this machine. The general script covers only preset voices and anchoring to an audition take of the same person.

## Write jobs, record

Put one person's continuous meaning into `work/voice/jobs.json` segment by segment; for how to divide and number segments, see the "Recording" section of [Recording and assembling the voice master](voice.md). When one job in a batch fails, the ones after it stop; first find out which one it stopped at, then continue recording from there. Put the performance direction in `direction`, a phrase or two on how this segment should sound; only `text` is read aloud. How to write it is in "What the engine is told" in [Recording and assembling the voice master](voice.md). Three things are particular to this engine. The voice is the preset: describing age or register in `direction` does not change it. The engine's own examples are as short as "用特别愤怒的语气说" and "Very happy.", and write the direction in the language of the text. The open models are not documented as taking bracketed tags, and a line that is only laughter has come out with words in it (observed).

The example is a Chinese film told in the first person, so the speaker is the character's own name, `Lin An`. The same two takes, lines and speaker carry on through [Recording and assembling the voice master](voice.md), [Re-listening without burning context](review.md) and [Timeline and delivery](finish.md).

```json
[
  {"id":"s001-002a","who":"Lin An","voice":"Ryan","text":"那天，雨刚停。车站里，只剩下我们两个人。","direction":"用普通话安静地回忆，简短自然。把最后几个字说轻。","seed":21},
  {"id":"s003a","who":"Lin An","voice":"Ryan","text":"末班车还要等四十分钟。","direction":"用普通话，平平地报出时间，近而轻。","seed":21}
]
```

`text` is what the model reads aloud, so it stays in the film language. In English the two jobs say:

- `s001-002a`, text: "That day, the rain had just stopped. In the station, only the two of us were left." Direction: "Recall quietly in Mandarin, brief and natural. Say the last few words lightly."
- `s003a`, text: "The last bus was still forty minutes away." Direction: "In Mandarin, state the time flatly, close and quiet."

The commands name the language, because these lines are Chinese and an unanswered setting would record them as English:

```sh
J="$P/work/voice/jobs.json"
"$E/venv/bin/python3" -B "$S/scripts/record.py" -p "$P" --lang zh --engine "$E" --jobs "$J" --plan
"$E/venv/bin/python3" -B "$S/scripts/record.py" -p "$P" --lang zh --engine "$E" --jobs "$J" --only s001-002a
"$E/venv/bin/python3" -B "$S/scripts/record.py" -p "$P" --lang zh --engine "$E" --jobs "$J"
```

The first command only counts, how many takes would be reused and how many recorded, and names none of them; the second records one take to listen to, and the third records everything still missing.

- Recordings go into `work/voice/takes/`. A JSON file of the same name records the generation conditions and the audio digest. To re-record, first add a job with a new number, such as `s003b` with a changed performance direction, then run `--only s003b`; naming a number that is not in the jobs file gets the whole batch refused. Without `--only`, it records every missing segment in order. Before reusing a recording, it checks the input, the language, the model, the script version and the integrity of the WAV. For the detailed process, look only at the last few lines of `work/voice/record.log`.
- Once you have confirmed the words and the performance of the first sample, you can add `anchor` to later jobs of the same actor; its value is the actual file name of that take in this project, without `.wav`. It is limited to self-made audition takes of 0.2–10 seconds, by the same person with the same preset, and the old file is kept as it was. The script gives the model the audio together with its text and exports the part that continues from it. Check whether the previous line has leaked in, whether the silence at the start is too long, and whether words are missing at the tail. This method only helps to steady the performance; you still have to listen.
- `limit` is 160 by default; when a take comes close to the limit, check for a cut-off ending. What cache reuse guarantees is that existing files are kept as they are.
