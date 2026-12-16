#!/usr/bin/env python3
"""Regression guard for the Medium preview exporter's list rendering.

History: the exporter once emitted a FLAT bullet list as a NESTED <ul> per item
('<ul><li>a</li><ul><li>b</li>...'), with the outer <ul> never closed. Each level's
padding-left compounded and every bullet rendered stair-stepped / tabbed. It also
had no ordered-list branch, so `1. 2. 3.` lines rendered as literal paragraph text.
The source markdown was correct both times; the EXPORT was broken. This guard blocks
that whole family so a bad export cannot ship as "clean".

Usage: python3 preview-list-guard.py <preview.html> [article.md]

Exit 0 = PASS (lists balanced, flat, no per-item nesting; bullets match the md).
Exit 1 = FAIL, every defect listed. Stdlib only.
"""
import re
import sys
import os


def main(preview: str, md: str | None = None) -> int:
    html = open(preview, encoding="utf-8").read()
    fails = []

    # 1. Balance — every opened list is closed.
    for tag in ("ul", "ol"):
        o, c = html.count(f"<{tag}>"), html.count(f"</{tag}>")
        if o != c:
            fails.append(f"<{tag}> imbalance: {o} opens vs {c} closes")

    # 2. The exact nesting bug: a <ul>/<ol> opened immediately after a closed <li>.
    #    (Legitimate nesting lives INSIDE the <li>: '<li>parent<ul>...'; '<li></li><ul>'
    #    is invalid and is what stair-stepped the bullets.)
    for tag in ("ul", "ol"):
        n = html.count(f"</li><{tag}>")
        if n:
            fails.append(
                f"flat list mis-nested as per-item <{tag}>: {n} occurrence(s) of "
                f"'</li><{tag}>' — each bullet got its own wrapper, compounding indent"
            )

    # 3. Degenerate immediately-nested empty list (<ul><ul>) — same class.
    for tag in ("ul", "ol"):
        if f"<{tag}><{tag}>" in html:
            fails.append(f"empty nested list '<{tag}><{tag}>' present (flat list got nested)")

    # 4. Cross-check against the source markdown so missing bullets are caught too.
    if md and os.path.exists(md):
        text = open(md, encoding="utf-8").read()
        md_bullets = len(re.findall(r"^\s*[-*+]\s+\S", text, re.M))
        md_ord = len(re.findall(r"^\s*\d+\.\s+\S", text, re.M))
        html_li = html.count("<li>")
        html_ol_li = len(re.findall(r"<ol>.*?</ol>", html, re.S))
        # unordered targets
        if md_bullets:
            # the questions list + sources are all <li> under <ul>; any <ol> items are separate
            html_ul_li = html.count("<li>")  # rough; ol items are also <li>
            if html_li < md_bullets + md_ord:
                fails.append(
                    f"markdown has {md_bullets} bullet + {md_ord} numbered lines "
                    f"but HTML renders {html_li} <li> — bullets missing from the export"
                )
        # ordered-list branch check
        if md_ord and not re.search(r"<ol>", html, re.I):
            fails.append(
                f"markdown has {md_ord} numbered list line(s) but the export has NO <ol> — "
                "the ordered-list branch is missing (numbers render as literal paragraph text)"
            )

    if fails:
        print(f"FAIL {preview}")
        for f in fails:
            print("  -", f)
        return 1
    print(
        f"PASS {preview} — lists balanced, flat, no '</li><ul>' nesting"
        + (" ; md bullet cross-check ok" if md and os.path.exists(md) else "")
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python3 preview-list-guard.py <preview.html> [article.md]", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
