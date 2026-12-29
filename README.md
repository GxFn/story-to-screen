# story-to-screen · 故事成片

An agent skill that turns a story into a narrated short film a first-time viewer can follow in one watch. It walks an AI coding agent through seven steps: adaptation plan, narration script, storyboard, visual style, voice casting and recording, picture lock, and final assembly. It stops for your decision at four points and never spends money, uploads your material, or pushes code without asking.

What ships today is one complete path: **a book or manuscript → an illustrated film with voice-over and subtitles**. The skill text is in Chinese. The film language is a setting; only Chinese has been used on finished films so far, and the English module is a stub.

---

把一个故事做成一部有声短片，让第一次看的人只看一遍就看得懂。这是一份给 AI 编码助手读的技能：它照七步做，在四处停下来等你定。

## 它做什么

| 步 | 做什么 | 谁定 |
| --- | --- | --- |
| 1 | 读懂来料，写改编方案 | **你认可** |
| 2 | 排场次，写声音稿 | |
| 3 | 每场设计，排分镜 | |
| 4 | 定画风，建设定，做一场小样 | **你挑画风，认可小样，批准全片开工** |
| 5 | 选声，录全稿 | **你认可试声** |
| 6 | 按录好的声音锁镜，成批出图 | |
| 7 | 合成，字幕，核验，交付 | 你在手机上看过 |

每次交给你之前，另有一个没参与制作的会话先挑一遍毛病。

## 它不问不做的

花钱；把稿件、图或声音传到外面的服务；创建会留下来的音色；推送到代码仓库。要登录的平台，你说过可以才用，只搜索和浏览。

## 现在做得了什么

- **做完整的**：来料是书或文稿，出画是静态插画加有限运动，配音和字幕是中文。
- **留了位置、还没做的**：来料是你自己的梗概；用视频模型出画；英文成片；千问以外的配音引擎。
- **诚实的交代**：有一批规矩是从做完的几部片子里总结的，还没有在新的一部上照做过。哪些验过、哪些没有，写在 [方法依据](references/basis.md) 末尾。

## 要准备什么

- 一个能读技能、能跑命令、能出图的 AI 编码助手。
- Python 3.10 以上，FFmpeg，NumPy，Pillow。
- 配音：随带的接法只认 Apple 芯片上的千问 Qwen3-TTS（mlx-audio）。模型自己装，脚本不下载。没有配音引擎也能做到分镜。

## 怎么装

把整个文件夹放到你的助手读技能的地方，名字保持 `story-to-screen`。

## 第一次用

对助手说要用这个技能做一部片。它会先说明自己做什么、停在哪里，再问你五个问题：片子给谁看，成片语言，工程放哪，用什么出图，用什么配音。答案存在你机器上的 `_shared/settings.md`，以后不再问。详见 [首次使用](references/setup.md)。

你的设置、你看图说过的话、你机器上工具的脾气，都只在你自己的 `_shared/` 里，不属于这份技能，也不要提交到公开的仓库。

## 文件

| 部分 | 文件 |
| --- | --- |
| 核心 | [SKILL.md](SKILL.md)，[首次使用](references/setup.md)，[独立复核](references/audit.md)，[方法依据](references/basis.md) |
| 来料 | [书或文稿](references/source-book.md) |
| 中段 | [声音稿](references/script.md)，[分镜](references/storyboard.md)，[录音与合稿](references/voice.md)，[复听](references/review.md) |
| 出画 | [静态插画](references/picture-stills.md)，[排片与交付](references/finish.md) |
| 语言 | [中文](references/lang-zh.md)，[英文](references/lang-en.md) |
| 接法 | [千问配音](references/engine-qwen-mlx.md) |
| 脚本 | `scripts/`：首次使用、进度、前期检查、录音、合稿、复听、联系表、封装、总览 |
| 个人设置的模板 | `templates/` |

## 许可

MIT，见 [LICENSE](LICENSE)。
