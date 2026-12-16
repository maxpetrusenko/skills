#!/usr/bin/env python3
"""Render a Medium article markdown into a clean local, Medium-style preview (file:// page).

Unlike render_standalone_preview.py, this renders the ACTUAL hero image (the formatted
hero-overlay.jpg next to the article), real <h2> headings, the blockquote as a pull-quote,
bullet lists, inline links, the read-next + CTA + About author, so Max can open a local
file:// URL and see exactly how it will look on Medium, then copy/paste.

Usage:
  python3 medium-local-preview.py <article-medium.md> [--hero hero-overlay.jpg] [--out preview.html]
"""
import argparse
import base64
import html
import pathlib
import re
import sys


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def inline(t: str) -> str:
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    return t


def img_base64(path: pathlib.Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode()
    ext = path.suffix.lower().lstrip(".")
    return f"data:image/{ext};base64,{data}"


def parse(md: str):
    title = sub = cta = None
    hero_src = None
    blocks = []  # ordered list of ('h1'|'h2'|'p'|'quote'|'img'|'list'|'sub'|'cta', payload)
    in_list = []
    for raw in md.splitlines():
        s = raw.strip()
        if not s:
            if in_list:
                blocks.append(("list", in_list)); in_list = []
            continue
        if s.startswith("!["):
            m = re.match(r"!\[[^\]]*\]\(([^)]+)\)", s)
            hero_src = m.group(1) if m else None
            continue
        if s.startswith("# "):
            title = s[2:].strip(); blocks.append(("h1", title)); continue
        if s.startswith("## "):
            if in_list: blocks.append(("list", in_list)); in_list = []
            blocks.append(("h2", s[3:].strip())); continue
        if s.startswith(">"):
            blocks.append(("quote", s.lstrip("> ").strip())); continue
        m = re.match(r"^\*(.+)\*$", s)
        if m and not s.startswith("!"):
            if sub is None:
                sub = m.group(1); blocks.append(("sub", sub))
            else:
                blocks.append(("cta", m.group(1)))
            continue
        if s.startswith("- "):
            in_list.append(s[2:].strip()); continue
        blocks.append(("p", s))
    if in_list:
        blocks.append(("list", in_list))
    return title, sub, hero_src, blocks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("article")
    ap.add_argument("--hero", default="hero-overlay.jpg", help="local hero image (default hero-overlay.jpg)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    src = pathlib.Path(a.article)
    if not src.is_file():
        print(f"FAIL: article not found: {a.article}"); return 1
    out = pathlib.Path(a.out) if a.out else src.parent / "preview.html"

    title, sub, hero_src, blocks = parse(src.read_text())

    # Pick the hero image: prefer the explicit --hero file (formatted overlay), else the markdown src.
    hero_path = None
    official = pathlib.Path(src.parent) / a.hero
    if official.is_file():
        hero_path = official
    elif hero_src and "http" not in hero_src:
        cand = pathlib.Path(src.parent) / hero_src
        if cand.is_file():
            hero_path = cand
    hero_data = img_base64(hero_path) if hero_path else None

    body_parts = []
    for kind, payload in blocks:
        if kind == "h1":
            body_parts.append(f"<h1>{esc(payload)}</h1>")
        elif kind == "h2":
            body_parts.append(f"<h2>{esc(payload)}</h2>")
        elif kind == "sub":
            body_parts.append(f'<div class="sub">{esc(payload)}</div>')
        elif kind == "quote":
            body_parts.append(f'<div class="quote">{inline(esc(payload))}</div>')
        elif kind == "p":
            body_parts.append(f"<p>{inline(esc(payload))}</p>")
        elif kind == "list":
            items = "".join(f"<li>{inline(esc(i))}</li>" for i in payload)
            body_parts.append(f"<ul>{items}</ul>")
        elif kind == "cta":
            body_parts.append(f'<p class="cta">{esc(payload)}</p>')

    hero_html = f'<img class="hero" src="{hero_data}" alt="article hero">' if hero_data else ""

    css = """
body{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;background:#f7f7f7;color:#242424;line-height:1.75}
.wrap{max-width:680px;margin:0 auto;padding:40px 22px;background:#fff}
h1{font-size:2.1em;font-weight:800;line-height:1.15;margin:0 0 10px;letter-spacing:-.01em}
.sub{font-style:italic;color:#666;font-size:1.12em;margin:0 0 26px}
img.hero{width:100%;border-radius:6px;margin:6px 0 22px;display:block}
.quote{border-left:4px solid #242424;padding:14px 18px;font-size:1.06em;font-weight:500;background:#fafafa;margin:0 0 26px}
p{font-size:1.16em;margin:0 0 24px}
h2{font-size:1.18em;margin:34px 0 12px;letter-spacing:-.01em}
ul{padding-left:22px;margin:0 0 24px}
li{font-size:1.16em;margin:0 0 8px}
a{color:#1a0dab}
.cta{font-style:italic;color:#444;font-size:1.05em;margin:28px 0 0}
.author{margin-top:40px;padding-top:22px;border-top:1px solid #eee;font-size:.95em;color:#333}
.author a{color:#242424}
"""
    doc = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{esc(title or '')}</title><style>{css}</style></head><body>"
        f"<div class='wrap'>{hero_html}{''.join(body_parts)}</div></body></html>"
    )
    out.write_text(doc)
    print(f"written: {out.resolve()}  ({len(doc)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
