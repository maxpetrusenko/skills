#!/usr/bin/env python3
"""Anti-slop self-check for article prose (Max's source-of-truth pipeline).

Usage: python3 anti_slop_check.py <path-to-article.md>

Replicates the no-ai-slop checks from medium-automation/api/src/lib/no-ai-slop.js
(upstream github.com/petergyang/no-ai-slop) plus the writer-contract counts
(direct-answer blocks, not-but clusters, glue pivots, short standalone
paragraphs, short-sentence ratio), and emits JSON with sha256 + word counts
needed for writer-note YAML. Pure stdlib, runs anywhere.
"""
import hashlib
import json
import re
import sys

PATTERNS = [
    ("binary_contrast", r"\b(?:this|it|the (?:question|point|problem|answer))\s+(?:isn't|is not|wasn't|was not)\b[\s\S]{0,100}\b(?:it is|it's|that is|that's)\b|\bnot\s+(?:just|only)\b[^.!?\n]{0,120}\bbut\b"),
    ("throat_clearing", r"(?:^|[.!?]\s+)(?:here's the thing|here is the thing|here's what i mean|let me be clear|i'll be honest|the uncomfortable truth is)"),
    ("faux_insight", r"\b(?:this is the part most people skip|what most people get wrong|here's what nobody tells you|the part everyone misses)\b"),
    ("colon_reveal", r"\b(?:the detail that makes it work|the best part|the real point|the key insight|the takeaway)\s*:\s*[a-z]"),
    ("superficial_analysis", r",\s*(?:highlighting|underscoring|reflecting|showcasing)\b"),
    ("importance_puffery", r"\b(?:stands as a testament|marks a pivotal moment|plays a vital role|solidifies (?:its|the) position|underscores its significance)\b"),
    ("weasel_attribution", r"\b(?:experts agree|industry reports suggest|many argue|widely regarded as|studies show)\b"),
    ("rhetorical_setup", r"\b(?:what if i told you|think about it|plot twist)\s*[:?]"),
    ("summary_recap", r"(?:^|\n\s*\n)(?:in conclusion|ultimately|overall)\b"),
]
STOCK = r"\b(?:delve|leverage|utilize|robust|cutting-edge|paradigm shift|game[ -]?changer|tapestry|transformative|elevate|supercharge|ever-evolving|unlock)\b"
GLUE = r"\b(The point is|This is why|That's why|Which is why|Which explains why|Here's the thing|Here is the thing|What matters is|That's the thing|In conclusion|Ultimately|Overall,|Let me be clear|I'll be honest)\b"
DIRECT = r"Direct answer:|TL;DR|TLDR"
WORD_RE = r"[A-Za-z0-9][A-Za-z0-9'’\-]*"

# --- Max's permanent bans (2026-08-24): interview-artifact framing, meta-lines,
# --- antithesis density, stacked word-intensification. Durable rules, not
# --- one-off edits. The writer must also read the manual-scan note in
# --- SKILL.md: antithesis/word-intensity are DENSITY signals (structural
# --- keepers are allowed), while interview/meta refs are absolute.
SOURCE_FRAMING = r"\b(?:this interview|the interview|in this interview|in the interview|this transcript|the transcript|in the video|the video|this video|the conversation|this conversation|the source|this source|the podcast|the episode|this episode|the host|the presenter|the creator|the channel|the interviewee|the film|the documentary|the author|the speaker|the guest|the narrator|Sam Corcos|Chris Williamson|Modern Wisdom)\b"
META = r"\b(?:the line worth keeping|the takeaway line|name it the|name it:|name this|the heading already names|this is the line|the line that matters|worth keeping|the clickable version is obvious|the headline is mostly|the headline is faster|the phrase arrives already|here's the surprising part|the surprising part|the point of this|this is the part where)\b"
# Labeled-frame openers (2026-09-04, Max: "here is another issue of wording i hate" --
# three real hits in the $730B article: "The practical stance is not to refuse the
# tool.", "The useful thing to come out of it:", "The hardest thing to accept is").
# Distinct from META (which is about the article announcing its own good lines) and
# from unslop's "fancy is"/"abstract metaphor nouns" (different word classes entirely).
# This is a vague noun used as scaffolding before the actual claim -- say the claim.
FRAME_OPENER = r"\bthe (?:key|main|important|real|only|best|worst|whole|surprising|interesting) (?:takeaway|lesson|point|question|answer|thing|part|move) (?:is|was|to)\b"
ANTITHESIS = [
    r"\b(?:not just|isn't just|no longer just|not only)\b[^.!?]{0,90}\b(?:but|it's|it is|you get)\b",
    r"\b(?:sounds like|reads like|feels like|looks like)\b[^.!?]{0,80}\b(?:but|yet|instead|really|usually|when really)\b",
    r"\b(?:breaks the law|follows the rules|follows the process|breaks the process)\b[^.!?]{0,60}\b(?:hides|is (?:visible|harder|easier)|harder to see)\b",
    r"\b(?:the easy version|the harder version|the easy way|the hard way)\b",
    r"\b(?:at the system level|at the working level|at the top|at the bottom)\b",
    r"\b(?:feedback loop is shorter|excuse loop|feedback loop|excuse loop)\b",
    r"\b(?:is an ownership story|is a technology story|technology story|ownership story)\b",
]
APHORISM = r"^[^#>\n]{0,30}(?:version of|becomes the product|can be (?:[a-z]+ )?(?:faster|stupider|smarter)|packet loss|stupider)"


