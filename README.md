# 生成字词读音练习卷

这是一个给 Codex / OpenClaw 使用的 agent skill，用来从小学语文识字表、写字表、生字表、词语表或自定义字词中生成 A4 可打印的读音练习卷。

练习卷上方是拼音四线格，下方是米字格/连续字格。孩子可以在四线格中给单字或词语标注拼音；也可以生成带拼音的答案版。

## 下载和安装

直接下载：

```bash
git clone https://github.com/wanghaospirit/word-reading-worksheet.git
cd word-reading-worksheet
python3 generate.py
```

作为 Codex skill 使用时，可以把仓库放到本机 skills 目录中，例如：

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/wanghaospirit/word-reading-worksheet.git ~/.codex/skills/word-reading-worksheet
```

作为 OpenClaw skill 使用时，可以通过 OpenClaw 的本地或 Git skill 安装方式安装；仓库根目录已经包含 `SKILL.md`。

## 快速开始

```bash
python3 generate.py
```

指定数据：

```bash
python3 generate.py --data data/yinianji_shizi.json --volume 上册
```

生成词语答案版：

```bash
python3 generate.py --data data/words.sample.json --show-pinyin
```

生成看拼音写字词：

```bash
python3 generate.py --data data/words.sample.json --show-pinyin --hide-text
```

指定拼音字体：

```bash
python3 generate.py --data data/words.sample.json --show-pinyin \
  --pinyin-font-family '"Pinyinia_a", "Comic Sans MS", "Kaiti SC", sans-serif'
```

嵌入本地字体文件：

```bash
python3 generate.py --data data/words.sample.json --show-pinyin \
  --pinyin-font-file assets/fonts/Pinyinia_a.ttf
```

只生成 HTML：

```bash
python3 generate.py --data data/words.sample.json --html-only
```

强制使用三四年级紧凑版式：

```bash
python3 generate.py --data data/siji_xia_ciyu.json --layout middle
```

脚本会始终生成 HTML。如果本机能找到 Chrome、Chromium 或 Edge，会同时生成 PDF；否则可以打开 HTML 后手动打印为 PDF。

## 年级版式

脚本默认使用 `--layout auto`，会根据数据里的 `grade` 或标题自动选择版式：

| 年级 | 预设 | 说明 |
|---|---|---|
| 一二年级 | `lower` | 大格、6 列，适合精细控制还在建立的阶段 |
| 三四年级 | `middle` | 格子小一档、7 列，更紧凑 |
| 五六年级 | `upper` | 格子再小一档、8 列，适合更高年级 |

如果自动识别不到年级，会使用一二年级版式。可以用 `--layout lower|middle|upper` 强制指定，也可以单独传 `--columns`、`--grid-size`、`--font-size`、`--row-gap` 等参数覆盖。

## 拼音字体

脚本默认使用拼音友好的字体栈，避免把拼音渲染成普通 Times 英文字体。默认优先级包括 `Pinyinia_a`、`LXGW Pinyin`、`Pinyin Wenkai`、系统楷体和圆润/手写感后备字体。

如果机器上安装了专门拼音字体，会自动优先使用；如果有授权明确的字体文件，可以通过 `--pinyin-font-file` 嵌入到 HTML/PDF。公开分发时不要把授权不清的字体文件打包进 skill。

如果特别需要单层 `a/g` 的儿童书写风格，建议安装或指定专门拼音字体，例如 `Pinyinia_a`、`LXGW Pinyin` 等。

拼音字母之间默认不额外拉开字距，音节间用空格区分。

## 数据格式

推荐使用 `items`：

```json
{
  "title": "人教部编版小学语文一年级 · 词语表",
  "source": "用户提供的一年级下册词语表截图",
  "volumes": [
    {
      "volume": "下册",
      "units": [
        {
          "name": "第一单元",
          "lessons": [
            {
              "name": "1 春夏秋冬",
              "items": [
                {"text": "春风", "pinyin": "chūn fēng"},
                {"text": "冬雪", "pinyin": "dōng xuě"},
                {"text": "花", "pinyin": "huā"}
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

旧格式 `chars` 也支持：

```json
{"char": "剥", "pinyin": "bō"}
```

## 数据来源说明

请优先使用用户提供的教材截图、PDF、文本或本地数据。网络资料只能作为辅助定位，最终应按实际教材版本和老师口径核对。

公开分发时，不建议声称内置数据覆盖全部教材；内置数据可作为样例或已整理资料使用。

本仓库代码按 MIT License 开源。教材相关字词数据仅用于个人学习练习和格式示例，使用者应按实际教材版本、出版社授权边界和老师口径自行核对。

## 读音校对

如果用工具自动生成拼音，生成后要人工核对多音词和轻声词。例如：`供养 gōng yǎng`、`规矩 guī ju`、`胳膊 gē bo`、`窟窿 kū long`、`侍候 shì hou`。

整册或长列表生成后，建议渲染 PDF 首页和跨页位置，确认正文没有被分页规则挤到空白页。
