#!/usr/bin/env python3
"""Transcript COVERAGE check (2026-09-04, Max: "how we can make sure article
is close to the transcript? now article is too short").

Every existing check in this pipeline verifies the OPPOSITE direction: that
nothing in the article was INVENTED beyond the transcript (see
medium-article-from-source/SKILL.md "Claim-by-Claim Transcript
Verification"). Nothing checks the direction that actually happened on the
happiness-guide-drugs article: many individually-reasonable craft-gate trim
rounds (comma-cascade fixes, epigram removal, subtitle tightening, short-
sentence fixes) cumulatively eroded the article from a full draft down to
~990 words, dropping real transcript substance along the way -- death by a
thousand cuts, no single edit looked wrong.

This is NOT a word-count gate (word count is deliberately advisory
elsewhere in this pipeline, and should stay that way -- a short article
that faithfully compresses everything worth keeping is fine). This checks
CONTENT COVERAGE: does the article still carry the transcript's substantive
claims, scenes, and numbers, even in compressed form -- excluding sponsor
reads, filler, and repetition, which SHOULD be cut (see the source-skip
rule for sponsored-channel transcripts elsewhere in this pipeline).

Usage: python3 medium-transcript-coverage-gate.py <transcript.md> <article.md>
Exit 0 always (advisory, prints a report) -- NOT blocking. Coverage erosion
is a judgment call (was a cut deliberate and good, or silent and bad) that
needs a human, same "user sovereignty" principle as cross-modal-review.
Missing an LLM key here prints BLOCKED_LLM and skips straight to the
deterministic length-ratio signal, same convention as the other LLM gates.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

PROMPT = """You have a video transcript and the Medium article drafted from it. Your job is COVERAGE, not fact-checking -- has real transcript substance been silently dropped across editing rounds?

Rules:
- EXCLUDE from consideration: sponsor reads, ad segments, outro merch/patreon pitches, filler, and pure repetition -- these SHOULD be cut, don't flag their absence.
- A claim/scene/number counts as "covered" even if heavily compressed or reworded, as long as the substance survives.
- Focus on: named numbers/statistics, named examples/scenes/anecdotes, named studies or sources, and distinct sub-claims that support the thesis.
- CRITICAL -- check for a multi-topic digest transcript FIRST, before judging anything else: many source videos (science-news roundups, "this week in X" digests) cover several UNRELATED stories in one transcript, and an article is often deliberately scoped to just ONE of those stories. Look at the article's title and thesis, identify which segment(s) of the transcript it is actually about, and ONLY judge coverage against that segment. Do NOT count unrelated stories/segments as "missing" just because they're absent from an article that was never about them -- that is correct scoping, not erosion. If you detect multiple unrelated topics in the transcript, say so explicitly in your response before listing anything as missing.

TRANSCRIPT:
{transcript}

ARTICLE:
{article}

Return JSON only: {{"isMultiTopicDigest": boolean, "articleScopedTo": string, "coveragePercent": number, "totalSubstantiveItems": number, "coveredItems": number, "missingWorthKeeping": [string, ...], "correctlyExcluded": [string, ...], "verdict": "good coverage"|"real erosion"|"unclear"}}"""


def _doppler_secret(name, project="agent-stack", config="prd"):
    try:
        out = subprocess.run(["doppler", "secrets", "get", name, "-p", project, "-c", config, "--plain"],
                              capture_output=True, text=True, timeout=15)
        val = out.stdout.strip()
        return val if out.returncode == 0 and val else None
    except Exception:
        return None


def word_count(text):
    return len(re.findall(r"\S+", text))


def main(transcript_path, article_path):
    transcript = open(transcript_path, encoding="utf-8").read()
    article = open(article_path, encoding="utf-8").read()

    t_words, a_words = word_count(transcript), word_count(article)
    ratio = a_words / max(t_words, 1)
    print(f"Deterministic signal: transcript {t_words} words, article {a_words} words, ratio {ratio:.2f}")
    print("(This ratio alone is NOT a verdict -- a dense, well-compressed article can legitimately be far")
    print(" shorter than its transcript. It's context for the LLM coverage read below, and a fallback if")
    print(" no key is available.)")
    print()

    key = os.environ.get("OPENAI_API_KEY") or os.environ.get("MEDIUM_LLM_KEY") or _doppler_secret("OPENAI_API_KEY")
    if not key:
        print("BLOCKED_LLM: no key in env or doppler agent-stack/prd -- coverage content-check skipped,")
        print("deterministic ratio above is the only signal available. Do not treat that ratio alone as a pass.")
        return 0

    prompt = PROMPT.format(transcript=transcript[:60000], article=article)
    body = {"model": "gpt-5.6-luna", "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            obj = json.load(r)
        raw = obj["choices"][0]["message"]["content"]
        raw = re.sub(r"^```json\s*|\s*```$", "", raw.strip())
        result = json.loads(raw)
    except Exception as e:
        print(f"LLM_ERROR: {e} -- deterministic ratio above is the only signal available.")
        return 0

    if result.get("isMultiTopicDigest"):
        print(f"MULTI-TOPIC DIGEST DETECTED -- article is scoped to: {result.get('articleScopedTo')}")
        print("Coverage below is judged ONLY against that segment, not the whole transcript.")
    print(f"Coverage: {result.get('coveragePercent')}% ({result.get('coveredItems')}/{result.get('totalSubstantiveItems')} substantive items)")
    print(f"Verdict: {result.get('verdict')}")
    missing = result.get("missingWorthKeeping") or []
    if missing:
        print(f"\nDropped and worth reconsidering ({len(missing)}):")
        for m in missing:
            print(f"  - {m}")
    excluded = result.get("correctlyExcluded") or []
    if excluded:
        print(f"\nCorrectly excluded ({len(excluded)}, not a problem):")
        for e in excluded:
            print(f"  - {e}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 medium-transcript-coverage-gate.py <transcript.md> <article.md>")
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
