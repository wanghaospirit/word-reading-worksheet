#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成字词读音练习卷

生成 A4 可打印 HTML，并在本机有 Chrome/Chromium/Edge 时同时生成 PDF。
数据既支持单字，也支持词语；旧版 chars 数据可继续使用。
"""
import argparse
import html
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


DEFAULT_DATA = "data/siji_shizi.json"
DEFAULT_OUTPUT = "output/"
DEFAULT_COLUMNS = 6
DEFAULT_GRID_SIZE = 78
DEFAULT_FONT_SIZE = 56
DEFAULT_PINYIN_HEIGHT = 36
DEFAULT_PINYIN_FONT_SIZE = 20
DEFAULT_LINE_WIDTH = 100
DEFAULT_ROW_GAP = 24
DEFAULT_PINYIN_FONT_FAMILY = (
    '"Pinyinia_a", "LXGW Pinyin", "Pinyin Wenkai", "Pinyin Regular", '
    '"Kaiti SC", "STKaiti", "KaiTi", "Comic Sans MS", "Chalkboard SE", "Trebuchet MS", sans-serif'
)
LAYOUT_PRESETS = {
    "lower": {
        "label": "低年级",
        "columns": 6,
        "grid_size": 78,
        "font_size": 56,
        "pinyin_height": 36,
        "pinyin_font_size": 20,
        "row_gap": 24,
    },
    "middle": {
        "label": "三四年级",
        "columns": 7,
        "grid_size": 68,
        "font_size": 49,
        "pinyin_height": 32,
        "pinyin_font_size": 18,
        "row_gap": 18,
    },
    "upper": {
        "label": "五六年级",
        "columns": 8,
        "grid_size": 60,
        "font_size": 43,
        "pinyin_height": 30,
        "pinyin_font_size": 17,
        "row_gap": 16,
    },
}


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{full_title} · 字词读音练习卷</title>
<style>
{pinyin_font_face}
@page {{
  size: A4;
  margin: 1.2cm 1cm 1.2cm 1cm;
}}
* {{ box-sizing: border-box; }}
body {{
  font-family: "PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif;
  margin: 0;
  padding: 0;
  color: #111;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
h1.title {{
  text-align: center;
  font-size: 22px;
  margin: 8px 0 14px 0;
  letter-spacing: 0;
}}
.volume-badge {{
  display: inline-block;
  background: #2a5298;
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  padding: 3px 10px;
  margin-left: 8px;
  border-radius: 4px;
  vertical-align: middle;
}}
.meta {{
  display: flex;
  justify-content: space-between;
  gap: 24px;
  font-size: 14px;
  margin: 0 0 12px 0;
}}
.meta span {{
  display: inline-block;
  min-width: 120px;
  border-bottom: 1px solid #999;
  height: 22px;
}}
.unit {{ page-break-inside: auto; }}
h2.unit-title {{
  font-size: 17px;
  margin: 22px 0 14px 0;
  padding: 6px 12px;
  background: #eaf2ff;
  border-left: 5px solid #3a6ed8;
  color: #1a3a7a;
  page-break-after: avoid;
}}
h3.lesson-title {{
  font-size: 17px;
  font-weight: 700;
  margin: 18px 0 12px 0;
  color: #222;
  page-break-after: avoid;
}}
.count-tip {{
  font-size: 14px;
  color: #888;
  font-weight: normal;
  margin-left: 8px;
}}
.grid {{
  display: grid;
  grid-template-columns: repeat({columns}, minmax(0, 1fr));
  column-gap: 8px;
  row-gap: {row_gap}px;
  margin-bottom: 10px;
  page-break-inside: auto;
}}
.cell {{
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  min-width: 0;
  break-inside: avoid;
  page-break-inside: avoid;
}}
.cell.word {{
  grid-column: span var(--span);
}}
.pinyin-area {{
  width: var(--pinyin-width);
  min-width: {grid_size}px;
  height: {pinyin_height}px;
  position: relative;
  margin-bottom: 10px;
}}
.pinyin-text {{
  position: absolute;
  left: 0;
  right: 0;
  top: 50%;
  transform: translateY(-58%);
  text-align: center;
  font-family: {pinyin_font_family};
  font-size: {pinyin_font_size}px;
  font-variant-ligatures: normal;
  letter-spacing: 0;
  color: #111;
  z-index: 2;
}}
.pinyin-area .line {{
  position: absolute;
  left: 0; right: 0;
  height: 1.2px;
}}
.pinyin-area .line1 {{ top: 0;          background: #1a1a1a; }}
.pinyin-area .line2 {{ top: 33.33%;     background: #c8c8c8; }}
.pinyin-area .line3 {{ top: 66.66%;     background: #1a1a1a; }}
.pinyin-area .line4 {{ top: 100%;       background: #c8c8c8; transform: translateY(-1.2px); }}
.word-box {{
  display: flex;
  align-items: center;
  justify-content: center;
}}
.tianzi {{
  width: {grid_size}px;
  height: {grid_size}px;
  position: relative;
  border: 2.2px solid #1a1a1a;
  background: #fff;
  margin-left: -2.2px;
}}
.tianzi:first-child {{
  margin-left: 0;
}}
.tianzi::before {{
  content: '';
  position: absolute;
  left: 50%;
  top: 0; bottom: 0;
  width: 1px;
  background: #b0b0b0;
  transform: translateX(-50%);
}}
.tianzi::after {{
  content: '';
  position: absolute;
  top: 50%;
  left: 0; right: 0;
  height: 1px;
  background: #b0b0b0;
  transform: translateY(-50%);
}}
.tianzi .diag1, .tianzi .diag2 {{
  position: absolute;
  width: 100%;
  height: 100%;
  pointer-events: none;
}}
.tianzi .diag1 {{
  background: linear-gradient(to top right, transparent calc(50% - 0.5px), #d8d8d8 calc(50% - 0.5px), #d8d8d8 calc(50% + 0.5px), transparent calc(50% + 0.5px));
}}
.tianzi .diag2 {{
  background: linear-gradient(to top left, transparent calc(50% - 0.5px), #d8d8d8 calc(50% - 0.5px), #d8d8d8 calc(50% + 0.5px), transparent calc(50% + 0.5px));
}}
.char {{
  font-family: "STKaiti", "KaiTi", "楷体", "BiauKai", "STSong", "SimSun", serif;
  font-size: {font_size}px;
  z-index: 2;
  line-height: 1;
  color: #111;
  font-weight: 600;
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -56%);
}}
.source-note {{
  margin-top: 24px;
  padding-top: 8px;
  border-top: 1px solid #ddd;
  font-size: 12px;
  color: #666;
}}
</style>
</head>
<body>
<h1 class="title">{full_title}{volume_badge} · {sheet_label}</h1>
<div class="meta">
  <div>姓名：<span></span></div>
  <div>日期：<span></span></div>
  <div>用时：<span></span></div>
</div>
{body}
{source_note}
</body>
</html>
"""


