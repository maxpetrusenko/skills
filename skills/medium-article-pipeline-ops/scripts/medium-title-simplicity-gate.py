#!/usr/bin/env python3
"""Title/subtitle CLICKABILITY gate (2026-09-04, recalibrated per Max:
"the title and subtitle should be amazing so people click on it. the only
requirement. similar to original title names in youtube maybe").

The ONE requirement is clickability -- not grammatical simplicity, not
sentence count. What matters is whether a reader stops scrolling.

AUTOMATIC 3-model consensus, not documentation someone has to remember to
follow (Max 2026-09-04: "gate still didnt use the 3 llms" -- correctly
calling out that the "escalate to 3 LLMs on FAIL" rule was written as SKILL.md
prose but never actually built into this script; it still only ever called
gpt-5.6-luna alone. Fixed here, in code, not in a doc a future run can skip.

Sequence, all within THIS script, no separate invocation needed:
  1. gpt-5.6-luna scores first (cheap, fast, this pipeline's primary reviewer).
  2. If it PASSES clean (both >=7.5), done -- no need to spend two more calls.
  3. If it FAILS, automatically fan out to Gemini (gemini-3.8-flash) and
     DeepSeek (deepseek-chat) for independent scores on the SAME title/subtitle
     -- not candidate generation, scoring, to get a real second and third
     opinion rather than trusting one model's noise (proven noisy: the same
     title scored 8.0/8.0/7.4/7.0 across four single-model runs earlier this
     session with the text UNCHANGED in three of them).
  4. Consensus rule: PASS requires majority (2 of 3 available models) scoring
     both title AND subtitle >=7.5. This smooths single-model noise without
     needing all three to agree, and without needing all three to even be
     configured (if a key is missing for one model, consensus runs on
     whichever 2+ are available; if fewer than 2 respond, BLOCKED, not a
     guessed pass).

This does NOT auto-rewrite on fail -- generating a REPLACEMENT title/subtitle
still needs one holistic synthesis pass by a drafting model with judgment
(references/named-techniques-toolkit.md), never a mechanical splice of the
per-model suggestions below. That lesson (patchwork transplant reintroduced
a banned cadence on the $730B article) is why this script scores, it doesn't
rewrite.

Missing ALL keys is still a HARD BLOCK, not a silent pass-through.

Usage: python3 medium-title-simplicity-gate.py <article.md>
Exit 0 = PASS; exit 1 = FAIL or BLOCKED.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

REFERENCE_HOOKS = [
    "The Smartphone That Makes Police Officers Sweat (And Why You Need One) -- 7.4K views",
    "Why Most People Are Dead Wrong About Global Wealth (The Numbers Will Shock You) -- 5.6K views",
    "Why Bad People Win: Dark Triad Psychology Explains Success (And How Good People Can Compete) -- 1.5K views",
    "I Jailbroke AI and Asked If It Would Kill Humans. The Answer Should Terrify You. -- 892 views (two sentences -- sentence count is NOT the criterion, the hook is)",
    "(YouTube reference, not this author's) \"What would YOU feel if YOUR body was transplanted?\" -- direct second-person hypothetical aimed straight at the viewer's own body/identity",
]

PROMPT = """Rate this Medium article's title and subtitle for CLICKABILITY -- the ONLY thing that matters is whether a scrolling reader stops and clicks. Not grammar, not sentence count, not literary quality.

