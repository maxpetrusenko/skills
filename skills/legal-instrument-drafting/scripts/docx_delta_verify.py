#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify that EDITED.docx is SOURCE.docx with substitutions and nothing else.

Usage:
    python3 docx_delta_verify.py SOURCE.docx EDITED.docx \
        [--must-contain STR]... [--must-not-contain STR]...

Checks:
  1. every package part except word/document.xml and the doc-props is byte-identical
     (layout, fonts, numbering, theme and spacing live in those parts)
  2. paragraph-count parity and per-paragraph non-text XML parity
  3. prints every paragraph whose text changed, before -> after
  4. optional string scans over the full extracted text
  5. tell-tales of a rebuilt / hand-rolled file: literal markup inside runs,
     style parts missing from the package

Exits non-zero if any check fails. Stdlib only, no python-docx needed.
"""
import argparse
import hashlib
import re
import sys
import zipfile

LAYOUT_PARTS = [
    "word/styles.xml",
    "word/stylesWithEffects.xml",
    "word/fontTable.xml",
    "word/numbering.xml",
    "word/settings.xml",
    "word/webSettings.xml",
    "word/theme/theme1.xml",
    "docProps/thumbnail.jpeg",
]
# parts that are allowed to differ after a text substitution
EXPECTED_TO_CHANGE = {"word/document.xml", "docProps/core.xml", "docProps/app.xml"}

ENTITIES = [("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&")]


def unescape(s):
    for a, b in ENTITIES:
        s = s.replace(a, b)
    return s


def read_parts(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def paragraphs(xml):
    return re.findall(r"<w:p[ >].*?</w:p>|<w:p/>", xml, re.S)


def para_text(p):
    return unescape("".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, re.S)))


def para_nontext(p):
    return re.sub(r"<w:t[^>]*>.*?</w:t>", "", p, flags=re.S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("edited")
    ap.add_argument("--must-contain", action="append", default=[])
    ap.add_argument("--must-not-contain", action="append", default=[])
    a = ap.parse_args()

    sp = read_parts(a.source)
    ep = read_parts(a.edited)
    failures = []

    print("package parts: source %d, edited %d" % (len(sp), len(ep)))
    missing = [p for p in LAYOUT_PARTS if p in sp and p not in ep]
    if missing:
        print("  MISSING in edited -> not derived from the source:", missing)
        failures.append("style parts missing")

    print("\nlayout parts:")
    for p in sorted(set(sp) & set(ep)):
        if p in EXPECTED_TO_CHANGE:
            continue
        same = hashlib.sha256(sp[p]).hexdigest() == hashlib.sha256(ep[p]).hexdigest()
        print("  %s %s" % ("same" if same else "DIFF", p))
        if not same:
            failures.append("part changed: %s" % p)
    for p in sorted(set(sp) - set(ep)):
        print("  LOST %s" % p)
        failures.append("part lost: %s" % p)

    sx = sp.get("word/document.xml", b"").decode("utf-8", "replace")
    ex = ep.get("word/document.xml", b"").decode("utf-8", "replace")
    ps, pe = paragraphs(sx), paragraphs(ex)
    print("\nparagraphs: source %d, edited %d" % (len(ps), len(pe)))
    if len(ps) != len(pe):
        failures.append("paragraph count changed")

    ts = [para_text(p) for p in ps]
    te = [para_text(p) for p in pe]

    for i, (t, p) in enumerate(zip(te, pe)):
        if "<w:t" in t or 'xml:space="preserve">' in t:
            print("  mangled run text at paragraph %d (literal markup escaped into the text)" % i)
            failures.append("literal markup in run text")
            break

    shifted = []
    for i, (x, y) in enumerate(zip(ps, pe)):
        if para_nontext(x) != para_nontext(y):
            shifted.append(i)
    print("paragraphs whose non-text XML differs: %s" % (shifted if shifted else "none (formatting untouched)"))
    if shifted:
        failures.append("formatting changed in paragraphs %s" % shifted)

    print("\nchanged paragraphs:")
    changed = 0
    for i, (x, y) in enumerate(zip(ts, te)):
        if x != y:
            changed += 1
            print("  P%03d before: %s" % (i, x[:160]))
            print("        after : %s" % y[:160])
    print("  total: %d of %d" % (changed, min(len(ts), len(te))))

    whole = "\n".join(te)
    if a.must_not_contain:
        print("\nmust NOT remain:")
        for s in a.must_not_contain:
            hit = s in whole
            print("  %-24s %s" % (s, "STILL PRESENT" if hit else "absent"))
            if hit:
                failures.append("forbidden string present: %s" % s)
    if a.must_contain:
        print("\nmust be present:")
        for s in a.must_contain:
            hit = s in whole
            print("  %-24s %s" % (s, "ok" if hit else "MISSING"))
            if not hit:
                failures.append("required string missing: %s" % s)

    if failures:
        print("\nFAIL: " + "; ".join(failures))
        return 1
    print("\nOK: %s is %s with %d paragraph(s) substituted, layout parts identical"
          % (a.edited, a.source, changed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