def e(value):
    return html.escape(str(value), quote=True)


def item_text(item):
    return str(item.get("text") or item.get("word") or item.get("char") or "")


def item_pinyin(item):
    return str(item.get("pinyin") or item.get("reading") or "")


def normalize_items(raw_items):
    items = []
    for raw in raw_items:
        if isinstance(raw, str):
            items.append({"text": raw})
            continue
        if not isinstance(raw, dict):
            raise ValueError(f"不支持的数据项: {raw!r}")
        text = item_text(raw)
        if not text:
            raise ValueError(f"数据项缺少 char/text/word: {raw!r}")
        normalized = {"text": text, "pinyin": item_pinyin(raw)}
        if raw.get("source"):
            normalized["source"] = str(raw["source"])
        items.append(normalized)
    return items


def lesson_items(lesson):
    raw_items = lesson.get("items")
    if raw_items is None:
        raw_items = lesson.get("chars", [])
    return normalize_items(raw_items)


def render_tianzi(ch, hide_text=False):
    char_html = "" if hide_text else f'<span class="char">{e(ch)}</span>'
    return f"""
      <div class="tianzi">
        <div class="diag1"></div>
        <div class="diag2"></div>
        {char_html}
      </div>
    """


def render_cell(item, args):
    text = item_text(item)
    pinyin = item_pinyin(item)
    text_len = max(1, len(text))
    span = min(args.columns, max(1, text_len))
    pinyin_width = max(1, round(text_len * args.grid_size * args.line_width / 100))
    word_class = " word" if text_len > 1 else ""
    pinyin_html = f'<div class="pinyin-text">{e(pinyin)}</div>' if args.show_pinyin and pinyin else ""
    tianzi_html = "".join(render_tianzi(ch, args.hide_text) for ch in text)
    return f"""
    <div class="cell{word_class}" style="--span: {span}; --pinyin-width: {pinyin_width}px;">
      <div class="pinyin-area">
        {pinyin_html}
        <div class="line line1"></div>
        <div class="line line2"></div>
        <div class="line line3"></div>
        <div class="line line4"></div>
      </div>
      <div class="word-box">{tianzi_html}</div>
    </div>
    """


