#!/usr/bin/env python3
"""Three-model feedback fan-out for the holistic-rewrite step.

Usage: python3 medium-three-model-feedback.py <article.md>

Calls Gemini, GPT, and DeepSeek independently with the same rate-1-10-and-
name-the-11/10-fixes prompt, and writes each raw response to
evals/feedback-<model>-<articleHash8>.md next to the article. Does NOT
synthesize or merge them — that step happens in the drafting pass, not here.
See medium-article-pipeline-ops/SKILL.md "Three-Model Feedback + Holistic
Rewrite" for how the output must be used (never transplant sentences from
these files into the article verbatim; the drafting pass must compose fresh).

No special invocation needed -- run it plain: `python3 medium-three-model-feedback.py <article.md>`.
Keys self-fetch from the doppler agent-stack/prd project if not already in the
shell's env (doppler CLI auth is machine-level, not shell-inherited, so this
works even when the caller forgot to wrap the process in `doppler run`).
"""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request


def _doppler_secret(name, project="agent-stack", config="prd"):
    """Fetch a secret directly from doppler's persistent machine-level auth."""
    try:
        out = subprocess.run(["doppler", "secrets", "get", name, "-p", project, "-c", config, "--plain"],
                              capture_output=True, text=True, timeout=15)
        val = out.stdout.strip()
        return val if out.returncode == 0 and val else None
    except Exception:
        return None

PROMPT_TEMPLATE = """Rate this Medium article 1-10, then tell me specifically what changes would take it from its current score to an 11/10. Be concrete: name the exact sentences, paragraphs, or structural choices that are holding it back, not generic advice. Cover: title/thesis accuracy, whether any example undermines the article's own argument, prose quality, and ending strength.

ARTICLE:
{article}"""


def call_openai_compatible(model, base_url, key, prompt, timeout=120):
    url = base_url.rstrip("/") + "/chat/completions"
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        obj = json.load(r)
    return obj["choices"][0]["message"]["content"]


def call_gemini(model, key, prompt, timeout=120):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        obj = json.load(r)
    return obj["candidates"][0]["content"]["parts"][0]["text"]


def main(article_path):
    with open(article_path, encoding="utf-8") as f:
        article = f.read()
    article_hash8 = hashlib.sha256(article.encode()).hexdigest()[:8]
    prompt = PROMPT_TEMPLATE.format(article=article)

    out_dir = os.path.join(os.path.dirname(os.path.abspath(article_path)), "evals")
    os.makedirs(out_dir, exist_ok=True)

    openai_key = os.environ.get("OPENAI_API_KEY") or _doppler_secret("OPENAI_API_KEY")
    gemini_key = os.environ.get("GEMINI_API_KEY") or _doppler_secret("GEMINI_API_KEY")
    deepseek_key = os.environ.get("DEEPSEEK_API_KEY") or _doppler_secret("DEEPSEEK_API_KEY")

    jobs = []
    if openai_key:
        jobs.append(("gpt", lambda: call_openai_compatible("gpt-5", "https://api.openai.com/v1", openai_key, prompt)))
    if gemini_key:
        jobs.append(("gemini", lambda: call_gemini("gemini-3.8-flash", gemini_key, prompt)))
    if deepseek_key:
        jobs.append(("deepseek", lambda: call_openai_compatible("deepseek-chat", "https://api.deepseek.com", deepseek_key, prompt)))

    if not jobs:
        print("BLOCKED: no API keys found in env or doppler (agent-stack/prd) for OPENAI_API_KEY, GEMINI_API_KEY, DEEPSEEK_API_KEY")
        return 1

    written = []
    failed = []
    for name, fn in jobs:
        out_path = os.path.join(out_dir, f"feedback-{name}-{article_hash8}.md")
        try:
            text = fn()
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(text)
            written.append(out_path)
            print(f"OK {name}: {out_path} ({len(text)} chars)")
        except Exception as e:
            failed.append(name)
            print(f"FAIL {name}: {e}")

    print()
    if len(written) < 2:
        print("BLOCKED: fewer than 2 models returned feedback — do not proceed to the holistic rewrite on partial signal.")
        return 1
    print(f"{len(written)}/{len(jobs)} models returned feedback. Next step: feed the article + ALL {len(written)} files")
    print("to ONE drafting pass and ask for a full holistic rewrite. Do NOT transplant sentences from these")
    print("files into the article — see SKILL.md for why (structure-gate FAIL evidence, 2026-09-04).")
    return 0 if not failed else 0  # partial success (>=2 models) still proceeds


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 medium-three-model-feedback.py <article.md>")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
