#!/usr/bin/env python3
"""Tell-technique density counter for Max's Medium articles.

Measures the three banned rhetorical devices (Max 2026-08-17 "i dont like any
of those techniques" — see references/image-and-review-lessons-2026-08-17.md rule 0c):
  1. Corrective antithesis (not-X-it-is-Y family)
  2. Consequential pivot ("that creates a problem for X" / "which means" label-moves)
  3. Question reframe ("the more useful question is" signposts)

Target: combined density UNDER 3 per 1,000 words; best articles (Lorem Ipsum 9.6)
run ~1.4/1k with 0 corrective antitheses.

Usage:
  python3 tell-technique-counter.py <file-or-dir> [--examples] [--json]
  - file: count one markdown file
  - dir:  count every *.md file inside (recursive)
  - --examples: print a snippet of each match (noisy on big dirs)
  - --json: machine-readable output

Works on any local path. To audit the mini packages:
  ssh mini 'cat /Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/<slug>/article-medium.md' > /tmp/a.md
  python3 tell-technique-counter.py /tmp/a.md

False-positive note: plain "That is the trap." or "That is already a good story"
in natural prose is NOT a violation — the regexes below catch the formulaic
label-move patterns; judgment still required (a tell is a sentence whose only
job is to tell the reader what the insight is).
"""
import argparse, json, re, sys
from pathlib import Path

RE_NOT = re.compile(
    r"\b(not [a-z][^.!?]{0,60},|"
    r"[a-z][^.!?]{0,60}, not [a-z][^.!?]{0,40}\b|"
    r"is not [a-z][^.!?]{0,50}\. (?:it|that|the|this) (?:is|was|means)|"
    r"not (?:an?|the) [a-z]+(?:\s+[a-z]+){0,3},|"
    r"\bnot that\b|\bnot because\b.*?\b(?:but|it is|it's)\b)",
    re.I)

RE_PIVOT = re.compile(
    r"\b(the result is|that (?:is|creates|produces|means|matters|explains|"
    r"leaves|makes|gives|adds up to)|"
    r"which means|what that means|"
    r"the (?:practical|real|deeper|actual) (?:problem|stakes|cost|consequence)|"
    r"the reason (?:this|that)|that'?s why|this is why|that is why)\b",
    re.I)

RE_QUESTION = re.compile(
    r"\b(the (?:more |real |better |useful |actual |deeper |harder |right )?"
    r"question (?:is|becomes|worth asking)|"
    r"ask (?:not |yourself )?(?:what|whether)|"
    r"the (?:real|better|useful|deeper) (?:test|frame|way|lesson)|"
    r"what (?:would|happens|does|if)|the question is not|"
    r"instead of asking|rather than asking)\b",
    re.I)

HEADING_NOT = re.compile(r"^#{1,3} [^\n]*?,\s+not\b", re.I)  # headings "X is Y, not Z"


def count_file(path: Path) -> dict:
    text = path.read_text(errors="replace")
    body = text.split("## Sources")[0]  # keep parity with pre-inline era; harmless now
    n_not = len(RE_NOT.findall(body)) + len(HEADING_NOT.findall(text))
    n_pivot = len(RE_PIVOT.findall(body))
    n_question = len(RE_QUESTION.findall(body))
    words = len(body.split())
    total = n_not + n_pivot + n_question
    return {
        "file": str(path),
        "title": (re.search(r"^# (.+)$", text, re.M) or [None, path.name])[1][:60],
        "words": words,
        "notX": n_not,
        "pivot": n_pivot,
        "question": n_question,
        "total": total,
        "per1k": round(1000 * total / max(words, 1), 1),
    }


def examples_for(path: Path, limit=3):
    text = path.read_text(errors="replace")
    body = text.split("## Sources")[0]
    out = []
    for pat, name in [(RE_NOT, "notX"), (RE_PIVOT, "pivot"), (RE_QUESTION, "question")]:
        for m in list(pat.finditer(body))[:limit]:
            s = body[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")
            out.append(f"  [{name}] ...{s[:110]}...")
    for m in list(HEADING_NOT.finditer(text))[:limit]:
        out.append(f"  [notX-heading] {m.group(0)[:90]}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="file or directory of .md files")
    ap.add_argument("--examples", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    target = Path(args.target)
    files = [target] if target.is_file() else sorted(target.rglob("*.md"))
    if not files:
        print("no .md files found", file=sys.stderr)
        sys.exit(1)

    rows = [count_file(f) for f in files]
    rows.sort(key=lambda r: -r["per1k"])
    if args.json:
        print(json.dumps(rows, indent=1))
        return

    print(f"{'per1k':>6} {'tot':>4} {'notX':>5} {'piv':>4} {'ques':>4}  title")
    for r in rows:
        print(f"{r['per1k']:>6} {r['total']:>4} {r['notX']:>5} {r['pivot']:>4} {r['question']:>4}  {r['title']}")
        if args.examples:
            for e in examples_for(Path(r["file"])):
                print(e)
    avg = sum(r["per1k"] for r in rows) / len(rows)
    print(f"\nAVG per 1k: {avg:.1f} | files: {len(rows)} | target < 3.0/1k")
    over = [r for r in rows if r["per1k"] >= 5.0]
    if over:
        print("OVER 5.0/1k (needs de-tell pass):")
        for r in over:
            print(f"  {r['file']}  {r['per1k']}/1k")


if __name__ == "__main__":
    main()