def render_lesson(lesson_name, items, args):
    cells = "".join(render_cell(item, args) for item in items)
    return f"""
    <h3 class="lesson-title">{e(lesson_name)}<span class="count-tip">({len(items)} 项)</span></h3>
    <div class="grid">{cells}</div>
    """


def render_unit(unit_name, lessons, args):
    lesson_html = []
    total = 0
    for lesson in lessons:
        items = lesson_items(lesson)
        total += len(items)
        lesson_html.append(render_lesson(lesson.get("name", "未命名课文"), items, args))
    return f'<div class="unit"><h2 class="unit-title">{e(unit_name)} · 共 {total} 项</h2>{"".join(lesson_html)}</div>'


def render_volume(volume_data, args):
    return "".join(
        render_unit(unit.get("name", "未命名单元"), unit.get("lessons", []), args)
        for unit in volume_data["units"]
    )


def browser_candidates():
    env_browser = os.environ.get("PINYIN_ZICE_BROWSER")
    if env_browser:
        yield env_browser

    system = platform.system()
    if system == "Darwin":
        yield "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        yield "/Applications/Chromium.app/Contents/MacOS/Chromium"
        yield "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"
    elif system == "Windows":
        program_files = [os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)")]
        local_app_data = os.environ.get("LOCALAPPDATA")
        for base in filter(None, program_files):
            yield str(Path(base) / "Google/Chrome/Application/chrome.exe")
            yield str(Path(base) / "Microsoft/Edge/Application/msedge.exe")
        if local_app_data:
            yield str(Path(local_app_data) / "Google/Chrome/Application/chrome.exe")

    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            yield found


def find_browser(explicit_browser=None):
    candidates = [explicit_browser] if explicit_browser else []
    candidates.extend(browser_candidates())
    seen = set()
    for candidate in candidates:
        if not candidate or candidate in seen:
            continue
        seen.add(candidate)
        if Path(candidate).exists() or shutil.which(candidate):
            return candidate
    return None


def html_to_pdf(html_path, pdf_path, browser):
    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        f"--print-to-pdf={pdf_path}",
        "--no-pdf-header-footer",
        f"file://{html_path}",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "浏览器转 PDF 失败")
    return pdf_path


def safe_filename(value):
    safe = "".join(c for c in value if c.isalnum() or "\u4e00" <= c <= "\u9fff")
    return safe or "字词读音练习卷"


def source_note(data):
    source = data.get("source") or data.get("source_note")
    if not source:
        return ""
    return f'<div class="source-note">数据来源：{e(source)}。请按实际教材版本核对。</div>'


def css_url_for_path(path):
    return Path(path).resolve().as_uri().replace("'", "%27")


def pinyin_font_face(font_file):
    if not font_file:
        return ""
    return (
        "@font-face {\n"
        "  font-family: 'WorksheetPinyin';\n"
        f"  src: url('{css_url_for_path(font_file)}');\n"
        "  font-weight: normal;\n"
        "  font-style: normal;\n"
        "}\n"
    )


def pinyin_font_family(args):
    family = args.pinyin_font_family.strip() if args.pinyin_font_family else DEFAULT_PINYIN_FONT_FAMILY
    if args.pinyin_font_file:
        family = f'"WorksheetPinyin", {family}'
    return family


def grade_number(data):
    text = f"{data.get('grade', '')} {data.get('title', '')}"
    chinese_digits = {
        "一": 1,
        "二": 2,
        "三": 3,
        "四": 4,
        "五": 5,
        "六": 6,
    }
    for char, number in chinese_digits.items():
        if f"{char}年级" in text:
            return number
    for number in range(1, 7):
        if f"{number}年级" in text or f"{number} 年级" in text:
            return number
    return None


def choose_layout(data, layout):
    if layout != "auto":
        return layout
    grade = grade_number(data)
    if grade in (1, 2):
        return "lower"
    if grade in (3, 4):
        return "middle"
    if grade in (5, 6):
        return "upper"
    return "lower"