Calibrate against these real hooks (mix of this author's actual top performers by view count, and a YouTube title style worth stealing from):

{refs}

None of these are one uniform shape -- some are one sentence, some are two, some use a colon, some use direct "you" address, some are a raw hypothetical question. What they share: a concrete stake (money, body, fear, forbidden knowledge), specificity (a number or name), and a gap the reader has to click to close.

Now grade this title and subtitle:
TITLE: {title}
SUBTITLE: {subtitle}

Score 1-10 on clickability alone. A technically clean but flat/generic title should score LOW even if grammatically perfect. A title that creates real curiosity or names real stakes should score HIGH even if it's unconventional or two sentences.

Return JSON only: {{"titleScore": number, "titleWhy": string, "subtitleScore": number, "subtitleWhy": string}}"""


def _doppler_secret(name, project="agent-stack", config="prd"):
    try:
        out = subprocess.run(["doppler", "secrets", "get", name, "-p", project, "-c", config, "--plain"],
                              capture_output=True, text=True, timeout=15)
        val = out.stdout.strip()
        return val if out.returncode == 0 and val else None
    except Exception:
        return None


def extract_title_subtitle(text):
    lines = text.splitlines()
    title = None
    subtitle = None
    for i, l in enumerate(lines):
        if l.strip().startswith("## ") and title is None:
            title = l.strip().lstrip("#").strip()
            for l2 in lines[i + 1:i + 4]:
                if l2.strip().startswith("### "):
                    subtitle = l2.strip().lstrip("#").strip()
                    break
            break
    return title, subtitle


def call_openai_compatible(model, base_url, key, prompt):
    url = base_url.rstrip("/") + "/chat/completions"
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        obj = json.load(r)
    raw = obj["choices"][0]["message"]["content"]
    return re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())


def call_gemini(model, key, prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        obj = json.load(r)
    raw = obj["candidates"][0]["content"]["parts"][0]["text"]
    return re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())


def score_with(name, caller, prompt):
    try:
        raw = caller(prompt)
        result = json.loads(raw)
        return name, float(result.get("titleScore", 0)), float(result.get("subtitleScore", 0)), result.get("titleWhy"), result.get("subtitleWhy"), None
    except Exception as e:
        return name, None, None, None, None, str(e)


def main(path):
    text = open(path, encoding="utf-8").read()
    title, subtitle = extract_title_subtitle(text)
    if not title:
        print("FAIL: no H2 title found")
        return 1

    openai_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("MEDIUM_LLM_KEY") or _doppler_secret("OPENAI_API_KEY")
    if not openai_key:
        print("BLOCKED (hard fail, not a silent pass): no OPENAI_API_KEY in env or doppler agent-stack/prd. "
              "This gate does not no-op like the others -- fix the key before export.")
        return 1

    prompt = PROMPT.format(refs="\n".join(f"- {t}" for t in REFERENCE_HOOKS), title=title, subtitle=subtitle or "(none)")

    # Always run all 3, every time, regardless of what the primary scores (Max 2026-09-04:
    # "gate must allways run whatever the rating so we can imporve based on mulstiple feedbacks").
    # No short-circuit on a primary pass -- a technically-passing title can still improve from
    # cross-model perspective, and the point is standing multi-model feedback, not just a cheaper
    # pass/fail. Primary call failing outright (not scoring low, actually erroring) is still a hard
    # block, since that means we have zero signal, not just one opinion.
    primary = score_with("gpt-5.6-luna", lambda p: call_openai_compatible("gpt-5.6-luna", "https://api.openai.com/v1", openai_key, p), prompt)
    results = [primary]
    name, t_score, s_score, t_why, s_why, err = primary
    if err:
        print(f"BLOCKED (hard fail): primary reviewer call failed: {err}")
        return 1
    print(f"[{name}] title {t_score}/10, subtitle {s_score}/10")

    gemini_key = os.environ.get("GEMINI_API_KEY") or _doppler_secret("GEMINI_API_KEY")
    deepseek_key = os.environ.get("DEEPSEEK_API_KEY") or _doppler_secret("DEEPSEEK_API_KEY")

    if gemini_key:
        results.append(score_with("gemini-3.8-flash", lambda p: call_gemini("gemini-3.8-flash", gemini_key, p), prompt))
    else:
        print("[gemini-3.8-flash] SKIPPED: no GEMINI_API_KEY in env or doppler")
    if deepseek_key:
        results.append(score_with("deepseek-chat", lambda p: call_openai_compatible("deepseek-chat", "https://api.deepseek.com", deepseek_key, p), prompt))
    else:
        print("[deepseek-chat] SKIPPED: no DEEPSEEK_API_KEY in env or doppler")

    valid = [(n, ts, ss, tw, sw) for n, ts, ss, tw, sw, e in results if e is None]
    for n, ts, ss, tw, sw, e in results[1:]:
        if e:
            print(f"[{n}] ERROR: {e}")
        else:
            print(f"[{n}] title {ts}/10, subtitle {ss}/10")

    if len(valid) < 2:
        print(f"BLOCKED (hard fail): only {len(valid)}/3 models returned a valid score -- not enough for consensus, "
              "do not guess a pass on partial data.")
        return 1

    passes = sum(1 for _, ts, ss, _, _, in [(v[0], v[1], v[2], v[3], v[4]) for v in valid] if ts >= 7.5 and ss >= 7.5)
    ok = passes >= (len(valid) // 2 + 1)  # majority of models that actually responded
    print()
    print("PASS" if ok else "FAIL", f"-- consensus: {passes}/{len(valid)} models scored both dimensions >=7.5")
    for n, ts, ss, tw, sw in valid:
        print(f"  [{n}] title={ts} subtitle={ss}")
        print(f"    title why: {tw}")
        print(f"    subtitle why: {sw}")
    if not ok:
        print()
        print("  No auto-rewrite here -- generating a replacement needs ONE holistic synthesis pass by the drafting")
        print("  model using references/named-techniques-toolkit.md + references/top-performers-as-templates.md,")
        print("  never a mechanical splice of these per-model notes (that broke the $730B article's antithesis rule).")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 medium-title-simplicity-gate.py <article.md>")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
