#!/usr/bin/env python3
"""Adversarial editorial re-rate gate — BLOCKS export unless GPT-5.6 high PASSES.

Usage: python3 medium-adversarial-gate.py <article-vN.md>
       [--scorecard evals/gpt56-rating-vN.json] [--min-overall 7.5]
       [--min-evidence 7.0] [--no-require-verdict]

Max's second-model review lane is GPT-5.6 high via the OpenAI Responses API
(model: gpt-5.6, reasoning effort: high). It is a STRICTER evidence grader than
Opus: across all articles it scores 6.4-8.2 where Opus scores 8.5-9.5, and it
reliably flags unsourced claims, categorical language, correlation-as-causation,
and un-attributed anecdotes. Max's no-spoiler rule ("make sure titles dont give
out the story") is enforced here too via titleSpoilsTwist.

This gate is a BLOCKING check before export. It FAILS (exit 1) unless a
GPT-5.6-high scorecard exists for the EXACT final article file (sha256 match)
AND:
  - verdict == "pass"            (revise / fail = do not export)
  - titleSpoilsTwist == false    (title pre-stating the ending is a spoiler even
                                  when literary — swap to the rater's top candidate)
  - overall   >= --min-overall   (default 7.5; GPT's ceiling for Max's best ~8.2)
  - evidence discipline >= --min-evidence (default 7.0; the dimension GPT grades
                                  hardest)
  - scores.Title >= 7.0, scores.Subtitle >= 6.0, scores.Image >= 6.0
  - scores.TitleClaimMatch >= 7.0 (the title must be supported by the body)
  - scores.OriginalReporting >= 6.0 (2026-09-04, Max: "i want more original reporting rather than essay" --
    clarified: NOT a demand for the AI to conduct new investigative journalism from scratch. Most source
    videos already carry real reporting -- named cases, real numbers, documented specifics. The actual
    failure mode is diluting that into generic essay argumentation that could apply to any similar topic,
    losing the specific thing only THIS video's reporting gave you. This dimension asks the rater: does the
    article still carry the transcript's own named cases/numbers/documented specifics, not just cite them
    once and then argue in the abstract? Companion check: medium-transcript-coverage-gate.py reports what
    substance got dropped across revision rounds -- read it before assuming a low OriginalReporting score
    means "go find new sources," it may mean "put back what the transcript already gave you.")

A missing / stale / revise-verdict / spoiler-title / low-dimension scorecard is NOT a pass.
Feedback loop (gate -> article): on FAIL, print the failing dimensions and the
exact action (cite a primary source, soften a categorical claim, swap the
title), then the worker revises and re-runs the GPT-5.6 lane on the SAME final
file. Stdlib-only.
"""
import argparse
import hashlib
import json
import os
import re
import sys


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def find_scorecard(art_dir, explicit, article_stem):
    if explicit:
        if os.path.isfile(explicit):
            return explicit
        print(f"FAIL: --scorecard file not found: {explicit}")
        return None
    # Auto-discover GPT-5.6 scorecards (not the Opus rating-vN.json).
    GPT_MARKERS = ("titleSpoilsTwist", "mustFixBeforeMedium", "titleCandidates",
                   "whatMakes10", "evidenceDiscipline", "Evidence discipline", "titleClickability")
    cands = []
    for base in (art_dir, os.path.join(art_dir, "evals")):
        if not os.path.isdir(base):
            continue
        for name in os.listdir(base):
            low = name.lower()
            if not low.endswith(".json"):
                continue
            if "gpt56" in low or "gpt-56" in low or "gpt5.6" in low:
                cands.append(os.path.join(base, name))
            elif (low.startswith(article_stem + "-") and "gpt" in low):
                cands.append(os.path.join(base, name))
    # Keep only candidates that actually carry GPT-5.6-lane markers, so an
    # Opus rating-vN.json (no titleSpoilsTwist / no Evidence-discipline scores)
    # can never masquerade as the adversarial pass.
    marked = []
    for c in cands:
        try:
            d = json.load(open(c, encoding="utf-8"))
        except Exception:
            continue
        blob = json.dumps(d)
        if any(m in blob for m in GPT_MARKERS):
            marked.append((c, d))
    if not marked:
        # A file literally named gpt56 exists but has no markers -> not a valid
        # adversarial scorecard; fail rather than guess.
        return None
    # Prefer the marked candidate whose articleHash matches the article; else first.
    want = sha256_file_ctx.get("sha")
    for c, d in marked:
        h = d.get("articleHash") or d.get("article_sha256") or d.get("sha256")
        if h and h == want:
            return c
    return marked[0][0]


sha256_file_ctx = {}


