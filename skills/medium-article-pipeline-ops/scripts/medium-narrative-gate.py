#!/usr/bin/env python3
"""Narrative-interest gate for Medium articles.

Usage: python3 medium-narrative-gate.py <article.md>
Exit 0 = narrative PASS; exit 1 = hard narrative failure; exit 2 = usage/input error.
Word count is deliberately advisory and never affects PASS/FAIL.
"""
import json
import os
import re
import sys
import urllib.request

DIMENSIONS = ("cold_open", "spine_tension", "concrete_scene_or_mechanism", "earned_ending", "reader_pull")
META_OPEN = re.compile(r"^(?:in this (?:article|essay|piece)|this article will|today i(?:'|’)ll|let(?:'|’)s explore|in today(?:'|’)s|welcome to)\b", re.I)
RECAP_END = re.compile(r"\b(?:in conclusion|to sum up|in summary|as we(?:'|’)ve seen|overall|the key takeaway|this article has shown)\b", re.I)
SPINE = re.compile(r"\b(?:but|yet|however|although|while|despite|the paradox|the tension|the catch|the problem is|what makes this|why does|how can|on the one hand)\b", re.I)
SCENE = re.compile(r"\b(?:yesterday|this morning|last night|at\s+(?:the|a|an)\b|when i\b|i watched|i saw|i heard|he said|she said|they said|walked|stood|opened|closed|knocked|sat|street|room|desk|kitchen|hospital|train|door)\b", re.I)
MECHANISM = re.compile(r"\b(?:algorithm|protocol|incentive|feedback loop|pipeline|pricing|rule|policy|mechanism|system|process|database|model|contract|metric|queue|threshold|workflow|architecture|network effect)\b", re.I)


def words(text):
    text = re.sub(r"!\[[^]]*\]\([^)]*\)|\[[^]]+\]\([^)]*\)", " ", text)
    text = re.sub(r"[*_`>#-]", " ", text)
    return re.findall(r"[A-Za-z0-9'\u2019]+", text)


def prose_paragraphs(text):
    out = []
    for block in re.split(r"\n\s*\n", text):
        s = block.strip()
        # strip a leading horizontal-rule separator (e.g. '---' before the bio)
        # so the italic-bio strip below can actually remove the footer paragraph
        s = re.sub(r"^-\s*-{1,}\s*\n\s*", "", s)
        if not s or s.startswith(('#', '>', '!', '|')):
            continue
        s = re.sub(r"^\s*[*_].*?[*_]\s*$", "", s)
        if s and len(words(s)) >= 5:
            out.append(s)
    return out


def llm_hook(text):
    """Optional qualitative hook score; missing env is explicitly blocked, never fabricated."""
    base = os.getenv("MEDIUM_LLM_BASE_URL")
    key = os.getenv("MEDIUM_LLM_KEY")
    model = os.getenv("MEDIUM_LLM_MODEL")
    if not (base and key and model):
        return None, "BLOCKED_LLM (MEDIUM_LLM_BASE_URL/KEY/MODEL not configured)"
    prompt = ("Score narrative interest from 1-10, focusing on whether the opening creates immediate "
              "curiosity and a concrete human or factual hook. Return JSON {\"score\": number}.\n\n" + text[:12000])
    payload = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0}).encode()
    req = urllib.request.Request(base.rstrip('/') + "/chat/completions", data=payload,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
        content = data["choices"][0]["message"]["content"]
        m = re.search(r'\"score\"\s*:\s*(\d+(?:\.\d+)?)', content)
        if m:
            return max(1.0, min(10.0, float(m.group(1)))), "LLM_HOOK"
        return None, "BLOCKED_LLM (invalid score response)"
    except Exception as exc:
        return None, "BLOCKED_LLM (request failed: %s)" % exc.__class__.__name__


def evaluate(text):
    paras = prose_paragraphs(text)
    first = paras[0] if paras else ""
    early = " ".join(paras[:3])
    body = "\n".join(paras)
    end = paras[-1] if paras else ""
    cold = 1 if first and not META_OPEN.match(first) and (SCENE.search(first) or re.search(r"\d|\$|%|\b(?:is|was|were)\b", first)) else 0
    spine = 1 if SPINE.search(early) and len(words(early)) <= 250 else 0
    concrete = 1 if SCENE.search(body) or MECHANISM.search(body) else 0
    ending = 0 if not end or RECAP_END.search(end) else (1 if len(words(end)) >= 12 and re.search(r"[.!?]$", end) else 0)
    pull = 1 if (len(paras) >= 4 and any(len(words(p)) < 35 for p in paras[1:-1])) else 0
    subs = {"cold_open": 10 if cold else 2, "spine_tension": 10 if spine else 2,
            "concrete_scene_or_mechanism": 10 if concrete else 1, "earned_ending": 10 if ending else 2,
            "reader_pull": 8 if pull else 4}
    hard = []
    if not cold: hard.append("cold-open is meta/throat-clearing or lacks a concrete/blunt opening")
    if not spine: hard.append("no early spine sentence / central tension")
    if not concrete: hard.append("abstract-only body: no concrete scene or named mechanism")
    if not ending: hard.append("recap, missing, or unearned ending")
    return subs, hard


def main(path):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as exc:
        print("ERROR %s" % exc, file=sys.stderr); return 2
    subs, hard = evaluate(text)
    llm, llm_status = llm_hook(text)
    score = round(sum(subs.values()) / len(subs) / 1.0, 1)
    if llm is not None:
        subs["cold_open"] = round((subs["cold_open"] + llm) / 2, 1)
        score = round(sum(subs.values()) / len(subs), 1)
    wc = len(words(text))
    status = "FAIL" if hard else "PASS"
    print("%s %s — narrative score %s/10" % (status, path, score))
    for name in DIMENSIONS:
        print("  %s: %s/10" % (name, subs[name]))
    print("  LLM hook: %s" % ("%.1f/10" % llm if llm is not None else llm_status))
    print("  ADVISORY (non-blocking) word count: %d" % wc)
    for item in hard: print("  - HARD: %s" % item)
    return 1 if hard else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python3 medium-narrative-gate.py <article.md>", file=sys.stderr); sys.exit(2)
    sys.exit(main(sys.argv[1]))
