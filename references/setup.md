# First use

- **Facts it rests on**: only the user can decide taste and direction (the Premise), so before starting, ask about the few things only the user knows. Sessions break off (Fact 10), so the answers are written to a file and not left in the conversation; once asked, a question is not asked again.
- **What it produces**: the personal settings folder `H/_shared/`, with all six questions in the "Answer before starting" table of `settings.md` answered.
- **Done when**: `setup.py check` exits 0. Only `check` tells you that; the pages existing is not enough, because they are created with the answers still open.

`H` is the folder that holds the project folders, and is itself one of the answers (Project root); `S` is the folder that holds this skill. The personal settings exist only on the user's own machine. They are not part of the skill and should not be committed to a public repository.

## Explain first, then ask

If `H/_shared/settings.md` does not exist, this is the first use. First tell the user, in the user's own language, what the passage below says. You need not recite it, but all four points must be covered:

> This skill turns a story into a narrated short film that viewers can understand in a single viewing.
>
> **How it works.** There are seven steps: adaptation plan, voice script, storyboard, style and sample scene, casting and recording, picture lock and remaining images, assembly and delivery. We get the words clear before drawing, and finish recording the voices before deciding how long each shot lasts, because the later a change comes, the more it costs.
>
> **Where it stops and waits for you.** Four places: the adaptation plan, the style, the voice audition, and the full production go-ahead, which I ask for after you have approved the sample scene. You decide these four, and I do not go past them until I hear from you. Questions you have not answered are kept on record; they do not count as your agreement.
>
> **What it never does without asking.** Spending money; sending the manuscript, images or audio to an outside service; creating a voice that stays on after use; pushing to a code repository. I ask you in person every time for these four, and do not accept "it's always fine from now on". For platforms that need a login, I use your account only after you have said I may, and then only to search and browse.
>
> **Where your settings are kept.** I will now ask you a few questions. The answers are saved in `_shared/settings.md` on this machine. To change something later, edit that page directly or tell me.

## Answer before starting

Without these answers the very first step would go in the wrong direction, so ask them all before starting. Ask them in one go, before creating any page, because two of the answers decide where the pages go and which language they are in. Give the default for each. If the user says "use the defaults for everything", record the defaults, and note in the column for exact words and date that the user said to use the defaults.

| Setting | What to ask | Default | Why it is needed at the start |
| --- | --- | --- | --- |
| Release scope | Who is the film for: only yourself and friends (`private`), or public release (`public`) | `public` | Whether images by living artists can be used as reference images, and how far the copyright of the source material must be checked, both follow from it |
| Film language | What language should the voices and subtitles be in (`en` or `zh`) | `en` | It decides which language rules to read, and whether the scripts estimate time by character or by word. Films have been made only in `zh` so far |
| Working language | Which language should we work in: our conversation, the tables, the notes (`en` or `zh`) | The language the user is speaking | It decides which column names and which template set are used; the skill text stays in English either way |
| Project root | In which folder should the project folders be created | The folder this session is working in | This is `H`: the scripts and the personal settings are all found from here |
| Image tool | What to make images with; if you know how many reference images it takes at once, say so | The image tool that comes with this session, limit still to be tested | Without knowing the limit, the image slots in the image brief cannot be allotted |
| Voice engine | What to make the voices with, and where it is installed | `none` | If there is one, its path is written here, and the scripts do not download models. Without one, no new voices can be recorded: scripts, storyboard, style and images can still be done, a silent version with subtitles can be made, and recordings the user already has as WAV can still be assembled and re-listened to |

Once the project root and the working language are known, create the pages in that language:

```sh
python3 -B "$S/scripts/setup.py" --root "$H" init --lang "$WORK_LANG"    # en or zh
```

It creates `H` if it does not exist and copies the template pages from `S/templates/en/` or `S/templates/zh/` into `H/_shared/`. It adds only what is missing and does not change an answer that is already there. Always give `--lang`: until Working language is answered, leaving it out means the English pages. The command exits 0 once the pages are in place and says how many questions are still open; that is not yet a finished first use.

Write the answers into the "Answer before starting" table in `settings.md`: the answer in the second column, the user's exact words and the date in the third. A question that has not been answered keeps `(unanswered)` in its cell. Do not add anything on the user's behalf, and do not stretch what the user said. Then check:

```sh
python3 -B "$S/scripts/setup.py" --root "$H" check
```

