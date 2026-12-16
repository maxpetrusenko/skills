#!/usr/bin/env python3
"""Automated gate + rating + auto-improve runner for Max's Medium articles.

Usage:
  python3 medium-article-audit.py <article-vN.md> [--target 8.5] [--write]

Runs the full structure gate as the authoritative check, computes a deterministic
gate-proxy rating (writingScore + trustScore + overall), maps every gate failure to
its owning subskill/stage (per medium-auto-improve), and with --write auto-applies
only the SAFE mechanical title/subtitle fixes (trailing '!', trailing source/metadata
parentheticals) before re-running the gate.

Exit 0 = gate PASS and score >= target. Exit 1 = gate FAIL or score < target
(and, with --write, still failing after the safe autofixes).

The rating here is a deterministic proxy driven by the structure gate + light prose
metrics. A full quality rating (voice, story pull, reader promise) still needs the
LLM judge; this runner's job is the gate, the score, and the auto-improve directive.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(HERE, "medium-structure-gate.py")
DEFAULT_TARGET = 8.5
BASE = 10.0

# ---- gate execution ------------------------------------------------
def run_gate(path):
    """Run the structure gate as a subprocess; return (exit_code, [fail strings], raw)."""
    p = subprocess.run([sys.executable, GATE, path], capture_output=True, text=True)
    raw = p.stdout + p.stderr
    fails = []
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("- "):
            fails.append(line[2:].strip())
    return p.returncode, fails, raw

# ---- rating rubric ------------------------------------------------
def classify(fail):
    """Map a gate-failure message to (owning_stage, trust_or_writing)."""
    f = fail.lower()
    if any(k in f for k in ("title", "subtitle")):
        return "medium-title-subtitle", "writing"
    if any(k in f for k in ("hero", "image", "overlay", "stock", "frame", "svg")):
        return "medium-images", "writing"
    # research/inline-link is more specific than the bio 'read-next' keyword, so check it first
    if any(k in f for k in ("inline citation", "citation", "inline link", "sources must be embedded")):
        return "medium-research-inline-links", "trust"
    if any(k in f for k in ("read-next", "read next", "about the author", "bio", "sources:")):
        return "medium-bio-read-next", "writing"
    if any(k in f for k in ("tldr", "antithesis", "negation", "honest", "feeling",
                            "punch", "pivot", "paragraph", "list", "repeated thesis",
                            "lazy rhetoric", "direct answer")):
        return "medium-storyline", "writing"
    return "controller", "writing"

WRITING_PENALTY = {
    "medium-title-subtitle": 1.0,
    "medium-images": 1.2,
    "medium-bio-read-next": 1.2,
    "medium-storyline": 1.0,
    "controller": 1.0,
}
TRUST_PENALTY = {
    "medium-research-inline-links": 1.6,
    "controller": 1.0,
}

NEXT_ACTION = {
    "medium-title-subtitle": "regenerate title + subtitle per medium-title-subtitle, then re-run the title eval",
    "medium-images": "re-run the image ladder for the offending image (frame -> web -> generate), recomposite overlay, re-verify",
    "medium-bio-read-next": "fix the closing footer; verify read-next returns 200; set canonical in the editor",
    "medium-research-inline-links": "one more research pass; inline-link every material claim; re-verify hard-fail classes",
    "medium-storyline": "re-pick the angle or rewrite the offending section; run the storytelling-abuse lint",
    "controller": "apply the controller-level fix and re-run the full gate",
}

def _text_words(text):
    """Real word count: strip markdown syntax (images, link URLs, headings, blockquotes, bullets, emphasis)."""
    t = text
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)           # image refs
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)       # link -> anchor text only
    t = re.sub(r"^\s*#+\s*", "", t, flags=re.M)          # heading markers
    t = re.sub(r"^\s*>\s*", "", t, flags=re.M)           # blockquote markers
    t = re.sub(r"^\s*[-*+]\s+", " ", t, flags=re.M)      # bullets
    t = re.sub(r"^[*_]\s*", "", t, flags=re.M)           # leading emphasis (subtitle *)
    t = re.sub(r"[*_`]", "", t)
    return len(re.findall(r"[A-Za-z0-9'\u2019]+", t))


def prose_metrics(text):
    """Light deterministic prose signals for the proxy rating (body prose only)."""
    wc = _text_words(text)
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    paras = [b for b in blocks if not re.match(r"^(#|>|!|-|\\*)", b)]
    short = sum(1 for p in paras if len(_text_words(p)) < 18)
    short_ratio = (short / len(paras)) if paras else 0.0
    emdash = text.count("\u2014") + text.count("\u2013")
    return wc, short_ratio, emdash

def score_from(fails, text):
    """Return (writingScore, trustScore, score) as a deterministic proxy."""
    writing = BASE
    trust = BASE
    for fail in fails:
        stage, kind = classify(fail)
        if kind == "trust":
            trust -= TRUST_PENALTY.get(stage, 1.0)
        else:
            writing -= WRITING_PENALTY.get(stage, 1.0)
    wc, short_ratio, emdash = prose_metrics(text)
    word_pen = 0.0
    if wc < 1500:
        word_pen = 1.0
    elif wc > 2000:
        word_pen = 1.0
    elif wc > 1900:
        word_pen = 0.3
    writing -= word_pen
    writing -= 0.8 if short_ratio > 0.15 else (0.4 if short_ratio > 0.10 else 0.0)
    writing -= min(1.0, emdash * 0.2)
    writing = max(0.0, round(writing, 2))
    trust = max(0.0, round(trust, 2))
    score = round(min(writing, trust), 2)
    return writing, trust, score

# ---- safe mechanical autofix (title only: trailing '!' + metadata parens) ----
def autofix_title(text):
    """Apply safe deterministic title fixes. Return (new_text, changed_bool)."""
    def _strip_trailing_junk(t):
        prev = None
        while prev != t:
            prev = t
            t = re.sub(r"!+\s*$", "", t).rstrip()
            t = re.sub(r"\s*\((?:source|sources|ICIJ|Panama|medium|brief)[^)]*\)\s*$", "", t).rstrip()
        return t

    lines = text.splitlines()
    changed = False
    for i, l in enumerate(lines):
        m = re.match(r"^\s*##\s+(\S.*?)\s*$", l)
        if not m:
            continue
        t = m.group(1)
        new = _strip_trailing_junk(t)
        if new != t:
            lines[i] = l.replace(t, new, 1)
            changed = True
        break
    return "\n".join(lines), changed

def build_directives(fails):
    out = []
    seen = []
    for fail in fails:
        stage, _ = classify(fail)
        if stage in seen:
            continue
        seen.append(stage)
        out.append({"stage": stage, "subskill": f"subskills/{stage}.md",
                    "reason": fail, "next_action": NEXT_ACTION.get(stage, "run medium-writing controller gate")})
    return out


# ---- title/subtitle repair (deterministic-safe) + LLM handoff ----
import http.client
import json
import urllib.request


def extract_title(text):
    for l in text.splitlines():
        m = re.match(r"^\s*##\s+(\S.*?)\s*$", l)
        if m:
            return m.group(1).strip()
    return ""


def extract_subtitle(text):
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if re.match(r"^\s*##\s+\S.*$", l):
            for j in range(i + 1, min(i + 4, len(lines))):
                m = re.match(r"^\s*###\s+(\S.*)$", lines[j])
                if m:
                    return m.group(1).strip()
            return ""
    return ""


def apply_title_subtitle(text, new_title, new_subtitle):
    lines = text.splitlines()
    out = []
    title_done = sub_done = False
    for l in lines:
        if not title_done and re.match(r"^\s*##\s+\S.*$", l):
            out.append("## " + new_title)
            title_done = True
            continue
        if title_done and not sub_done and re.match(r"^\s*###\s+(\S.*)$", l):
            out.append("### " + new_subtitle)
            sub_done = True
            continue
        out.append(l)
    if title_done and not sub_done and new_subtitle:
        # insert an H3 subtitle right after the title if none exists
        pos = next(i for i, ll in enumerate(out) if re.match(r"^\s*##\s+\S.*$", ll))
        out.insert(pos + 1, "### " + new_subtitle)
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def _strip_trailing_junk_title(t):
    prev = None
    while prev != t:
        prev = t
        t = re.sub(r"!+\s*$", "", t).rstrip()
        t = re.sub(r"\s*\((?:source|sources|ICIJ|Panama|medium|brief)[^)]*\)\s*$", "", t).rstrip()
    return t


def repair_title(t):
    """Deterministic, safe title repairs. Returns repaired title (refuses broken/empty)."""
    orig = t
    s = _strip_trailing_junk_title(t)
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).rstrip()  # drop trailing generic parenthetical
    for pat in (r"(?i)\s*,?\s*and here'?s why\b.*$",
                r"(?i)\s*,?\s*that'?s why\b.*$",
                r"(?i)\s*,?\s*or why\b.*$",
                r"(?i)\s*\bbecause\b.*$"):
        m = re.search(pat, s)
        if m and m.start() > 0:
            s = s[:m.start()].rstrip().rstrip(",").rstrip()
            break
    m = re.match(r"(?i)^\s*(Here's How|Here's What|This is Why|This is What)\s+(?:to\s+)?(.*)$", s)
    if m:
        s = m.group(2).strip()
    else:
        m = re.search(r"(?i)\.\s+(Here's How|Here's What|This is Why|This is What)\b.*$", s)
        if m:
            s = s[:m.start() + 1].strip()
    s = re.sub(r"\s+", " ", s).strip()
    s = _strip_trailing_junk_title(s)
    if not s or len(s) < 6:
        return orig
    return s[0].upper() + s[1:]


def repair_subtitle(s):
    """Deterministic, safe subtitle repairs (em-dash, 'honest' frame). Refuses empty."""
    if not s:
        return s
    s = re.sub(r"\s*[\u2014\u2013]\s*", ", ", s)
    s = re.sub(r"(?i)\s+honest(?:ly)?\s*", " ", s)
    s = re.sub(r"(?i)^honest(?:ly)?\s*", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def repair_deterministic(text):
    """Apply all safe deterministic title+subtitle repairs. Return (new_text, repairs)."""
    repairs = []
    new_title = repair_title(extract_title(text))
    cur_title = extract_title(text)
    if new_title and new_title != cur_title:
        repairs.append(f"title: '{cur_title}' -> '{new_title}'")
    new_sub = repair_subtitle(extract_subtitle(text))
    cur_sub = extract_subtitle(text)
    if cur_sub and new_sub and new_sub != cur_sub:
        repairs.append(f"subtitle: '{cur_sub}' -> '{new_sub}'")
    if not repairs:
        return text, repairs
    return apply_title_subtitle(text, new_title or cur_title, new_sub or cur_sub), repairs


def extract_focus(text):
    for m in re.finditer(r"^\s*>\s+(.+)$", text, re.M):
        return m.group(1).strip()
    for para in re.split(r"\n\s*\n", text):
        p = para.strip()
        if p and not p.startswith("#") and not p.startswith("*") and not p.startswith("!["):
            return p[:220]
    return ""


def llm_settings():
    base = os.environ.get("MEDIUM_LLM_BASE_URL", "").rstrip("/")
    key = os.environ.get("MEDIUM_LLM_KEY", "") or os.environ.get("OPENAI_API_KEY", "")
    model = os.environ.get("MEDIUM_LLM_MODEL", "")
    return base, key, model


def llm_available():
    base, key, model = llm_settings()
    return bool(base and key and model)


def llm_regenerate(title, subtitle, violations, focus):
    base, key, model = llm_settings()
    prompt = (
        "Rewrite a Medium title + subtitle pair to a strict spec. Rules:\n"
        "- Title = ONE clean claim. NO explanatory connective (because / and here's why / or why / that's why).\n"
        "- NO frame-opener (Here's How / Here's What / This is Why / This is What). NO trailing '!'.\n"
        "- NO parenthetical explanation. NO source/metadata tag (source brief / ICIJ / Panama / medium).\n"
        "- Include one concrete noun, number, institution, or named person.\n"
        "- Subtitle = a SEPARATE beat, 10-18 words, using exactly ONE of: contrarian negation,\n"
        "  rhythmic tease (parallel clauses that withhold), or question drift (2-3 short questions).\n"
        "- Subtitle must NOT be a summary/abstract. NO em-dash. NO 'honest'/'uncomfortable' frame.\n"
        f"Current TITLE: {title}\n"
        f"Current SUBTITLE: {subtitle or '(none)'}\n"
        f"Violations to fix: {'; '.join(violations)}\n"
        f"Article focus: {focus}\n"
        "Return ONLY valid JSON: {\"title\":\"...\",\"subtitle\":\"...\"}\n"
    )
    body = {"model": model,
            "messages": [{"role": "system", "content": prompt}],
            "temperature": 0.4}
    req = urllib.request.Request(
        base + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"]
    return json.loads(content)


def write_writer_prompt(path, title, subtitle, violations, focus):
    pf = os.path.join(os.path.dirname(os.path.abspath(path)),
                      "evals" if os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(path)), "evals")) else ".",
                      "title-subtitle-improve-prompt.md")
    os.makedirs(os.path.dirname(pf), exist_ok=True)
    with open(pf, "w", encoding="utf-8") as fh:
        fh.write("# Title + subtitle improvement task (medium-title-subtitle)\n\n")
        fh.write(f"Current TITLE: {title}\n\nCurrent SUBTITLE: {subtitle or '(none)'}\n\n")
        fh.write("Violations:\n" + "\n".join(f"- {v}" for v in violations) + "\n\n")
        fh.write(f"Article focus: {focus}\n\n")
        fh.write("Rewrite per medium-title-subtitle. Return title + subtitle matching the spec.\n")
    return pf


def run_improve(path, target):
    """Deterministic repair first, then LLM handoff for the judgment remainder, then re-run."""
    original = open(path, encoding="utf-8").read()
    cur_title = extract_title(original)
    cur_sub = extract_subtitle(original)

    new_text, repairs = repair_deterministic(original)
    if new_text != original:
        open(path, "w", encoding="utf-8").write(new_text)

    code1, fails1, _ = run_gate(path)
    title_fails = [f for f in fails1 if classify(f)[0] == "medium-title-subtitle"]

    did_llm = False
    llm_result = None
    blocked = None
    if title_fails:
        focus = extract_focus(new_text)
        if llm_available():
            try:
                llm_result = llm_regenerate(extract_title(new_text), extract_subtitle(new_text) or "",
                                            title_fails, focus)
                nt = apply_title_subtitle(new_text, llm_result.get("title") or extract_title(new_text),
                                          llm_result.get("subtitle") or extract_subtitle(new_text) or "")
                open(path, "w", encoding="utf-8").write(nt)
                did_llm = True
            except Exception as e:
                blocked = "LLM call failed: " + str(e)
        else:
            pf = write_writer_prompt(path, extract_title(new_text), extract_subtitle(new_text) or "",
                                     title_fails, focus)
            blocked = "no LLM endpoint configured (set MEDIUM_LLM_BASE_URL + MEDIUM_LLM_KEY + MEDIUM_LLM_MODEL); writer prompt saved to " + pf

    final = open(path, encoding="utf-8").read()
    code2, fails2, _ = run_gate(path)
    w2, t2, sc2 = score_from(fails2, final)

    print(f"IMPROVE {path}")
    print(f"  deterministic repairs: {repairs or '(none)'}")
    print(f"  llm:                  {'applied' if did_llm else ('blocked: ' + blocked if blocked else 'not needed')}")
    print(f"  gate:                 {'PASS' if code2 == 0 else 'FAIL (exit ' + str(code2) + ')'}")
    print(f"  score:                {sc2}  (writing {w2} / trust {t2}, target {target})")
    if fails2:
        print("  remaining gates failed:")
        for f in fails2:
            print(f"    - {f}")
    print(f"  verdict:              {'READY' if (code2 == 0 and sc2 >= target) else 'BELOW_TARGET' if sc2 < target else 'GATE_FAIL'}")
    r = {"article": os.path.basename(path),
         "deterministic_repairs": repairs,
         "llm": {"applied": did_llm, "result": llm_result, "blocked": blocked},
         "gate": {"exit": code2, "pass": code2 == 0, "fails": fails2},
         "rating": {"writingScore": w2, "trustScore": t2, "score": sc2, "target": target,
                    "met": sc2 >= target},
         "verdict": "READY" if (code2 == 0 and sc2 >= target) else "NOT_READY"}
    print("\nAUDIT_JSON=" + json.dumps(r, indent=2))
    return 0 if (code2 == 0 and sc2 >= target) else 1


def main(argv):
    ap = argparse.ArgumentParser(description="Gate + rating + auto-improve for Medium articles.")
    ap.add_argument("article")
    ap.add_argument("--target", type=float, default=DEFAULT_TARGET)
    ap.add_argument("--write", action="store_true", help="apply safe mechanical title fixes in place, then re-run")
    ap.add_argument("--improve", action="store_true", help="deterministic title/subtitle repair + LLM handoff, then re-run")
    args = ap.parse_args(argv)

    if not os.path.exists(args.article):
        print(f"FAIL: article not found: {args.article}")
        return 2

    if args.improve:
        return run_improve(args.article, args.target)

    original = open(args.article, encoding="utf-8").read()
    # Stage A: run the full gate on the current text
    code, fails, raw = run_gate(args.article)
    writing, trust, score = score_from(fails, original)
    directives = build_directives(fails)

    result = {
        "article": os.path.basename(args.article),
        "gate": {"exit": code, "pass": code == 0, "fails": fails},
        "rating": {"writingScore": writing, "trustScore": trust, "score": score,
                   "target": args.target, "met": score >= args.target},
        "directives": directives,
        "autofixed": [],
        "verdict": None,
    }

    autofixed = []
    if args.write:
        new_text, changed = autofix_title(original)
        if changed:
            with open(args.article, "w", encoding="utf-8") as fh:
                fh.write(new_text)
            autofixed.append("title: stripped trailing '!' / trailing source-metadata parenthetical(s)")
            # re-run the full gate on the fixed file
            code2, fails2, raw2 = run_gate(args.article)
            writing2, trust2, score2 = score_from(fails2, new_text)
            result["gate_after_autofix"] = {"exit": code2, "pass": code2 == 0, "fails": fails2}
            result["rating_after_autofix"] = {"writingScore": writing2, "trustScore": trust2, "score": score2,
                                              "met": score2 >= args.target}
            code, fails = code2, fails2
            writing, trust, score = writing2, trust2, score2
            result["directives"] = build_directives(fails)
        result["autofixed"] = autofixed

    gate_pass = code == 0
    met = score >= args.target
    if gate_pass and met:
        result["verdict"] = "READY"
    elif not gate_pass:
        result["verdict"] = "GATE_FAIL" + (f" (score {score})" if score < args.target else "")
    elif not met:
        result["verdict"] = "BELOW_TARGET"
    else:
        result["verdict"] = "READY"

    # Human-readable summary
    print(f"AUDIT {args.article}")
    print(f"  gate:      {'PASS' if gate_pass else 'FAIL (exit ' + str(code) + ')'}")
    print(f"  score:     {score}  (writing {writing} / trust {trust}, target {args.target})")
    if result["autofixed"]:
        print(f"  autofix:   {result['autofixed']}")
    print(f"  verdict:   {result['verdict']}")
    if fails:
        print("  gates failed:")
        for f in fails:
            print(f"    - {f}")
    if directives:
        print("  auto-improve directives:")
        for d in directives:
            print(f"    - {d['stage']} -> {d['next_action']}  ({d['reason']})")

    import json
    print("\nAUDIT_JSON=" + json.dumps(result, indent=2))
    return 0 if (gate_pass and met) else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
