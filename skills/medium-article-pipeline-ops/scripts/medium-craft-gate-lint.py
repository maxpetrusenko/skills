#!/usr/bin/env python3
"""Craft-gate lint for Max's 11/10 Medium article files.

Usage: python3 medium-craft-gate-lint.py <article-vN.md>

Thresholds follow FRAMEWORK.md + the medium-writing craft gates as applied to
recent 11/10 revisions (phone-dreams v14 precedent). Prints PASS/WARN-style
counts so the Opus rating prompt can cite exact numbers. Stdlib only.
"""
import re
import sys

NEG = re.compile(
    r"\b(not|no|never|can't|cannot|doesn't|isn't|aren't|wasn't|weren't|don't|didn't|won't|wouldn't|nothing|nobody|none|no one|without|nowhere|neither|nor)\b",
    re.I,
)
PIVOTS = re.compile(
    r"\b(That is|This is|This is why|The point is|The real question|The real work|The real engine|The real primitive)\b",
    re.I,
)


def main(path: str) -> None:
    text = open(path, encoding="utf-8").read()
    body = text.split("## Sources")[0]
    lines = [l for l in body.split("\n") if not l.startswith(("#", "*", "![", ">"))]
    body_text = " ".join(lines)
    words = body_text.split()
    sents = [s for s in re.split(r"(?<=[.!?])\s+", body_text) if s.strip()]
    short8 = [s for s in sents if len(s.split()) <= 8]
    run = best = 0
    for s in sents:
        run = run + 1 if len(s.split()) <= 10 else 0
        best = max(best, run)
    cascades = [s for s in sents if s.count(",") >= 4]
    negs = [w.lower() for w in words if NEG.match(w)]
    nxy = len(re.findall(r"not [^.!?]{3,60}\.\s+It (?:is|was|means)[^.!?]*\.", body_text, re.I))
    pivots = PIVOTS.findall(body_text)
    quotes = body.count("> ")

    print(f"body words: {len(words)} (excl title/subtitle/images/sources)")
    ratio = len(short8) / max(len(sents), 1)
    print(f"sentences: {len(sents)} | <=8w: {len(short8)} ({ratio*100:.1f}%) | max consec <=10w: {best}")
    print(f"em-dashes: {text.count(chr(0x2014))}")
    print(f"negation markers: {len(negs)} -> {negs}")
    print(f"'It is not that... It is that': {nxy}")
    print(f"glue pivots: {len(pivots)} -> {pivots}")
    print(f"comma cascades (4+ commas): {len(cascades)}")
    print(f"blockquote lines: {quotes}")

    flags = []
    if ratio > 0.10:
        flags.append("short-sentence ratio > 10%")
    if best >= 3:
        flags.append("3 consecutive <=10-word sentences")
    if text.count(chr(0x2014)):
        flags.append("em-dashes present")
    if nxy:
        flags.append(f"not-X-it-is-Y present {nxy}/{nxy} (zero tolerance)")
    if len(pivots) > 6:
        flags.append("glue pivots > 6")
    if cascades:
        flags.append("comma cascades present")
    print("FLAGS:", flags if flags else "none")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
