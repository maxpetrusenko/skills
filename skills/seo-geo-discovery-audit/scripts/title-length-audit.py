#!/usr/bin/env python3
"""Flag <title> / meta-description lengths that will truncate in the SERP.

Read-only. Point it at a built site dir, an `out/`, or any dir of .html files. Per page it
reports the title, its character count, an estimated rendered pixel width, and whether it
exceeds the roughly-580px desktop title cut. Meta descriptions are checked against the
~155-160 char budget.

Pixel width is an ESTIMATE from a per-character advance-width table approximating Google's
desktop title font at ~20px. Treat it as a triage signal, not a measurement: it is accurate
enough to catch a title that is obviously over, and not a substitute for looking at a SERP
preview tool. It is deliberately dependency-free so it runs anywhere.

Usage:
    python3 title-length-audit.py site/
    python3 title-length-audit.py site/ --max-px 580 --max-desc 160
    python3 title-length-audit.py site/ --json

Exit codes: 0 clean, 1 findings, 2 could not run.
"""

import argparse
import html
import json
import re
import sys
from pathlib import Path

# Advance widths in px, approximating a 20px Arial/Roboto-ish SERP title font.
WIDTHS = {
    "i": 5, "l": 5, "j": 5, "t": 6, "f": 6, "r": 7, "I": 6,
    "m": 17, "w": 15, "M": 17, "W": 19,
    " ": 5.5, ".": 5, ",": 5, "'": 4, ":": 5, ";": 5, "!": 5,
    "|": 5, "-": 6, "(": 6, ")": 6, "[": 6, "]": 6, "/": 6,
}
DIGIT = 11
UPPER = 13
LOWER = 10
OTHER = 10


def px(text: str) -> float:
    total = 0.0
    for ch in text:
        if ch in WIDTHS:
            total += WIDTHS[ch]
        elif ch.isdigit():
            total += DIGIT
        elif ch.isupper():
            total += UPPER
        elif ch.islower():
            total += LOWER
        else:
            total += OTHER
    return total


def extract_title(doc: str):
    m = re.search(r"<title[^>]*>(.*?)</title>", doc, re.S | re.I)
    return html.unescape(m.group(1).strip()) if m else None


def extract_desc(doc: str):
    m = re.search(
        r'<meta[^>]+name=["\']description["\'][^>]*content=["\'](.*?)["\']', doc, re.S | re.I
    ) or re.search(
        r'<meta[^>]+content=["\'](.*?)["\'][^>]*name=["\']description["\']', doc, re.S | re.I
    )
    return html.unescape(m.group(1).strip()) if m else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="dir containing .html files (a built site / out/ / dist/)")
    ap.add_argument("--max-px", type=float, default=580.0)
    ap.add_argument("--max-desc", type=int, default=160)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.root)
    if not root.exists():
        print(f"error: {root} does not exist", file=sys.stderr)
        return 2

    pages = sorted(p for p in root.rglob("*.html") if p.is_file())
    if not pages:
        print(f"error: no .html files under {root}", file=sys.stderr)
        return 2

    findings = []
    for path in pages:
        try:
            doc = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            print(f"error: cannot read {path}: {exc}", file=sys.stderr)
            return 2
        title = extract_title(doc)
        desc = extract_desc(doc)
        est = px(title) if title else 0.0
        findings.append(
            {
                "file": str(path.relative_to(root)),
                "title": title,
                "title_chars": len(title) if title else 0,
                "title_px": round(est, 0),
                "title_over": bool(title) and est > args.max_px,
                "missing_title": title is None,
                "desc_chars": len(desc) if desc else 0,
                "desc_over": bool(desc) and len(desc) > args.max_desc,
                "missing_desc": desc is None,
            }
        )

    flagged = [f for f in findings if f["title_over"] or f["desc_over"] or f["missing_title"]]

    if args.json:
        print(json.dumps({"checked": len(findings), "flagged": flagged}, indent=2))
    else:
        print(
            f"checked {len(findings)} pages | title cut ~{args.max_px:.0f}px | "
            f"desc budget {args.max_desc} chars"
        )
        for f in findings:
            mark = "OVER" if f["title_over"] else "    "
            print(f"  {mark} {f['title_px']:>5.0f}px  {f['title_chars']:>3}ch  {f['file']}")
            print(f"        {f['title'] or '(no title tag)'}")
            if f["desc_over"] or f["missing_desc"]:
                state = "over" if f["desc_over"] else "missing"
                print(f"        desc: {f['desc_chars']}ch ({state})")
        print(f"\nflagged: {len(flagged)} of {len(findings)}")

    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