def narrative_prose(content):
    t = re.sub(r"```[\s\S]*?```", "", content)
    t = re.sub(r"^[ \t]*>.*$", "", t, flags=re.M)
    t = re.sub(r"“[^”]*”|\"[^\"]*\"", "", t)
    return t


def stacked_short_sentences(text):
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", re.sub(r"https?://\S+", "", text)) if s.strip()]
    run = 0
    for s in sents:
        n = len(re.findall(WORD_RE, s))
        run = run + 1 if n > 0 and n <= 5 else 0
        if run >= 3:
            return True
    return False


def count_antithesis(text):
    """Heuristic density signal for contrast/reversal beats, NOT an absolute ban.

    structural keepers (e.g. 'Money exists at the system level. Permission is
    scarce at the working level.') are allowed to remain; a high count flags
    that the rhetorician heard the pattern enough to anticipate it. Authoritative
    verdict is the manual-scan note in SKILL.md.
    """
    total = 0
    for pat in ANTITHESIS:
        total += len(re.findall(pat, text, re.I))
    return total


def count_aphorisms(content):
    """Count single punch-line aphorisms (stacked 'version of' / 'can be' /
    'becomes the' quotability). flag when 3+ so quotability isn't manufactured.
    Splits on sentence boundaries (not line starts) so beats stacked inside a
    paragraph are caught, matching how reviewers actually see them.
    """
    text = narrative_prose(content)
    total = 0
    for s in re.split(r"(?<=[.!?])\s+", text):
        s = s.strip()
        if not s or len(re.findall(WORD_RE, s)) > 14:
            continue
        if re.match(APHORISM, s):
            total += 1
    return total


def check(path):
    content = open(path, encoding="utf-8").read()
    text = narrative_prose(content)

    res = {
        "path": path,
        "sha256": hashlib.sha256(content.encode()).hexdigest(),
        "word_count_total": len(re.findall(r"\S+", content)),
    }
    body_lines = [l for l in content.splitlines() if l.strip() and not l.startswith("#")]
    res["word_count_body"] = len(re.findall(r"\S+", "\n".join(body_lines)))

    res["em_dashes"] = len(re.findall(r"—", content))
    res["direct_answer_blocks"] = len(re.findall(DIRECT, content, re.I))
    # corrective-cadence branches: "not just/only X but Y" + "isn't X; it is Y"
    # + comma-not ("X is Y, not Z") + semicolon contrast ("X is real; Y is not")
    # + "The lesson isn't X. It's Y" paragraph-level pivot
    res["not_but_count"] = len(re.findall(PATTERNS[0][1], content, re.I)) + len(
        re.findall(
            r",\s+not\s+(?:a|an|the|just|only|about|that|what)\b"
            r"|\bisn't\s+[^.;!?]{1,60};\s+it\s+is\b"
            r"|;\s+[^.!?]{1,50}\s+is not\b[^.!?]{0,20}\."
            r"|\bisn't\s+[^.!?]{1,70}\.\s+(?:it's|it is|that's|that is)\b",
            content,
            re.I,
        )
    )
    res["glue_pivots"] = len(re.findall(GLUE, content, re.I))
    res["stock_language"] = len(re.findall(STOCK, text, re.I))
    res["stacked_short_sentences"] = stacked_short_sentences(text)

    # Max's permanent bans (2026-08-24)
    res["source_framing_refs"] = len(re.findall(SOURCE_FRAMING, content, re.I))
    res["interview_refs"] = res["source_framing_refs"]
    res["meta_lines"] = len(re.findall(META, content, re.I))
    res["frame_openers"] = len(re.findall(FRAME_OPENER, content, re.I))
    res["antithesis_beats"] = count_antithesis(text)
    res["stacked_aphorisms"] = count_aphorisms(content)

    short_standalone = short_total = total = 0
    for p in [p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()]:
        if p.startswith("#"):
            continue
        sents = [s for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()]
        total += len(sents)
        counts = [len(re.findall(WORD_RE, s)) for s in sents]
        short_total += sum(1 for n in counts if n <= 5)
        if len(sents) == 1 and counts and counts[0] <= 5:
            short_standalone += 1
    res["short_standalone_paragraphs"] = short_standalone
    res["short_sentence_ratio_pct"] = round(100 * short_total / max(total, 1), 1)

    issues = [name for name, pat in PATTERNS if re.search(pat, text, re.I)]
    if res["stock_language"] >= 2:
        issues.append("stock_language")
    if res["em_dashes"] > 2:
        issues.append("decorative_em_dash")
    if res["stacked_short_sentences"]:
        issues.append("stacked_short_sentences")
    if res["source_framing_refs"] > 0:
        issues.append("source_framing")
        issues.append("interview_framing")
    if res["meta_lines"] > 0:
        issues.append("meta_line")
    if res["frame_openers"] > 0:
        issues.append("frame_opener")
    if res["antithesis_beats"] > 8:
        issues.append("antithesis_density")
    if res["stacked_aphorisms"] >= 3:
        issues.append("word_intensity")
    res["issues"] = issues

    print(json.dumps(res, indent=2))
    return res


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv) > 1 else "article-v1.md")
