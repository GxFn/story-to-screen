# 接法：千问 Qwen3-TTS（Apple 芯片，mlx-audio）

这是随技能带的唯一一种配音引擎接法，`scripts/record.py` 只认它。引擎装在哪，由使用者在公用设置里写（设置项：配音引擎路径），下文记作 `E`。脚本不下载模型。

用别的引擎，照 [录音与合稿](voice.md) 的规矩自己接。录出的 WAV 和同名 JSON 放进 `work/voice/takes/` 以后，合稿和复听的脚本照常用。

## 环境

确认可信的 `venv/bin/python3`、Apple Metal、`mlx-audio 0.6.13` 和 `Qwen3-TTS-12Hz-1.7B-CustomVoice-4bit` 在位，`venv` 和模型夹都放在 `E` 下面。只复用该环境与模型，输出写到新书。平台不匹配，仍可用已有 WAV 做合稿和复审。

`record.py` 按公用设置里的成片语言告诉模型用哪种语言，也可以加 `--lang zh` 指定。中文是做完的片子实录过的；英文只是把语言名换成了 `english`，没有实录过，头一次用先试一句。

`voice` 填预设音色名，如 `Ryan`。填了没有的名字，脚本会列出本机有哪些。通用脚本只覆盖预设和同人试音承接。

## 写任务，录音

把同一人的连续语意按段放进 `work/voice/jobs.json`，怎样分段、怎样编号见 [录音与合稿](voice.md) 的“录音”一节。同一批里一条报错，后面的会停，先查停在哪一条，从那一条接着录。把角色说明放在 `direction`，只有 `text` 会读出来。

```json
[
  {"id":"s001-002a","who":"叙述者","voice":"Ryan","text":"那天，雨刚停。车站里，只剩下我们两个人。","direction":"用普通话安静地回忆，简短自然。把最后几个字说轻。","seed":21},
  {"id":"s003a","who":"叙述者","voice":"Ryan","text":"末班车还要等四十分钟。","direction":"延续原来的近讲距离，平平地报出时间。","seed":21}
]
```

```sh
J="$P/work/voice/jobs.json"
"$E/venv/bin/python3" -B "$S/scripts/record.py" -p "$P" --engine "$E" --jobs "$J" --plan
"$E/venv/bin/python3" -B "$S/scripts/record.py" -p "$P" --engine "$E" --jobs "$J" --only s001-002a
```

- 录音进入 `work/voice/takes/`。同名 JSON 记下生成条件和音频摘要。补录时先在任务里加一条新编号，如改过表演提示的 `s003b`，再 `--only s003b`；点了任务里没有的编号，整批会被拒绝。去掉 `--only` 就顺录所有缺少的段。沿用前检查输入、模型、脚本版本及 WAV 完整性。详细过程只看 `work/voice/record.log` 的末几行。
- 确认第一条样音的文字和表演后，可在同一演员后续任务添加 `anchor`，值为本工程该候选的实际文件名去掉 `.wav`。限 0.2–10 秒的同人同预设自产试音，旧文件原样保留。脚本把音频和相应文字一起提供给模型，导出续说的部分。核对是否串进前句、开头空太久或尾音少字。这个方式只能帮助稳定表演，仍需听审。
- `limit` 默认 160，接近上限时查截尾。缓存复用保证的是已有文件原样保留。
