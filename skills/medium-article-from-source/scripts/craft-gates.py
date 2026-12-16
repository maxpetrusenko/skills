#!/usr/bin/env python3
"""Craft-gate checker for Max's Medium pipeline (Opus rating gate preflight).

Usage:  python3 craft-gates.py article-vN.md

Checks the exact gates the external Opus rater and the export script enforce:
  0 em-dashes | zero genuine 4+ comma cascades | <10% short sentences (<=5 words)
  zero not-X-it-is-Y cadence (no approved-ending exemption) | 0 "honest" framing
  0 "Direct answer" blocks | 0 triadic anaphora runs | body < 2000 words
  2 blockquotes | no label-definition pseudo-list runs (export gate)
  no "A/The useful/simple/practical/quick test:" signposts (export gate)

Hardened against the counting false-positives discovered 2026-08-16 (sam-altman v8):
  1. The italic subtitle line under the H1 must be stripped BEFORE sentence
     splitting, or the naive splitter merges it with the first paragraph and
     reports a phantom 4+ comma cascade.
  2. "At 1 a.m. Monday," splits on the "a.m." abbreviation into a phantom
     short sentence - splitter is abbreviation-aware.
  3. Short sentences INSIDE quotation marks (dialogue) are reported in a
     separate bucket - the rater judges prose shorts, not reported speech.
Exit code 0 = all gates pass; 1 = at least one gate fails.
"""
import re
import sys


def main(path: str) -> int:
    text = open(path, encoding="utf-8").read()
    ok = True

    def check(name: str, passed: bool, detail: str = "") -> None:
        nonlocal ok
        print(f"[{'PASS' if passed else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
        if not passed:
            ok = False

    # 1. em-dashes / en-dashes
    em = text.count("\u2014") + text.count("\u2013")
    check("em-dashes = 0", em == 0, f"found {em}")

    # 2. strip italic subtitle line (first "*...*" line, usually under H1)
    body = text.split("## Sources")[0]
    body = re.sub(r"(?m)^\*[^*]+\*$", "", body)

    lines = [l for l in body.split("\n")
             if not l.startswith("#") and not l.startswith("![") and not l.startswith(">") and l.strip()]
    prose = " ".join(lines)
    prose_clean = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", prose)  # keep link labels

    # 3. abbreviation-aware sentence split
    abbrev = re.compile(r"\b(?:a\.m|p\.m|Mr|Mrs|Ms|Dr|St|vs|etc|i\.e|e\.g)\.$", re.I)
    parts = re.split(r"(?<=[.!?])\s+", prose_clean)
    sentences, carry = [], ""
    for p in parts:
        if carry:
            p = carry + " " + p
            carry = ""
        if abbrev.search(p):
            carry = p
            continue
        sentences.append(p)

    # 4. comma cascades (>=4 commas in one sentence)
    cascades = [s for s in sentences if s.count(",") >= 4]
    check("zero 4+ comma cascades", not cascades,
          "; ".join(c[:100] for c in cascades))

    # 5. short sentences: <=5 tokens, dialogue reported separately
    def tokens(s: str) -> int:
        return len(re.findall(r"[A-Za-z0-9$%'-]+", s))

    shorts = [(s, tokens(s)) for s in sentences if tokens(s) <= 5]
    prose_shorts = [s for s, _ in shorts if not s.strip().startswith(('"', "'")) and not s.strip().endswith(('"', "'"))]
    pct = 100 * len(prose_shorts) / max(len(sentences), 1)
    check("short sentences <10%", pct < 10.0,
          f"{len(prose_shorts)}/{len(sentences)} = {pct:.1f}%  |  dialogue shorts (informational): {[s for s,_ in shorts if s not in prose_shorts]}")
    for s in prose_shorts:
        print(f"    SHORT: {s}")

    # 6. not-X-it-is-Y cadence (ZERO — no ending exemption)
    hits = re.findall(r"not [^.!?]{3,60}\.\s+It (?:is|was|means)[^.!?]*\.", text, re.I)
    check("not-X-it-is-Y == 0", len(hits) == 0, f"{len(hits)} instance(s): {[h[:120] for h in hits]}")

    # 7. "honest" rhetorical framing
    check("no 'honest' framing", not re.search(r"\bhonest", text, re.I))

    # 8. Direct answer blocks
    check("no 'Direct answer' blocks", not re.search(r"Direct answer", text, re.I))

    # 9. triadic anaphora (3 consecutive sentences, same 3-word opening)
    ws = [re.findall(r"[A-Za-z]+", s) for s in sentences if s.strip()]
    triads = sum(1 for i in range(len(ws) - 2)
                 if len(ws[i]) >= 3 and len(ws[i + 1]) >= 3 and len(ws[i + 2]) >= 3
                 and ws[i][:3] == ws[i + 1][:3] == ws[i + 2][:3])
    check("no triadic anaphora runs", triads == 0, f"{triads} run(s)")

    # 10. body word count (excl. images, headings, blockquotes, URLs)
    clean = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)
    clean = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", clean)
    clean = re.sub(r"#{1,3}\s+.*", "", clean)
    clean = re.sub(r"(?m)^\s*>.*$", "", clean)
    words = len(re.findall(r"[A-Za-z0-9$%'’-]+", clean))
    check("body words < 2000", words < 2000, f"{words}")

    # 11. blockquotes (2 pull quotes expected; 3 allowed since Max's 2026-08-16
    # think-clearly v14 review directed ONE additional pull quote for the
    # platform/outside-perspective section — see medium-article-from-source SKILL)
    bq = text.count("\n> ")
    check("blockquotes in {2,3}", bq in (2, 3), f"{bq}")

    # 12. export anti-formula gate patterns
    signpost = re.search(r"^(?:A|The)\s+(?:useful|simple|practical|quick)\s+test:\s*$", text, re.I | re.M)
    check("no 'A/The useful/simple/practical/quick test:' signpost", not signpost)
    labruns = maxlab = 0
    for raw in text.split("\n"):
        line = raw.strip()
        if re.match(r"^[A-Z][A-Za-z -]{1,24}:\s+\S", line):
            labruns += 1
            maxlab = max(maxlab, labruns)
        else:
            labruns = 0
    check("no label-definition pseudo-list run (>=3)", maxlab < 3, f"max run {maxlab}")

    print(f"\nRESULT: {'ALL GATES PASS' if ok else 'GATE FAILURES - fix before rating/export'}")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
