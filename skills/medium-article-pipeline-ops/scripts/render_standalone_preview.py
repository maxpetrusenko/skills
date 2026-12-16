#!/usr/bin/env python3
"""Render a gated Medium article markdown into a standalone, viewable HTML preview.

For a NON-package gated draft (temp workspace, no hosted/deployed URL), this gives Max a
file he can open: the hero + TLDR blockquote + body + Sources + About-the-author render
in one self-contained page. The hero is referenced RELATIVELY (preview.html must sit next
to the hero asset) so the image loads from the same dir.

Usage:
    python3 render_standalone_preview.py <article.md> [--out preview.html]

Writes: <out> next to the input by default. Prints a health-check table (PASS/FAIL per
required structure element) — update the check literals when the article changes (they
go stale if the TLDR text or a citation is edited).

Stdlib only. Note: this is a VIEWABLE artifact, NOT a deploy. For a real hosted preview,
wire the pipeline package + Cloudflare deploy separately.
"""
import argparse
import html
import pathlib
import re
import sys


def esc(s: str) -> str:
    return html.escape(s)


def inline(t: str) -> str:
    # markdown inline links -> <a>, bold -> <strong>
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return t


def parse(md: str):
    lines = md.splitlines()
    title = sub = tldr = None
    paras, sources, author_lines = [], [], []
    in_src = in_author = False
    for l in lines:
        s = l.strip()
        if not s:
            continue
        if title is None and s.startswith("## "):
            title = s[3:].strip()
            continue
        if sub is None and s.startswith("### "):
            sub = s[3:].strip()
            continue
        if s.startswith(">"):
            tldr = s.lstrip("> ").strip()
            continue
        if s.startswith("!["):
            continue
        if re.match(r"^## Sources", s):
            in_src = True
            in_author = False
            continue
        if re.match(r"^## About the author", s):
            in_author = True
            in_src = False
            continue
        if in_src:
            if s.startswith("- "):
                sources.append(s[2:].strip())
            continue
        if in_author:
            author_lines.append(s)
            continue
        paras.append(s)
    return title, sub, tldr, paras, sources, author_lines


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("article", help="path to the article markdown")
    ap.add_argument("--out", default=None, help="output html path (default: preview.html next to input)")
    a = ap.parse_args()

    src = pathlib.Path(a.article)
    if not src.is_file():
        print(f"FAIL: article not found: {a.article}")
        return 1
    md = src.read_text()
    out = pathlib.Path(a.out) if a.out else src.parent / "preview.html"

    title, sub, tldr, paras, sources, author_lines = parse(md)
    if not title:
        print("FAIL: no H1 title found")
        return 1

    body = "<p>" + "</p>\n<p>".join(inline(esc(p)) for p in paras) + "</p>"
    src_html = ""
    if sources:
        items = "".join(f"<li>{inline(esc(x))}</li>" for x in sources)
        src_html = f'<div class="src"><h2>Sources</h2><ul>{items}</ul></div>'
    author_html = ""
    if author_lines:
        author_html = (
            '<div class="author"><h2>About the author</h2><p>'
            + " ".join(inline(esc(a)) for a in author_lines)
            + "</p></div>"
        )

    html_doc = f"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;background:#f7f7f7;color:#242424;line-height:1.7}}
.wrap{{max-width:680px;margin:0 auto;padding:40px 20px;background:#fff}}
h1{{font-size:2.2em;font-weight:800;line-height:1.15;margin:0 0 8px}}
.sub{{font-style:italic;color:#666;font-size:1.1em;margin:0 0 28px}}
img.hero{{width:100%;border-radius:8px;margin:8px 0 20px;display:block}}
.tldr{{border-left:4px solid #242424;padding:14px 18px;font-size:1.05em;font-weight:500;background:#fafafa;margin:0 0 28px}}
p{{font-size:1.15em;margin:0 0 22px}}
a{{color:#1a0dab}}
h2{{font-size:1.1em;margin:0 0 10px}}
.src,.author{{margin-top:36px;padding-top:20px;border-top:1px solid #eee;font-size:.95em;color:#555}}
.src ul{{padding-left:20px}}
.author p{{font-size:.95em;color:#333;margin:0}}
.author a{{color:#242424}}
</style></head><body><div class="wrap">
<h1>{esc(title)}</h1>
<div class="sub">{esc(sub)}</div>
<img class="hero" src="hero.jpg" alt="article hero">
<div class="tldr">{esc(tldr)}</div>
{body}
{src_html}
{author_html}
</div></body></html>"""
    out.write_text(html_doc)

    # Health-check literals — UPDATE these when the article text changes (TLDR/citations).
    # The hero src is hardcoded to hero.jpg; override if your hero has a different name.
    checks = {
        "h1": title in html_doc,
        "tldr": bool(tldr) and tldr[:40] in html_doc,
        "about_head": "About the author" in html_doc,
        "bio_med": "medium.com/@max.petrusenko" in html_doc,
        "bio_x": "x.com/petrusenko_max" in html_doc,
        "bio_li": "linkedin.com/in/max-petrusenko" in html_doc,
    }
    # Count inline citation links in the body (>=3 required by the structure gate)
    link_count = sum(1 for p in paras for _ in re.findall(r"\[[^\]]+\]\(https?://[^)]+\)", p))
    checks["inline_citations_ge3"] = link_count >= 3

    ok = all(checks.values())
    print(f"{'PASS' if ok else 'FAIL'} — bytes {len(html_doc)} | inline links {link_count}")
    for k, v in checks.items():
        print(f"  {k}: {'OK' if v else 'MISSING'}")
    print("preview:", out.resolve())
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