def apply_layout_defaults(args, data):
    args.layout_key = choose_layout(data, args.layout)
    preset = LAYOUT_PRESETS[args.layout_key]
    for name in ("columns", "grid_size", "font_size", "pinyin_height", "pinyin_font_size", "row_gap"):
        if getattr(args, name) is None:
            setattr(args, name, preset[name])


def generate_one_volume(volume_data, args, output_dir, data):
    volume_label = volume_data.get("volume", "")
    base_title = data.get("title", "字词读音练习卷")
    full_title = f"{base_title}{('·' + volume_label) if volume_label else ''}"
    sheet_label = "答案版" if args.show_pinyin else "练习版"
    if args.hide_text:
        sheet_label = "看拼音写词语"
    volume_badge = f'<span class="volume-badge">{e(volume_label)}</span>' if volume_label else ""

    html_text = HTML_TEMPLATE.format(
        full_title=e(base_title),
        volume_badge=volume_badge,
        sheet_label=sheet_label,
        body=render_volume(volume_data, args),
        source_note=source_note(data),
        pinyin_font_face=pinyin_font_face(args.pinyin_font_file),
        pinyin_font_family=pinyin_font_family(args),
        pinyin_font_size=args.pinyin_font_size,
        columns=args.columns,
        grid_size=args.grid_size,
        font_size=args.font_size,
        pinyin_height=args.pinyin_height,
        line_width=args.line_width,
        row_gap=args.row_gap,
    )

    suffix = "答案版" if args.show_pinyin else "练习版"
    if args.hide_text:
        suffix = "看拼音写词语"
    safe_title = safe_filename(full_title + suffix)
    html_path = output_dir / f"{safe_title}.html"
    pdf_path = output_dir / f"{safe_title}.pdf"

    html_path.write_text(html_text, encoding="utf-8")
    return html_path, pdf_path


def load_data(path):
    if not path.exists():
        raise FileNotFoundError(f"数据文件不存在: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON 格式错误: {exc}") from exc

    if "volumes" not in data:
        data["volumes"] = [{"volume": data.get("volume", ""), "units": data.get("units", [])}]
    if not data["volumes"]:
        raise ValueError("数据文件没有 volumes 或 units")
    for volume in data["volumes"]:
        if "units" not in volume:
            raise ValueError(f"册数据缺少 units: {volume.get('volume', '')}")
    return data


def iter_items(volumes):
    for volume in volumes:
        for unit in volume.get("units", []):
            for lesson in unit.get("lessons", []):
                for item in lesson_items(lesson):
                    yield item


