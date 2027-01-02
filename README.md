# story-to-screen

English | [简体中文](README.zh-CN.md)

An agent skill that turns a story into a narrated short film a first-time viewer can follow in one watch.

It walks an AI coding agent through seven steps and, by default, stops at four forks for your decision: the adaptation plan, the style, the voice audition, and the go-ahead for full production. At six points, before work is handed to you, a second session that took no part in making it looks for faults; if your agent cannot open one, it says so instead of checking its own work. It never spends money, sends your manuscript, images or audio to an outside service, creates a persistent voice or pushes code without asking.

What ships today is one complete path: **a book or manuscript → a film of still illustrations with limited motion, several voices and subtitles.**

## The seven steps

| Step | What happens | Who decides |
| --- | --- | --- |
| 1 | Read the source, write the adaptation plan | **You approve it**, including how much the narrator says and how much the picture moves |
| 2 | Lay out the scenes, write and revise the voice script | |
| 3 | Design each scene and its shots: what is looked at, how large, from where; build the storyboard | |
| 4 | Find references, show you at least five style options before any is corrected, check the ones you keep, build the design tables, make one sample scene; check motion and on-screen text in the sample | **You pick the style**, approve the sample, then **give the go-ahead for full production** |
| 5 | Cast voices, lock the script, record all of it; listen to the assembled voice from start to end | **You approve the voice audition** |
| 6 | Lock picture to the recorded voice, make the remaining images; go through every cut with the words spoken there | |
| 7 | Assemble, subtitle, verify, make the cover, deliver; three checks are left for the finished film | You watch it on a phone and **pick the cover** |

Faults are looked for at the earliest step where they exist, because a late change costs more. The check on cuts has its own command, `sheet.py cuts`: for every cut it puts the last frame before and the first frame after side by side, with the words spoken at that moment underneath. It only lays them out; someone still has to look.

## Bring what you already have

The table above is the long way round, for when all you have is a title. Whatever you bring is a decision already made, and it stands in for the work that would have made it:

| You bring | What is skipped |
| --- | --- |
| The text | Looking for it; it is only checked for completeness and edition |
| How you want it told | The questions about the telling |
| A style: images, a style code, a named work | Finding references and the round of open options; one image is made and put beside yours |
| Finished images | They go straight into the shot list |
| "Go straight to the finished film" | Every stop where you would choose or approve; the maker chooses, marks each choice as unseen by you, and hands them over with the film |

Going straight through never covers spending money, uploading, creating a lasting voice or pushing; those are asked each time.

A setting has three layers, and the nearest one wins: your personal settings are where a film starts, what you say when a film begins holds for that film, and what you say in the middle holds for that step. Nothing is inferred from past films.

## What it never does without asking

Spend money. Send your manuscript, images or audio to an outside service. Create a voice that persists after use. Push to a repository. It asks each time, and one yes does not carry over to the next. Platforms that need a login are used only after you say so, and only to search and browse; that permission does not cover uploading.

## What it asks you to allow

Your agent app decides what a skill may do, and its permission prompts are yours to answer. The skill sets no rules for the app. So that a prompt does not look like a fault, this is what it will ask for:

| What | When | If you refuse |
| --- | --- | --- |
| Read and write files in the project folder | Throughout | Nothing can be done |
| Run programs on your machine: Python, FFmpeg, a voice engine | Checking tables, compositing, recording | Scripts and images only; no checks, no assembled film |
| Go online | Finding references, checking period facts | Only the material you provide is used |
| The browser you are logged in to | Platforms you have allowed, to search and browse only | Public pages only |

It does not touch files outside the project folder, except the source material you point it to and the place you choose for a copy of the finished film. It does not open keys or change system settings.

## What you get

Each film has its own folder. `release/` holds three things with fixed names: `<project>.mp4`, the version to watch now; `cover.png`, a cover painted for the film with the title set by program; and `readme.md`. Earlier versions are kept in `release/versions/`. Everything needed to remake the film stays in `work/`. If you want a copy of the finished film somewhere else, it asks once at the first delivery and remembers.

## Languages

