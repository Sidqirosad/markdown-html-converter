#!/usr/bin/env python3
"""Convert a practical subset of Markdown to standalone HTML."""

import argparse
import html
import re
from pathlib import Path


def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', text)
    return text


def convert(markdown: str, title: str) -> str:
    blocks = []
    lines = markdown.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if not line.strip():
            index += 1
            continue
        if line.startswith("```"):
            code = []
            index += 1
            while index < len(lines) and not lines[index].startswith("```"):
                code.append(lines[index])
                index += 1
            blocks.append(f"<pre><code>{html.escape(chr(10).join(code))}</code></pre>")
            index += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            blocks.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            index += 1
            continue
        if re.match(r"^\s*[-*]\s+", line):
            items = []
            while index < len(lines) and re.match(r"^\s*[-*]\s+", lines[index]):
                item = re.sub(r"^\s*[-*]\s+", "", lines[index])
                items.append(f"<li>{inline(item)}</li>")
                index += 1
            blocks.append("<ul>" + "".join(items) + "</ul>")
            continue
        paragraph = [line]
        index += 1
        while index < len(lines) and lines[index].strip() and not re.match(r"^(#{1,6}\s|```|\s*[-*]\s+)", lines[index]):
            paragraph.append(lines[index].strip())
            index += 1
        blocks.append(f"<p>{inline(' '.join(paragraph))}</p>")

    body = "\n".join(blocks)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;line-height:1.6}}code{{background:#f0f0f0;padding:2px 5px;border-radius:4px}}pre{{background:#111;color:#f5f5f5;padding:16px;overflow:auto;border-radius:8px}}pre code{{background:none;padding:0}}</style>
</head>
<body>
{body}
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert Markdown to a standalone HTML file.")
    parser.add_argument("input", help="Markdown file to convert.")
    parser.add_argument("-o", "--output", help="Output HTML file (default: input name with .html).")
    parser.add_argument("--title", default="Document", help="HTML page title.")
    args = parser.parse_args()
    source = Path(args.input)
    output = Path(args.output) if args.output else source.with_suffix(".html")
    output.write_text(convert(source.read_text(encoding="utf-8"), args.title), encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
