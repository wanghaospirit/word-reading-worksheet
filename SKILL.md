---
name: word-reading-worksheet
description: 生成小学语文字词读音练习卷。用于用户要求按识字表、写字表、生字表、词语表、某课、某单元或自定义字词生成可打印 A4 练习卷/答案卷时；支持单字和词语，四线格中让孩子标注拼音或在答案版显示拼音，下面用米字格/连续字格印出字词。触发语包括拼音练习卷、字词读音练习卷、识字表拼音、写字表拼音、生字表拼音、词语表拼音、给某课生字标读音、pinyin worksheet、Chinese word reading worksheet。
---

# 生成字词读音练习卷

## 工作流

1. 先确认用户要生成的范围：教材版本、年级、册别、课文/单元/整册，以及要单字、词语还是两者都要。
2. 优先使用用户提供的教材截图、PDF、文本或数据文件。用户没有提供时，可以帮助用户查找公开来源，但要说明来源需要按实际教材核对。
3. 把来源整理为本 skill 的 JSON 数据格式。不要凭记忆补字词或拼音；多音字、多音词按读音拆成多条。
4. 运行 `python3 generate.py --data <数据文件>` 生成 HTML；如果本机能找到 Chrome/Chromium/Edge，会同时生成 PDF。
5. 如用户要“答案版”“带拼音版”，加 `--show-pinyin`。
6. 如用户要“看拼音写字词”，加 `--show-pinyin --hide-text`。
7. 生成整课、整单元或整册时，必须检查 PDF 首页和至少一个跨页位置，确认正文没有被分页规则挤到空白页。
8. 生成后告诉用户输出文件路径，并提醒教材版本和读音需要按老师/课本口径核对。

## 默认命令

```bash
python3 generate.py
```

默认读取 `data/siji_shizi.json`。指定数据文件：

```bash
python3 generate.py --data data/yinianji_shizi.json --volume 上册
```

生成答案版：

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

## 常用参数

| 参数 | 说明 |
|---|---|
| `--data` | JSON 数据文件路径 |
| `--output` | 输出目录 |
| `--volume` | 只生成指定册，如 `上册`、`下册` |
| `--show-pinyin` | 在四线格中显示拼音，生成答案版 |
| `--hide-text` | 隐藏字词，只保留拼音和空白字格，生成看拼音写字词 |
| `--html-only` | 只生成 HTML，不尝试转 PDF |
| `--browser` | 指定 Chrome/Chromium/Edge 可执行文件 |
| `--layout` | 版式预设，默认 `auto`；`lower` 一二年级、`middle` 三四年级、`upper` 五六年级 |
| `--columns` | 每行格子数；不传时按年级自动 |
| `--grid-size` | 单字格边长；不传时按年级自动 |
| `--font-size` | 字词字号；不传时按年级自动 |
| `--pinyin-height` | 拼音四线格高度；不传时按年级自动 |
| `--pinyin-font-size` | 拼音字号 |
| `--pinyin-font-family` | 拼音 CSS 字体栈；优先使用拼音友好字体 |
| `--pinyin-font-file` | 指定本地字体文件并嵌入 HTML/PDF |
| `--row-gap` | 字词项目行距；不传时按年级自动 |
| `--line-width` | 拼音线宽占单元宽度百分比 |

## 数据格式

推荐使用 `items`，每项用 `text` 表示单字或词语：

```json
{
  "title": "人教部编版小学语文一年级 · 词语表",
  "grade": "一年级",
  "publisher": "人教部编版",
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

旧数据里的 `chars` 仍然支持：

```json
{"char": "剥", "pinyin": "bō"}
```

也可以写成：

```json
{"text": "剥", "pinyin": "bāo"}
{"word": "鲜花", "pinyin": "xiān huā"}
```

## 数据来源原则

- 优先使用用户提供的教材照片、PDF、文本或本地数据。
- 查找网络资料时，优先找出版社、学校或教育主管部门公开资料；第三方教材镜像只作辅助定位。
- 抽取后要核对教材版本、年级、册别和页码/课文范围。
- 公开分发 skill 时，不要声称内置数据覆盖全部教材；内置数据只是样例或已整理数据，仍需用户按实际教材核对。

## 拼音和读音处理

- 拼音字体默认不用 Times New Roman，优先尝试拼音友好字体，再回退到系统楷体；圆润/手写感字体作为后备。
- 如果用户机器安装了 `Pinyinia_a`、`LXGW Pinyin`、`Pinyin Wenkai` 等拼音字体，默认字体栈会优先使用。
- 若用户提供字体文件，用 `--pinyin-font-file` 嵌入；不要把来源不明或授权不清的字体随 skill 发布。
- 若特别需要单层 `a/g` 的儿童书写风格，优先安装或指定 `Pinyinia_a`、`LXGW Pinyin` 等专门拼音字体，而不是依赖普通英文字体。
- 自动生成拼音后，人工核对多音词和轻声词。常见例子：`供养 gōng yǎng`、`规矩 guī ju`、`胳膊 gē bo`、`窟窿 kū long`、`侍候 shì hou`。
- 拼音正词法要按词分写；词语拼音中用空格分隔音节。
- 拼音字母之间不要额外拉开字距；音节间用空格区分即可。

## 输出说明

- 练习版：四线格留空，孩子在字词上方标注拼音。
- 答案版：四线格中显示 `pinyin` 字段。
- 看拼音写字词：四线格中显示 `pinyin`，下面只保留空白米字格/词语格。
- 默认按年级自动选择版式：一二年级大格 6 列；三四年级稍小、稍紧凑 7 列；五六年级更小、更紧凑 8 列。
- 如果数据没有年级信息，默认按一二年级处理；用户可用 `--layout` 或具体尺寸参数覆盖。
- 单字用一个米字格；词语用连续米字格，每个汉字一个格，上方共用一组拼音四线格。
- 整册输出时允许网格跨页，但单个字词格不可拆页；验证时不要只看小样例。
- 始终生成 HTML；PDF 依赖本机 Chrome、Chromium 或 Edge。找不到浏览器时，HTML 仍可用浏览器手动打印成 PDF。