def main():
    parser = argparse.ArgumentParser(
        description="生成小学语文字词读音练习卷(四线格 + 米字格/词语格)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
例子:
  python3 generate.py
  python3 generate.py --data data/yinianji_shizi.json --volume 上册
  python3 generate.py --data data/words.sample.json --show-pinyin
  python3 generate.py --data data/words.sample.json --show-pinyin --hide-text
  python3 generate.py --data data/words.sample.json --show-pinyin --pinyin-font-family '"Pinyinia_a", "Kaiti SC", sans-serif'
  python3 generate.py --columns 5 --grid-size 70
        """,
    )
    parser.add_argument("--data", default=DEFAULT_DATA, help=f"数据文件(默认: {DEFAULT_DATA})")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help=f"输出目录(默认: {DEFAULT_OUTPUT})")
    parser.add_argument("--layout", choices=("auto", "lower", "middle", "upper"), default="auto", help="版式预设: auto 根据年级选择; lower 一二年级; middle 三四年级; upper 五六年级")
    parser.add_argument("--columns", type=int, default=None, help="每行格子数(默认: 按年级自动)")
    parser.add_argument("--grid-size", type=int, default=None, help="单字格边长 px(默认: 按年级自动)")
    parser.add_argument("--font-size", type=int, default=None, help="字词字号 px(默认: 按年级自动)")
    parser.add_argument("--pinyin-height", type=int, default=None, help="拼音格高度 px(默认: 按年级自动)")
    parser.add_argument("--pinyin-font-size", type=int, default=None, help="拼音字号 px(默认: 按年级自动)")
    parser.add_argument("--row-gap", type=int, default=None, help="字词项目行距 px(默认: 按年级自动)")
    parser.add_argument("--pinyin-font-family", default=DEFAULT_PINYIN_FONT_FAMILY, help="拼音 CSS 字体栈")
    parser.add_argument("--pinyin-font-file", default=None, help="本地拼音字体文件路径, 如 .ttf/.otf/.woff2")
    parser.add_argument("--line-width", type=int, default=DEFAULT_LINE_WIDTH, help=f"拼音线宽占单元宽度百分比(默认: {DEFAULT_LINE_WIDTH})")
    parser.add_argument("--volume", default=None, help='只出指定册,如 "上册"/"下册"')
    parser.add_argument("--show-pinyin", action="store_true", help="生成答案版: 在四线格中显示拼音")
    parser.add_argument("--hide-text", action="store_true", help="隐藏字词, 生成看拼音写字词练习")
    parser.add_argument("--browser", default=None, help="指定 Chrome/Chromium/Edge 可执行文件路径")
    parser.add_argument("--html-only", action="store_true", help="只生成 HTML, 不尝试生成 PDF")
    args = parser.parse_args()

    if args.hide_text and not args.show_pinyin:
        args.show_pinyin = True

    script_dir = Path(__file__).resolve().parent
    data_path = Path(args.data) if Path(args.data).is_absolute() else script_dir / args.data
    output_dir = Path(args.output) if Path(args.output).is_absolute() else script_dir / args.output
    if args.pinyin_font_file:
        font_path = Path(args.pinyin_font_file)
        if not font_path.is_absolute():
            font_path = script_dir / font_path
        if not font_path.exists():
            raise SystemExit(f"❌ 拼音字体文件不存在: {font_path}")
        args.pinyin_font_file = str(font_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        data = load_data(data_path)
        apply_layout_defaults(args, data)
        volumes = data["volumes"]
        if args.volume:
            volumes = [v for v in volumes if v.get("volume") == args.volume]
            if not volumes:
                options = [v.get("volume", "?") for v in data.get("volumes", [])]
                raise ValueError(f"没找到匹配的册: {args.volume}; 可选: {options}")

        items = list(iter_items(volumes))
    except (FileNotFoundError, ValueError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if args.columns < 1:
        raise SystemExit("❌ --columns 必须大于 0")
    if args.grid_size < 1:
        raise SystemExit("❌ --grid-size 必须大于 0")
    if args.font_size < 1:
        raise SystemExit("❌ --font-size 必须大于 0")
    if args.pinyin_height < 1:
        raise SystemExit("❌ --pinyin-height 必须大于 0")
    if args.pinyin_font_size < 1:
        raise SystemExit("❌ --pinyin-font-size 必须大于 0")
    if args.row_gap < 0:
        raise SystemExit("❌ --row-gap 不能小于 0")

    unique = {item_text(item) for item in items}
    repeated = len(items) - len(unique)
    browser = None if args.html_only else find_browser(args.browser)

    print(f"📖 {data.get('title', '字词读音练习卷')}")
    print(f"   册数: {len(volumes)} ({', '.join(v.get('volume', '?') for v in volumes)})")
    print(f"   项目: {len(unique)} 个不同字词 / {len(items)} 总格(含 {repeated} 个重复读音项)")
    preset_label = LAYOUT_PRESETS[args.layout_key]["label"]
    print(f"   版式: {preset_label}({args.layout_key}) · {args.columns} 列 · 单字格 {args.grid_size}px · 字号 {args.font_size}px · 行距 {args.row_gap}px")
    if args.show_pinyin:
        print(f"   拼音字体: {pinyin_font_family(args)}")
    if args.html_only:
        print("   输出: HTML")
    elif browser:
        print(f"   PDF 浏览器: {browser}")
    else:
        print("   PDF 浏览器: 未找到, 将只生成 HTML")
    print()

    for volume in volumes:
        html_path, pdf_path = generate_one_volume(volume, args, output_dir, data)
        volume_items = list(iter_items([volume]))
        print(f"   ✅ [{volume.get('volume', '') or '单册'}] HTML: {html_path}")
        if browser and not args.html_only:
            try:
                html_to_pdf(str(html_path.absolute()), str(pdf_path.absolute()), browser)
                print(f"      PDF: {pdf_path} ({pdf_path.stat().st_size / 1024:.0f} KB)")
            except RuntimeError as exc:
                print(f"      ⚠️ PDF 生成失败: {exc}")
        print(f"      {len({item_text(i) for i in volume_items})} 个不同字词 / {len(volume_items)} 项")

    print(f"\n📂 输出目录: {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