def extract(d):
    """Leniently pull overall, evidence, verdict, titleSpoilsTwist from any shape."""
    overall = num(d.get("overall") if "overall" in d else d.get("Overall"))
    if overall is None:
        s = d.get("scores", {}) or d.get("dimensions", {})
        if isinstance(s, dict):
            overall = num(s.get("Overall") or s.get("overall"))
    verdict = str(d.get("verdict", "")).lower()
    spoils = bool(d.get("titleSpoilsTwist", False))
    scores = d.get("scores", {}) if isinstance(d.get("scores", {}), dict) else {}
    evidence = None
    for k in ("Evidence discipline", "evidenceDiscipline", "evidence_discipline", "Evidence"):
        if k in scores and num(scores[k]) is not None:
            evidence = num(scores[k])
            break
    if evidence is None:
        dims = d.get("dimensions", [])
        if isinstance(dims, list):
            for item in dims:
                if isinstance(item, dict) and "evidence" in str(item).lower():
                    evidence = num(item.get("score") or item.get("value"))
    def score(*keys):
        for key in keys:
            value = num(scores.get(key))
            if value is not None:
                return value
        return None
    title = score("Title", "Title/CTR", "title", "titleClickability")
    subtitle = score("Subtitle", "subtitle", "subtitleClickability")
    image = score("Image", "Hero", "Hero Image", "HeroImage", "image")
    title_claim_match = score("TitleClaimMatch", "Title Claim Match", "titleClaimMatch", "titleClaimMatchScore")
    original_reporting = score("OriginalReporting", "Original Reporting", "originalReporting", "primaryResearch")
    return overall, evidence, verdict, spoils, title, subtitle, image, title_claim_match, original_reporting


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("article")
    ap.add_argument("--scorecard", default=None)
    ap.add_argument("--min-overall", type=float, default=7.5)
    ap.add_argument("--min-evidence", type=float, default=7.0)
    ap.add_argument("--no-require-verdict", action="store_true",
                    help="do not hard-require verdict==pass (not recommended)")
    a = ap.parse_args()

    if not os.path.isfile(a.article):
        print(f"FAIL: article not found: {a.article}")
        return 2

    sha = sha256(a.article)
    sha256_file_ctx["sha"] = sha
    art_dir = os.path.dirname(os.path.abspath(a.article))
    stem = os.path.splitext(os.path.basename(a.article))[0]

    sc_path = find_scorecard(art_dir, a.scorecard, stem)
    if not sc_path:
        print(f"FAIL: no GPT-5.6 high scorecard found for {os.path.basename(a.article)}")
        print("  Run the second-model review lane on the EXACT final file and save the scorecard")
        print("  here (e.g. evals/gpt56-rating-<N>.json) with an articleHash matching:")
        print(f"    sha256 = {sha}")
        print("  (see skill reference gpt56-external-review-and-image-verification.md)")
        return 1

    try:
        d = json.load(open(sc_path, encoding="utf-8"))
    except Exception as e:
        print(f"FAIL: scorecard unreadable: {sc_path} ({e})")
        return 1

    # Hash contract
    h = d.get("articleHash") or d.get("article_sha256") or d.get("sha256")
    if h and h != sha:
        print(f"FAIL: scorecard hash mismatch — scorecard is for a DIFFERENT article version.")
        print(f"  scorecard hash: {h}")
        print(f"  article hash:   {sha}")
        print("  Re-rate the EXACT final file; do not reuse a prior version's scorecard.")
        return 1
    elif not h:
        print(f"FAIL: scorecard has no articleHash — cannot verify it covers this exact file. "
              f"Re-rate the EXACT final file and include its sha256.")
        return 1

    overall, evidence, verdict, spoils, title, subtitle, image, title_claim_match, original_reporting = extract(d)
    fails = []

    if verdict and not a.no_require_verdict:
        if verdict != "pass":
            fails.append(f"verdict == '{verdict}' (must be 'pass' — GPT said revise/fail; do not export)")
    elif not a.no_require_verdict and not verdict:
        fails.append("verdict missing (must be 'pass')")

    if spoils:
        fails.append("titleSpoilsTwist == true — title gives away the story. Swap to the rater's "
                     "top title candidate before export (no-spoiler rule).")

    if overall is not None:
        if overall < a.min_overall:
            fails.append(f"overall {overall:.1f} < {a.min_overall:.1f}")
    else:
        fails.append("overall score missing")

    if evidence is not None:
        if evidence < a.min_evidence:
            fails.append(f"evidence discipline {evidence:.1f} < {a.min_evidence:.1f} "
                         f"(GPT's hardest dimension — cite primary sources, soften categorical claims)")
    else:
        fails.append("evidence-discipline score missing")

    for label, value, threshold in (("Title", title, 7.0), ("Subtitle", subtitle, 6.0),
                                    ("Image", image, 6.0), ("TitleClaimMatch", title_claim_match, 7.0),
                                    ("OriginalReporting", original_reporting, 6.0)):
        if value is None:
            fails.append(f"scores.{label} score missing")
        elif value < threshold:
            extra = (" (does the article still carry the transcript's own named cases/numbers/documented "
                     "specifics, or did it get diluted into generic essay argument that could apply to any "
                     "similar topic? See medium-transcript-coverage-gate.py for what got dropped.)"
                     if label == "OriginalReporting" else "")
            fails.append(f"scores.{label} {value:.1f} < {threshold:.1f}{extra}")

    issues = d.get("mustFixBeforeMedium") or d.get("remainingIssues") or []
    print(f"scorecard: {os.path.basename(sc_path)}")
    print(f"  verdict={verdict or '?'}  overall={overall if overall is not None else '?'}  "
          f"evidence={evidence if evidence is not None else '?'}  title={title if title is not None else '?'}  "
          f"subtitle={subtitle if subtitle is not None else '?'}  image={image if image is not None else '?'}  "
          f"titleClaimMatch={title_claim_match if title_claim_match is not None else '?'}  "
          f"originalReporting={original_reporting if original_reporting is not None else '?'}  "
          f"titleSpoilsTwist={spoils}")

    if fails:
        print("\nFAIL — adversarial re-rate gate not satisfied:")
        for f in fails:
            print(f"  - {f}")
        if issues:
            print("\nGPT-5.6 must-fix feedback (feed this into the article):")
            for it in issues:
                print(f"  - {it}")
        print("\nLoop: revise the article per the must-fix feedback, re-run the GPT-5.6 high lane on")
        print("the SAME final file, re-run this gate, and ONLY then export.")
        return 1

    print("PASS — GPT-5.6 high agrees (verdict pass, no title spoiler, evidence/overall clear).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