- **The skill text is in English.**
- **Working language** is a setting: the language the agent talks to you in and writes tables and notes in. English and Chinese are supported; the columns and fixed values of the pre-production tables are accepted in both, and so are some keys of the voice script. The remaining JSON keys are English only.
- **Film language** is a separate setting: the language of the voices and subtitles. Everything shown on screen follows it too, such as character introduction cards and chapter titles. Only Chinese has been used on the films made so far. The English module is a stub with untested starting numbers.
- Script output is in English, except step and state names and the overview page, which follow the working language.

The skill was first written in Chinese. That version is the first commit of this repository, tagged `zh-v1`. It stops there and is not kept up to date: the fixes and additions made since are in the English text only. To work in Chinese, set the working language to Chinese instead.

## What works and what does not, honestly

- **Done end to end:** book or manuscript in; still illustrations out; Chinese voices and subtitles. Several films were delivered this way.
- **Partly supported, never finished:** your own outline as the source has a short note on how to adapt the event table, but no film has been made from one. English-language films have starting numbers in the scripts, but nothing has been read aloud or recorded in English. For another voice engine there are rules for wiring it in yourself, no ready-made wiring.
- **Not written:** generated video for the picture; a method for sound effects.
- **Not verified:** a batch of rules was distilled from those films. One film has since been made with this skill from start to finish, and what its user found changed the rules on narration, on finding a style, on motion and on voice direction; those rules as they now stand have not been used on a film. On 2027-01-01 the skill was reviewed for rules that held the model back: rules were sorted into hard constraints, defaults and settings, and what the user brings was made to stand in for the work that would have produced it. No film has been made under that revision yet. Checking each kind of fault at its earliest step is one of them: on the films made so far these faults were looked for in the finished film, and one film has been made in the new order. Tried on one older film, the cut strips showed fewer than half of the places that had later been changed, so they do not replace watching. The English text is a translation; one film has been made from it, with Chinese as the working language, and none in English. The list is at the end of [Basis for the method](references/basis.md).

## Requirements

- An AI coding agent that can read skills, run commands and generate images.
- Python 3.10 or later. The pre-production checks need nothing else.
- For assembling the voice, muxing and taking frames from a film: FFmpeg, including `ffprobe`. NumPy for scanning and assembling audio.
- Pillow for contact sheets made from the storyboard images and for cut strips. Contact sheets taken from a film work without it, only without labels.
- Voice: the bundled engine wiring is for Qwen3-TTS on Apple silicon (mlx-audio). You install the model yourself; the scripts download nothing. Without a voice engine you can still do the script, storyboard, style and images, make a silent version with subtitles, or assemble and re-listen to recordings you already have as WAV.

## Install

Put this folder where your agent loads skills from, and keep the name `story-to-screen`.

## First use

Tell the agent you want to make a film with this skill. It explains what it does and where it stops, then asks six questions: who the film is for, the film language, the working language, where projects live, which image tool, which voice engine. Then it creates your settings pages in your working language and saves the answers on your machine in `_shared/settings.md`. They are not asked again; if first use broke off halfway, or an update adds a question, only the missing ones are asked. See [First use](references/setup.md).

Your settings, what you said while looking at images, and how the tools on your machine behave all stay in your own `_shared/` folder. They are not part of this skill and should not be committed to a public repository.

## Files

| Part | Files |
| --- | --- |
| Core | [SKILL.md](SKILL.md), [First use](references/setup.md), [Independent audit](references/audit.md), [Basis for the method](references/basis.md) |
| Source material | [Book or manuscript](references/source-book.md) |
| Middle | [Voice script](references/script.md), [Scene design and storyboard](references/storyboard.md), [Recording and assembling the voice master](references/voice.md), [Re-listening without burning context](references/review.md) |
| Picture | [Still illustration](references/picture-stills.md), [Motion](references/picture-motion.md), [Timeline and delivery](references/finish.md) |
| Language | [Chinese](references/lang-zh.md), [English](references/lang-en.md), [Chinese names for tables, keys and values](references/names-zh.md) |
| Engine | [Qwen3-TTS](references/engine-qwen-mlx.md) |
| Scripts | `scripts/`: first use, project state, pre-production checks, recording, voice master, re-listening, contact sheets and cut strips, mux, overview |
| Personal settings templates | `templates/en/`, `templates/zh/` |

## License

MIT. See [LICENSE](LICENSE).