| `check` prints | Meaning | What to do |
| --- | --- | --- |
| Every row `answered`, then `Film language: … · Working language: …`; exit 0 | Done; the last line shows the two codes the scripts will actually use | See that they are what the user meant, then start |
| `open`; exit 1 | Not answered yet | Ask only about these |
| `invalid`; exit 1 | Something is written, but the scripts cannot tell what it means; it counts as unanswered | Rewrite it in one of the forms below |
| `conflict`; exit 1 | The same setting is on two rows with different answers, often once under its English and once under its Chinese name | Ask the user which one holds and delete the other row |

### What the scripts accept as an answer

The scripts find a setting by its row name, so keep the names exactly as the template writes them, capitals included; a row under any other name is not read. Matching backquotes and brackets around an answer are ignored, so `` `zh` `` and `(zh)` both read as `zh`.

| Setting | Accepted | Not accepted |
| --- | --- | --- |
| Film language, Working language | For Chinese: `zh`, `zh-CN`, `zh-Hans`, `zh-TW`, `zh-Hant`, `zh-HK`, `cn`, `Chinese`, `Mandarin`, `中文`, `简体中文`, `繁體中文`, `繁体中文`, `普通话`, `汉语`. For English: `en`, `en-US`, `en-GB`, `English`, `英文`, `英语`. Case does not matter, and a note may follow after a space or a bracket, as in `zh (Mandarin)` | Anything else is `invalid` |
| Release scope | `private`, `public`, `私下`, `自己和朋友看`, `公开`, `公开发`. Case does not matter, and one note in brackets may follow, as in `public (festival first)` | Anything else is `invalid`, a note without brackets included |
| Project root, Image tool, Voice engine | Any text. For no engine, write `none` | |
| Every row | | Counted as unanswered: an empty cell, `(unanswered)`, `unanswered`, `（未答）`, `未答`, `未定`, `tbd`, `?` |

On the command line, `--lang` takes only `en` or `zh`.

### A first use that broke off, or an older page

- **Broken off halfway.** The pages are there but some answers are not. Run `check` and ask only what it lists. Starting or resuming a project prints them in a line that begins `Open settings:` but does not stop you, so do not take a project that opens as proof that first use is finished.
- **An older table with five rows.** It has no Working language. Run `init --lang` again with the language the pages are in: it adds the missing row, prints `Added row: Working language`, and leaves the existing answers, exact words and dates as they were. Ask that one question, fill it in, then `check`.
- **Pages in the wrong language.** Run `init --lang` with the right one. Pages nobody has touched are replaced with that language's templates; pages with anything written in them stay as they are and are listed.

## Ask when needed

Ask these only at the step that needs them. Ask once and record the answer in the matching section of `settings.md`. Until then, follow the default.

| Setting | When to ask | Default |
| --- | --- | --- |
| Platform permissions | The first time you want to use a platform while looking for references | Do not use them; public channels only |
| Who operates other image tools | When choosing the style, if you would like the user to make images in another tool | None; even if there is one, programs do not operate it. Before changing this, check whether that tool's terms allow it |
| Source of the base style | When the user has a different idea while the visual thesis is being written | Today's illustration as the base style; public-domain old paintings and period research govern the details |
| Decision format | When the user finds the requests at the gates too long or too short | Three things for each item: the recommendation, what will be done once it is decided, what it would cost to change later |
| File naming | When the user wants a different naming rule | Lowercase English letters, digits, hyphens. If changed, the scripts may not recognize the names |
| Size and frame rate of the finished film | When the sample scene of each film is handed over | 1920×1080, 24 fps; this one is recorded per film in that film's state file, not in the personal settings |

## Never stored

Spending money; sending the manuscript, images or audio to an outside service; creating a persistent voice; pushing. These four never go into the personal settings. Ask in person every time, and each answer covers that one time only. A platform permission covers logging in, searching and browsing; it does not cover uploading.

## What the personal settings folder holds

| Page | What it records | Who writes it |
| --- | --- | --- |
| `settings.md` | What the user has decided | Written each time a question is asked; only the user's exact words |
| `eye.md` | What the user has said they like and dislike when looking at images | A line or two added each time the user has picked images |
| `tools.md` | The limits of the image, voice and film-checking tools on this machine, and the numbers found by trying them | Whichever film finds one adds a row |
| `lessons.md` | What went wrong | Looking back after delivery |
| `cases/` | Cases collected by medium, and which sites to look on | Researched after each film's style is chosen; copy over the ones the next film can still use |
| `in-use.md` | Who is using a shared account right now, when several sessions share it | The session using the account logs itself |
| `status.md` | Where each film is | Generated by `status.py`; do not edit by hand |

These pages are empty when first created. The rules in the skill come from the films made so far, but every machine's tools and every user's eye are different, so on the first film test more and record more: each time you find a limit in making images or recording, write it down.
