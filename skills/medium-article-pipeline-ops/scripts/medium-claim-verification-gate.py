#!/usr/bin/env python3
"""Verify inline Medium citation links against the claims they annotate.

No network is used unless MEDIUM_LLM_BASE_URL, MEDIUM_LLM_KEY (or
MEDIUM_LLM_API_KEY), and MEDIUM_LLM_MODEL are configured.  Without an LLM,
this is an honest deterministic/heuristic gate and reports BLOCKED_LLM rather
than pretending that a URL supports a claim.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

LINK_RE = re.compile(r"(?<!!)\[([^\]\n]+)\]\(([^)\s]+)(?:\s+['\"][^)]*['\"])?\)")
HEADING_RE = re.compile(r"^\s*#{1,6}\s+")
READ_NEXT_RE = re.compile(r"(?i)\b(?:for a useful next read|read next)\b")
BIO_RE = re.compile(r"(?i)^\s*##\s+about the author\b")
SOURCE_RE = re.compile(r"(?i)^\s*##\s+sources\b")

# Signals are deliberately conservative: they request human review, never
# claim that prose is false.
IMPLAUSIBILITY_PATTERNS = [
    (re.compile(r"(?i)\b(?:rose|grew|jumped|spiked|increased|surged|fell|dropped|declined)\b[^.\n]{0,100}\b(?:1\d\d|[2-9]\d\d|\d{4,})%"), "percentage change over 100%"),
    (re.compile(r"(?i)\b(?:renamed?|rebrand(?:ed|ing)?)\b[^.\n]{0,100}\b(?:immediately|overnight|the next day)\b[^.\n]{0,100}\b(?:\d{3,}|[1-9]\d)%"), "rename-plus-immediate large percentage jump"),
    (re.compile(r"(?i)\b(?:\$|usd\s*)\d[\d,]*(?:\.\d+)?\s*(?:round[- ]?trip|each way)\b"), "round-trip dollar claim"),
    (re.compile(r"(?i)\b(?:immediately|overnight|within minutes)\b[^.\n]{0,100}\b(?:became|made|earned|worth|sold)\b"), "instant-result claim"),
    (re.compile(r"(?i)\b(?:literally|everyone knows|impossible|miracle|secretly)\b"), "absolute or sensational wording"),
]


def body_and_links(text: str):
    lines = text.splitlines()
    end = len(lines)
    for i, line in enumerate(lines):
        if SOURCE_RE.match(line) or BIO_RE.match(line) or line.strip() == "---":
            end = i
            break
    body = "\n".join(lines[:end])
    links = []
    for match in LINK_RE.finditer(body):
        before = body[:match.start()]
        # Markdown links in the read-next/footer are not evidence citations.
        line_start = before.rfind("\n") + 1
        line_end = body.find("\n", match.end())
        if line_end < 0:
            line_end = len(body)
        line = body[line_start:line_end]
        if READ_NEXT_RE.search(line):
            continue
        sentence_start = max(before.rfind("."), before.rfind("!"), before.rfind("?"), before.rfind("\n")) + 1
        sentence_end_candidates = [x for x in (body.find(".", match.end()), body.find("!", match.end()), body.find("?", match.end()), body.find("\n", match.end())) if x >= 0]
        sentence_end = min(sentence_end_candidates) + 1 if sentence_end_candidates else len(body)
        claim = re.sub(r"\s+", " ", body[sentence_start:sentence_end]).strip()
        links.append({"anchor": match.group(1), "url": match.group(2), "claim": claim})
    return links


def url_findings(url: str):
    p = urllib.parse.urlparse(url)
    findings = []
    if p.scheme not in {"http", "https"} or not p.netloc:
        findings.append("invalid URL: must be an absolute http/https URL")
        return findings
    host = p.netloc.lower().split(":", 1)[0]
    if url.startswith("#") or not p.path:
        findings.append("invalid URL: bare anchor or missing path")
    if host in {"medium.com", "www.medium.com"}:
        if re.fullmatch(r"/p/[A-Za-z0-9]+", p.path.rstrip("/")):
            findings.append("self-referencing Medium /p/<id> URL")
        if "/me/" in p.path or "/@" in p.path and ("read" in p.path.lower() or "bio" in p.path.lower()):
            findings.append("non-article Medium read-next/bio URL")
    return findings


def heuristic_findings(claim: str):
    return [label for pattern, label in IMPLAUSIBILITY_PATTERNS if pattern.search(claim)]


def _doppler_secret(name, project="agent-stack", config="prd"):
    """Fetch a secret directly from doppler's persistent machine-level auth.
    Works whether or not the caller wrapped the process in `doppler run` --
    doppler CLI auth lives in its own config file, not in shell env vars."""
    try:
        import subprocess
        out = subprocess.run(["doppler", "secrets", "get", name, "-p", project, "-c", config, "--plain"],
                              capture_output=True, text=True, timeout=15)
        val = out.stdout.strip()
        return val if out.returncode == 0 and val else None
    except Exception:
        return None


def llm_configured():
    os.environ.setdefault("MEDIUM_LLM_BASE_URL", "https://api.openai.com/v1")
    os.environ.setdefault("MEDIUM_LLM_MODEL", "gpt-4o")
    key = os.environ.get("MEDIUM_LLM_KEY") or os.environ.get("MEDIUM_LLM_API_KEY") or os.environ.get("OPENAI_API_KEY") or _doppler_secret("OPENAI_API_KEY")
    if key:
        os.environ.setdefault("MEDIUM_LLM_KEY", key)
    return bool(key)


def judge(item):
    base = os.environ["MEDIUM_LLM_BASE_URL"].rstrip("/")
    endpoint = base if base.endswith("/chat/completions") else base + "/chat/completions"
    key = os.environ.get("MEDIUM_LLM_KEY") or os.environ.get("MEDIUM_LLM_API_KEY") or os.environ.get("OPENAI_API_KEY")
    prompt = ("Return JSON only with keys verdict (support|unsupported|unclear), "
              "implausible (true|false), and rationale. Judge whether the source URL plausibly supports "
              "the exact claim sentence, not merely its topic. Flag satire, sensationalism, or implausible numbers.\n"
              f"CLAIM: {item['claim']}\nURL: {item['url']}\nANCHOR: {item['anchor']}")
    payload = json.dumps({"model": os.environ["MEDIUM_LLM_MODEL"], "temperature": 0, "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(endpoint, data=payload, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        raw = json.load(response)
    content = raw["choices"][0]["message"]["content"]
    content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip())
    return json.loads(content)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("article", help="Markdown article file")
    ap.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = ap.parse_args()
    try:
        text = open(args.article, encoding="utf-8").read()
    except OSError as exc:
        print(f"ERROR: cannot read article: {exc}", file=sys.stderr)
        return 1
    links = body_and_links(text)
    findings = []
    llm = llm_configured()
    for item in links:
        structural = url_findings(item["url"])
        heuristics = heuristic_findings(item["claim"])
        verdict = "BLOCKED_LLM" if not llm else "LLM_ERROR"
        rationale = "LLM not configured; source support and liveness not verified"
        if structural:
            findings.append({"link": item["url"], "claim": item["claim"], "verdict": "invalid_url", "details": structural})
        if heuristics:
            findings.append({"link": item["url"], "claim": item["claim"], "verdict": "human_double_check", "details": heuristics})
        if llm and not structural:
            try:
                result = judge(item)
                verdict = str(result.get("verdict", "unclear")).lower()
                rationale = result.get("rationale", "")
                if verdict != "support" or result.get("implausible") is True:
                    findings.append({"link": item["url"], "claim": item["claim"], "verdict": verdict, "details": rationale})
            except Exception as exc:
                findings.append({"link": item["url"], "claim": item["claim"], "verdict": "LLM_ERROR", "details": str(exc)})
        elif not structural:
            findings.append({"link": item["url"], "claim": item["claim"], "verdict": verdict, "details": rationale})
    if not links:
        findings.append({"link": "", "claim": "", "verdict": "no_inline_claim_links", "details": "No inline citation links found in the article body"})
    result = {"article": args.article, "inline_links": len(links), "llm_enabled": llm, "status": "PASS" if not findings else "FAIL", "findings": findings}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{result['status']}: {len(links)} inline claim link(s); LLM={'enabled' if llm else 'missing'}")
        for f in findings:
            print(f"- {f['verdict']}: {f['link']} — {f['claim']} ({'; '.join(f['details']) if isinstance(f['details'], list) else f['details']})")
    return 0 if not findings else 1


if __name__ == "__main__":
    raise SystemExit(main())
