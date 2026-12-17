#!/usr/bin/env python3
"""Deterministic AI-slop linter for prose and skill Markdown files.

Stdlib only. Importable and executable as a CLI.

Severity tiers:
  BLOCK (non-zero exit unless --warn-only):
    - Literal em-dash (U+2014) or en-dash (U+2013)
    - Semicolons (;) on prose surfaces (email, medium, studio, docs, x, slack, reddit, hn, bluesky, ig, sms; skipped on skill)
    - Contrast-pivot templates ("not just ..., but ...", "it's not ..., it's ...",
      "more than just ...", "This isn't X. It's Y.")
    - Sycophantic openers at start of text/paragraph ("Great point!", "Great question!",
      "Absolutely,", "Love this", "Spot on!", "That's a great question")
    - Banned AI-slop buzzwords (delve, tapestry, leverage, seamless, robust,
      elevate, game-changer, paradigm shift, holistic, underscores/underscored/underscoring,
      foster, nuanced, additionally, comprehensive, crucial, facilitate, furthermore,
      moreover, notably, pivotal, showcase, testament, ultimately, utilize)
    - Tricolon summary closers on paragraph-final sentence ("confirm/verify/ensure/deliver/check X, Y, and Z")
    - Sequential step wrappers ("From there[,] I'll", "Once that's in[,] I'll",
      "Next[,] I'll", "Finally[,] I'll")

  WARN (non-blocking by default; printed as WARN:):
    - Literal-safe buzzword warnings (landscape; noun/metaphor wedge)
    - Heuristic Rule-of-Three lists (comma-separated 3-item abstract noun/clause triads)
    - Balanced concession clauses ("While ..., ...")
    - Mic-drop closers ("And that's the point.", "That's the real takeaway.", "Full stop.")
    - Copywriter idioms ("Here's the thing:", "Let's unpack", "At the end of the day")
    - Caveat closers ("a small gap", "a minor limitation", ", sure, but")
    - Prose-rhythm checks (ONLY on email, medium, studio, docs when >= 60 words):
      comma density > 5.5/100w, marathon sentence > 38w, flat sentence rhythm
      (SD < 5.0w when >= 4 sentences), or zero short (<12w) sentence in >= 80w blocks
    - Long-form structural checks (ONLY on email, medium, studio, docs):
      conveyor-belt "I'll" starter chain (rhythm:conveyor-belt), paragraph-level
      sequential chain (discourse:sequential-chain), close-range 2-word phrase
      echoes within 40 words (rhythm:phrase-echo), and AI literary engineering
      verb phrases (style:literary-eng-verb)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

VALID_SURFACES: tuple[str, ...] = (
    "email",
    "x",
    "slack",
    "reddit",
    "hn",
    "bluesky",
    "ig",
    "sms",
    "medium",
    "studio",
    "docs",
    "skill",
)
RHYTHM_SURFACES: frozenset[str] = frozenset({"email", "medium", "studio", "docs"})
PROSE_SURFACES: frozenset[str] = frozenset(
    {
        "email",
        "medium",
        "studio",
        "docs",
        "x",
        "slack",
        "reddit",
        "hn",
        "bluesky",
        "ig",
        "sms",
    }
)

# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Finding:
    severity: str  # "BLOCK" or "WARN"
    rule: str
    line: int
    match: str
    message: str
    source: str = "<stdin>"


@dataclass
class LintResult:
    source: str
    slug: str | None
    findings: list[Finding]
    surface: str = "docs"

    @property
    def blocks(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "BLOCK"]

    @property
    def warns(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "WARN"]

    @property
    def passed(self) -> bool:
        return len(self.blocks) == 0


# ---------------------------------------------------------------------------
# Rules (BLOCK and WARN)
# ---------------------------------------------------------------------------

DASH_RE = re.compile(r"[\u2014\u2013]")
SEMICOLON_RE = re.compile(r";")
URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
HTML_ENTITY_RE = re.compile(r"&[A-Za-z0-9#]+;")

CONTRAST_PIVOT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "contrast-pivot:not-just-but",
        re.compile(r"\bnot\s+just\b[^\n.!?]{1,120},?\s+but\b", re.IGNORECASE),
    ),
    (
        "contrast-pivot:its-not-its",
        re.compile(
            r"\bit(?:'|\u2019|\s+i)s\s+not\b[^\n.!?]{1,120},\s*it(?:'|\u2019|\s+i)s\b",
            re.IGNORECASE,
        ),
    ),
    (
        "contrast-pivot:not-just-its",
        re.compile(
            r"\bnot\s+just\b[^\n.!?]{1,120},?\s*it(?:'|\u2019|\s+i)s\b",
            re.IGNORECASE,
        ),
    ),
    (
        "contrast-pivot:more-than-just",
        re.compile(r"\bmore\s+than\s+just\b", re.IGNORECASE),
    ),
    (
        "contrast-pivot:two-sentence",
        re.compile(
            r"\b(?:this|that|it)(?:(?:'|\u2019)s\s+not|\s+(?:isn(?:'|\u2019)t|is\s+not))\s+"
            r"[^.!?\n]{1,60}[.!?]\s+(?:it|that)(?:'|\u2019)s\s+",
            re.IGNORECASE,
        ),
    ),
)

SYCOPHANTIC_OPENER_RE = re.compile(
    r"^(?:\s*)((?:great\s+point|great\s+question|absolutely|love\s+this|spot\s+on)(?:[!.,]|(?=\s|$))"
    r"|that(?:'|\u2019|\s+i)s\s+a\s+great\s+question\b)",
    re.IGNORECASE,
)

BANNED_BUZZWORDS: tuple[str, ...] = (
    "delve",
    "delves",
    "delved",
    "delving",
    "tapestry",
    "tapestries",
    "leverage",
    "leverages",
    "leveraged",
    "leveraging",
    "seamless",
    "seamlessly",
    "robust",
    "robustness",
    "elevate",
    "elevates",
    "elevated",
    "elevating",
    "game-changer",
    "game-changers",
    "paradigm shift",
    "paradigm shifts",
    "holistic",
    "holistically",
    "underscores",
    "underscored",
    "underscoring",
    "foster",
    "fosters",
    "fostered",
    "fostering",
    "nuanced",
    "additionally",
    "comprehensive",
    "comprehensively",
    "crucial",
    "crucially",
    "facilitate",
    "facilitates",
    "facilitated",
    "facilitating",
    "furthermore",
    "moreover",
    "notably",
    "pivotal",
    "showcase",
    "showcases",
    "showcased",
    "showcasing",
    "testament",
    "testaments",
    "ultimately",
    "utilize",
    "utilizes",
    "utilized",
    "utilizing",
)

BANNED_BUZZWORD_RE = re.compile(
    r"\b(" + "|".join(re.escape(w) for w in BANNED_BUZZWORDS) + r")\b",
    re.IGNORECASE,
)

# WARN: Literal-safe buzzwords and narrow noun/metaphor bans ("getting wedged"/"wedged" never match).
WARN_BUZZWORD_RE = re.compile(
    r"\b(landscapes?|(?:a|the|strategic|market)\s+wedge(?!\s+(?:ban|rule|check|word|match|regex)\b))\b",
    re.IGNORECASE,
)

# BLOCK: Tricolon summary closers (evaluated on the final sentence of each paragraph).
ITEM_PHRASE = r"(?!which\b|that\b|while\b|because\b)[A-Za-z0-9_'-]+(?:\s+[A-Za-z0-9_'-]+){0,3}"
TRICOLON_CLOSER_RE = re.compile(
    rf"\b(?:confirm|verify|ensure|deliver|check)\s+{ITEM_PHRASE},\s+{ITEM_PHRASE},?\s+and\s+{ITEM_PHRASE}[.!?]?\s*$",
    re.IGNORECASE,
)

# BLOCK: Sequential step wrappers.
SEQUENTIAL_WRAPPER_RE = re.compile(
    r"\b(?:From\s+there,?\s+I(?:'|\u2019)ll|Once\s+that(?:'|\u2019)s\s+in,?\s+I(?:'|\u2019)ll|"
    r"Next,?\s+I(?:'|\u2019)ll|Finally,?\s+I(?:'|\u2019)ll)\b",
    re.IGNORECASE,
)

WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['\u2019-][A-Za-z0-9]+)*")
SENTENCE_SPLIT_RE = re.compile(
    r"(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\bvs\.)(?<!\betc\.)(?<!\bMr\.)(?<!\bDr\.)(?<=[.!?])\s+|\n+",
    re.IGNORECASE,
)

# WARN: Heuristic Rule-of-Three lists (comma-separated 3-item abstract noun/clause triads).
ABSTRACT_SUFFIX_RE = re.compile(
    r"\b[a-z]{4,}(?:tion|sion|ment|ness|ity|ance|ence|ship|ism)\b",
    re.IGNORECASE,
)
RULE_OF_THREE_RE = re.compile(
    r"\b([A-Za-z][A-Za-z0-9'-]*(?:\s+[A-Za-z][A-Za-z0-9'-]*){0,3}),\s+"
    r"([A-Za-z][A-Za-z0-9'-]*(?:\s+[A-Za-z][A-Za-z0-9'-]*){0,3}),?\s+and\s+"
    r"([A-Za-z][A-Za-z0-9'-]*(?:\s+[A-Za-z][A-Za-z0-9'-]*){0,3})\b"
)

# WARN: Balanced concession clauses ("While ..., ...").
CONCESSION_RE = re.compile(
    r"(?:^|(?<=[.!?]\s))While\s+[^\n.!?]{5,120},\s+",
    re.IGNORECASE,
)

# WARN: Mic-drop closers.
MIC_DROP_RE = re.compile(
    r"(?:\band\s+that(?:'|\u2019|\s+i)s\s+the\s+point\b[.!?]?|"
    r"\bthat(?:'|\u2019|\s+i)s\s+the\s+real\s+takeaway\b[.!?]?|"
    r"\bfull\s+stop\b[.!?]?)",
    re.IGNORECASE,
)

# WARN: Copywriter idioms.
COPYWRITER_IDIOM_RE = re.compile(
    r"(?:here(?:'|\u2019|\s+i)s\s+the\s+thing\s*:|"
    r"\blet(?:'|\u2019)s\s+unpack\b|"
    r"\bat\s+the\s+end\s+of\s+the\s+day\b)",
    re.IGNORECASE,
)

# WARN (long-form surfaces only): Conveyor-belt "I'll" starter chain.
CONVEYOR_STARTER_RE = re.compile(
    r"^(?:Then\s+|Next\s+|Once\s+[^,]+,\s+|After\s+[^,]+,\s+|In\s+[A-Za-z0-9_-]+\s+)?I(?:'|\u2019)ll\b",
    re.IGNORECASE,
)
ILL_RE = re.compile(r"\bI(?:'|\u2019)ll\b", re.IGNORECASE)
CONTRACTION_RE = re.compile(
    r"\b[A-Za-z]+(?:'|\u2019)(?:ll|re|ve|m|d|t|s)\b",
    re.IGNORECASE,
)

# Code-span, dotted-filename, and identifier masks for phrase-echo exemption.
ECHO_CODE_SPAN_RE = re.compile(r"`[^`\n]+`")
ECHO_FILENAME_RE = re.compile(
    r"\b[A-Za-z0-9_-]+\.(?:py|md|yaml|yml|json|jsonl|ts|js|sh|txt|toml|cfg|ini|html|css|sql)\b",
    re.IGNORECASE,
)
ECHO_IDENT_RE = re.compile(
    r"\b(?:[A-Za-z0-9]+_[A-Za-z0-9_]+|[a-z]+[A-Z][A-Za-z0-9]*|[A-Z][a-z0-9]+[A-Z][A-Za-z0-9]*)\b"
)
ECHO_TOKEN_RE = re.compile(r"\x00|[A-Za-z0-9]+(?:['\u2019-][A-Za-z0-9]+)*")

# WARN (long-form surfaces only): Close-range phrase echoes stopwords.
ECHO_STOPWORDS: frozenset[str] = frozenset(
    {
        "the",
        "a",
        "an",
        "to",
        "of",
        "in",
        "on",
        "for",
        "and",
        "or",
        "is",
        "are",
        "that",
        "this",
        "it",
        "we",
        "you",
        "be",
        "with",
        "as",
        "at",
        "by",
    }
)

# WARN (long-form surfaces only): AI literary engineering verb phrases.
LITERARY_VERB_RE = re.compile(
    r"\b(?:disappearing\s+silently|gracefully\s+handles?|properly\s+(?:surfaces?|reports?)|"
    r"cleanly\s+resolves?|seamlessly\s+bridges?|silently\s+fails?\s+to\s+propagate|"
    r"ensures?\s+data\s+integrity|blindly\s+overwrites?|polishing\s+the\s+wrong\s+edge)\b",
    re.IGNORECASE,
)

# WARN: Caveat closers.
CAVEAT_CLOSER_RE = re.compile(
    r"(?:\ba\s+small\s+gap\b|\ba\s+minor\s+limitation\b|,\s*sure,\s*but\b)",
    re.IGNORECASE,
)

# WARN (long-form surfaces only): Sequential sentence openers in a paragraph.
SEQUENTIAL_OPENER_RE = re.compile(
    r"^(?:First\b|Then\b|Next\b|Finally\b|Once\b|After\s+that\b|From\s+there\b)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Preprocessing (preserve line numbers)
# ---------------------------------------------------------------------------


def _blank_preserving_newlines(match: re.Match[str]) -> str:
    return "\n" * match.group(0).count("\n")


def extract_frontmatter_slug(text: str) -> str | None:
    """Return YAML frontmatter 'name:' value if present."""
    clean = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if not clean.startswith("---\n"):
        return None
    m = re.search(r"\n---\s*\n", clean[3:])
    if not m:
        return None
    fm = clean[4 : 3 + m.start()]
    nm = re.search(r"^name\s*:\s*[\"']?([A-Za-z0-9._-]+)[\"']?\s*$", fm, re.MULTILINE)
    return nm.group(1).strip() if nm else None


def infer_slug(text: str, source: str) -> str | None:
    """Infer skill slug from YAML frontmatter or skills/<slug>/SKILL.md path."""
    fm_slug = extract_frontmatter_slug(text)
    if fm_slug:
        return fm_slug
    if source and source != "<stdin>":
        p = Path(source)
        if p.name == "SKILL.md" and p.parent.name:
            return p.parent.name
    return None


def strip_non_prose(text: str) -> str:
    """Strip YAML frontmatter, HTML comments, fenced code blocks, and inline code
    while preserving line count so line numbers remain accurate."""
    out = text.removeprefix("\ufeff").replace("\r\n", "\n")

    # Strip leading YAML frontmatter.
    if out.startswith("---\n"):
        m = re.search(r"\n---\s*\n", out[3:])
        if m:
            end_idx = 3 + m.end()
            out = ("\n" * out[:end_idx].count("\n")) + out[end_idx:]

    # Strip HTML comments.
    out = re.sub(r"<!--.*?-->", _blank_preserving_newlines, out, flags=re.DOTALL)

    # Strip fenced code blocks (3 or 4 backticks).
    out = re.sub(r"````.*?````", _blank_preserving_newlines, out, flags=re.DOTALL)
    out = re.sub(r"```.*?```", _blank_preserving_newlines, out, flags=re.DOTALL)

    # Strip inline code spans.
    out = re.sub(r"`[^`\n]+`", lambda m: " " * len(m.group(0)), out)

    return out


SINGLE_QUOTED_SPAN_RE = re.compile(r"(?<![A-Za-z0-9])'[^'\n]+'(?![A-Za-z0-9])")


def _is_inside_quotes(line: str, start: int, end: int) -> bool:
    """Return True if [start:end] sits inside a double- or single-quoted string on the line."""
    before = line[:start]
    after = line[end:]
    if before.count('"') % 2 == 1 and '"' in after:
        return True
    for m in SINGLE_QUOTED_SPAN_RE.finditer(line):
        if m.start() <= start and end <= m.end():
            return True
    return False


def _strip_rhythm_noise(text: str) -> str:
    """Strip raw bracketed arrays (including nested arrays) and digit-comma-digit separators."""
    out = text
    while True:
        nxt = re.sub(r"\[[^\[\]\n]*\](?!\()", " ", out)
        if nxt == out:
            break
        out = nxt
    out = re.sub(r"(?<=\d),(?=\d)", "", out)
    return out


def _extract_paragraphs(lines: list[str]) -> list[tuple[int, int, str]]:
    """Group contiguous prose lines into (start_line, end_line, text) paragraphs."""
    paragraphs: list[tuple[int, int, str]] = []
    cur_start: int | None = None
    cur_end: int = 0
    cur_parts: list[str] = []

    def _flush() -> None:
        nonlocal cur_start, cur_end, cur_parts
        if cur_start is not None and cur_parts:
            paragraphs.append((cur_start, cur_end, " ".join(cur_parts)))
        cur_start = None
        cur_end = 0
        cur_parts = []

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or (stripped.startswith("|") and stripped.endswith("|")):
            _flush()
            continue
        cleaned = re.sub(r"^\s*(?:>\s*|[-*+]\s+|\d+\.\s+)", "", stripped)
        if not cleaned:
            _flush()
            continue
        if cur_start is None:
            cur_start = idx
        cur_end = idx
        cur_parts.append(cleaned)

    _flush()
    return paragraphs


# ---------------------------------------------------------------------------
# Core linting engine
# ---------------------------------------------------------------------------


def _lint_prose_rhythm(
    lines: list[str],
    *,
    surface: str,
    source: str,
    is_exempt: bool = False,
) -> list[Finding]:
    """WARN-only prose-rhythm and structural checks for long-form surfaces."""
    if surface not in RHYTHM_SURFACES:
        return []

    prose_lines: list[tuple[int, str]] = []
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            continue
        cleaned = re.sub(r"^\s*(?:>\s*|[-*+]\s+|\d+\.\s+)", "", stripped)
        if cleaned:
            prose_lines.append((idx, cleaned))

    if not prose_lines:
        return []

    full_prose = "\n".join(text for _, text in prose_lines)
    clean_prose = _strip_rhythm_noise(full_prose)
    words = WORD_RE.findall(clean_prose)
    word_count = len(words)

    findings: list[Finding] = []
    first_line = prose_lines[0][0]

    # Split into sentences while preserving approximate starting line numbers.
    sentences: list[tuple[int, str, int]] = []
    for line_no, text in prose_lines:
        for sent in SENTENCE_SPLIT_RE.split(text):
            s = sent.strip()
            if not s:
                continue
            wcount = len(WORD_RE.findall(_strip_rhythm_noise(s)))
            if wcount > 0:
                sentences.append((line_no, s, wcount))

    # Structural check A: Conveyor-belt "I'll" starter chain.
    conveyor_hits = [
        line_no for line_no, sent, _ in sentences if CONVEYOR_STARTER_RE.match(sent)
    ]
    ill_matches = ILL_RE.findall(full_prose)
    all_contractions = CONTRACTION_RE.findall(full_prose)
    ill_only_contractions = (
        len(ill_matches) >= 4 and len(all_contractions) == len(ill_matches)
    )
    if len(conveyor_hits) >= 3 or ill_only_contractions:
        reasons: list[str] = []
        if len(conveyor_hits) >= 3:
            reasons.append(f"{len(conveyor_hits)} sentences start with an \"I'll\" chain")
        if ill_only_contractions:
            reasons.append(
                f"\"I'll\" appears {len(ill_matches)} times and is 100% of contractions"
            )
        findings.append(
            Finding(
                severity="WARN",
                rule="rhythm:conveyor-belt",
                line=conveyor_hits[0] if conveyor_hits else first_line,
                match=f"I'll x{len(ill_matches)}",
                message=f"Conveyor-belt \"I'll\" starter chain ({'; '.join(reasons)}).",
                source=source,
            )
        )

    # Structural check A2: Paragraph-level sequential chain.
    for p_start, _p_end, p_text in _extract_paragraphs(lines):
        p_ill = len(ILL_RE.findall(p_text))
        p_sents = [s.strip() for s in SENTENCE_SPLIT_RE.split(p_text) if s.strip()]
        p_seq = sum(1 for s in p_sents if SEQUENTIAL_OPENER_RE.match(s))
        if p_ill >= 4 or p_seq >= 3:
            reasons_seq: list[str] = []
            if p_ill >= 4:
                reasons_seq.append(f"{p_ill} \"I'll\" matches in one paragraph")
            if p_seq >= 3:
                reasons_seq.append(f"{p_seq} sequential sentence openers in one paragraph")
            findings.append(
                Finding(
                    severity="WARN",
                    rule="discourse:sequential-chain",
                    line=p_start,
                    match=f"I'll x{p_ill}, seq x{p_seq}",
                    message=f"Paragraph-level sequential chain ({'; '.join(reasons_seq)}).",
                    source=source,
                )
            )

    # Structural check B: Close-range 2-word non-stopword phrase echoes (within 40 words).
    # Mask backticked code spans, dotted filenames, snake_case, and camelCase/PascalCase
    # identifiers first using a barrier sentinel (\x00) so masked tokens never bridge neighbors.
    tokens: list[tuple[str | None, int]] = []
    for line_no, text in prose_lines:
        masked = ECHO_CODE_SPAN_RE.sub(" \x00 ", text)
        masked = ECHO_FILENAME_RE.sub(" \x00 ", masked)
        masked = ECHO_IDENT_RE.sub(" \x00 ", masked)
        for m in ECHO_TOKEN_RE.finditer(masked):
            tok = m.group(0)
            if tok == "\x00":
                tokens.append((None, line_no))
            else:
                tokens.append((tok.lower().replace("\u2019", "'"), line_no))

    last_seen: dict[tuple[str, str], int] = {}
    reported_echoes: set[tuple[str, str]] = set()
    for i in range(len(tokens) - 1):
        w1, line1 = tokens[i]
        w2, _ = tokens[i + 1]
        if w1 is None or w2 is None or w1 in ECHO_STOPWORDS or w2 in ECHO_STOPWORDS:
            continue
        bigram = (w1, w2)
        prev_idx = last_seen.get(bigram)
        if prev_idx is not None and (i - prev_idx) <= 40 and bigram not in reported_echoes:
            phrase = f"{w1} {w2}"
            findings.append(
                Finding(
                    severity="WARN",
                    rule="rhythm:phrase-echo",
                    line=line1,
                    match=phrase,
                    message=(
                        f"Close-range phrase echo: {phrase!r} repeated within "
                        f"{i - prev_idx} words (threshold <= 40)."
                    ),
                    source=source,
                )
            )
            reported_echoes.add(bigram)
        last_seen[bigram] = i

    # Structural check C: AI literary engineering verb phrases.
    for line_no, text in prose_lines:
        for m in LITERARY_VERB_RE.finditer(text):
            if is_exempt and _is_inside_quotes(text, m.start(), m.end()):
                continue
            snippet = m.group(0).strip()
            findings.append(
                Finding(
                    severity="WARN",
                    rule="style:literary-eng-verb",
                    line=line_no,
                    match=snippet,
                    message=f"AI literary engineering verb phrase (prefer literal verb): {snippet!r}",
                    source=source,
                )
            )

    if word_count < 60:
        return findings

    # 1. Comma density > 5.5 / 100w (computed after stripping bracketed arrays & digit commas).
    comma_count = clean_prose.count(",")
    commas_per_100w = (comma_count / word_count) * 100.0
    if commas_per_100w > 5.5:
        findings.append(
            Finding(
                severity="WARN",
                rule="rhythm:comma-density",
                line=first_line,
                match=f"{commas_per_100w:.1f}/100w",
                message=(
                    f"High comma density ({commas_per_100w:.1f} per 100w; "
                    f"{comma_count} commas in {word_count} words, threshold > 5.5)."
                ),
                source=source,
            )
        )

    # 2. Marathon sentence > 38 words.
    for line_no, sent, wcount in sentences:
        if wcount > 38:
            snippet = sent[:80] + ("..." if len(sent) > 80 else "")
            findings.append(
                Finding(
                    severity="WARN",
                    rule="rhythm:marathon-sentence",
                    line=line_no,
                    match=snippet,
                    message=f"Marathon sentence ({wcount} words, threshold > 38): {snippet!r}",
                    source=source,
                )
            )

    sent_lengths = [wcount for _, _, wcount in sentences]

    # 3a. Flat sentence rhythm (SD < 5.0w when >= 4 sentences).
    if len(sent_lengths) >= 4:
        mean_w = sum(sent_lengths) / len(sent_lengths)
        var = sum((n - mean_w) ** 2 for n in sent_lengths) / len(sent_lengths)
        stdev_w = math.sqrt(var)
        if stdev_w < 5.0:
            findings.append(
                Finding(
                    severity="WARN",
                    rule="rhythm:flat-cadence",
                    line=first_line,
                    match=f"SD={stdev_w:.2f}w",
                    message=(
                        f"Flat sentence rhythm (SD={stdev_w:.2f}w across "
                        f"{len(sent_lengths)} sentences, threshold < 5.0w)."
                    ),
                    source=source,
                )
            )

    # 3b. Zero short (<12w) sentence in >= 80w blocks.
    if word_count >= 80 and sent_lengths and all(n >= 12 for n in sent_lengths):
        findings.append(
            Finding(
                severity="WARN",
                rule="rhythm:no-short-sentence",
                line=first_line,
                match=f"min={min(sent_lengths)}w",
                message=(
                    f"No short sentence (<12w) in {word_count}-word block "
                    f"(shortest sentence is {min(sent_lengths)} words)."
                ),
                source=source,
            )
        )

    return findings


def lint_text(
    text: str,
    *,
    slug: str | None = None,
    exempt_slugs: Iterable[str] = (),
    source: str = "<stdin>",
    surface: str = "docs",
) -> LintResult:
    """Lint prose text and return a LintResult with BLOCK and WARN findings."""
    resolved_surface = surface.strip().lower() if surface else "docs"
    if resolved_surface not in VALID_SURFACES:
        raise ValueError(
            f"Unsupported surface {surface!r}; expected one of {', '.join(VALID_SURFACES)}"
        )

    resolved_slug = slug if slug is not None else infer_slug(text, source)
    exempt_set = {s.strip().lower() for s in exempt_slugs if s and s.strip()}
    is_exempt = bool(resolved_slug and resolved_slug.lower() in exempt_set)

    prose = strip_non_prose(text)
    lines = prose.split("\n")
    findings: list[Finding] = []

    # Track paragraph boundaries for sycophantic openers.
    prev_blank = True

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            prev_blank = True
            continue

        is_table = stripped.startswith("|") and stripped.endswith("|")
        is_heading = stripped.startswith("#")

        # 1. BLOCK: Em-dash / en-dash (always enforced, even for exempt slugs).
        for m in DASH_RE.finditer(line):
            ch = m.group(0)
            name = "em-dash" if ch == "\u2014" else "en-dash"
            findings.append(
                Finding(
                    severity="BLOCK",
                    rule=f"dash:{name}",
                    line=idx,
                    match=ch,
                    message=f"Literal {name} ({repr(ch)}) is banned.",
                    source=source,
                )
            )

        # 1b. BLOCK: Semicolons on prose surfaces (skip skill surface, tables, URLs, HTML entities).
        if resolved_surface in PROSE_SURFACES and not is_table:
            semi_line = URL_RE.sub(lambda m: " " * len(m.group(0)), line)
            semi_line = HTML_ENTITY_RE.sub(lambda m: " " * len(m.group(0)), semi_line)
            for m in SEMICOLON_RE.finditer(semi_line):
                if is_exempt and _is_inside_quotes(semi_line, m.start(), m.end()):
                    continue
                findings.append(
                    Finding(
                        severity="BLOCK",
                        rule="semicolon",
                        line=idx,
                        match=";",
                        message="Semicolon ';' is banned on prose surfaces (split into two sentences).",
                        source=source,
                    )
                )

        # 2. BLOCK: Sycophantic openers at start of text/paragraph.
        if prev_blank and not is_heading and not is_table:
            check_line = re.sub(r"^\s*(?:>\s*|[-*+]\s+|\d+\.\s+)", "", line)
            m = SYCOPHANTIC_OPENER_RE.match(check_line)
            if m and not (is_exempt and _is_inside_quotes(check_line, m.start(1), m.end(1))):
                findings.append(
                    Finding(
                        severity="BLOCK",
                        rule="sycophantic-opener",
                        line=idx,
                        match=m.group(1).strip(),
                        message=f"Sycophantic opener at paragraph start: {m.group(1).strip()!r}",
                        source=source,
                    )
                )

        # 3. BLOCK: Contrast-pivot templates (skip quoted examples on all surfaces).
        for rule_name, pattern in CONTRAST_PIVOT_PATTERNS:
            for m in pattern.finditer(line):
                if _is_inside_quotes(line, m.start(), m.end()):
                    continue
                snippet = m.group(0).strip()[:80]
                findings.append(
                    Finding(
                        severity="BLOCK",
                        rule=rule_name,
                        line=idx,
                        match=snippet,
                        message=f"Contrast-pivot template ({rule_name}): {snippet!r}",
                        source=source,
                    )
                )

        # 4. BLOCK: Banned AI-slop buzzwords (exempt for --exempt-slug, e.g. unslop).
        if not is_exempt:
            for m in BANNED_BUZZWORD_RE.finditer(line):
                word = m.group(1)
                findings.append(
                    Finding(
                        severity="BLOCK",
                        rule="banned-buzzword",
                        line=idx,
                        match=word,
                        message=f"Banned AI-slop buzzword: {word!r}",
                        source=source,
                    )
                )
            for m in WARN_BUZZWORD_RE.finditer(line):
                word = m.group(1)
                findings.append(
                    Finding(
                        severity="WARN",
                        rule="warn-buzzword",
                        line=idx,
                        match=word,
                        message=f"Buzzword (verify literal use): {word!r}",
                        source=source,
                    )
                )

        # 4c. BLOCK: Sequential step wrappers.
        if not is_table and not is_heading:
            for m in SEQUENTIAL_WRAPPER_RE.finditer(line):
                if is_exempt and _is_inside_quotes(line, m.start(), m.end()):
                    continue
                snippet = m.group(0).strip()
                findings.append(
                    Finding(
                        severity="BLOCK",
                        rule="sequential-step-wrapper",
                        line=idx,
                        match=snippet,
                        message=f"Sequential step wrapper: {snippet!r}",
                        source=source,
                    )
                )

        # 5. WARN: Heuristic Rule-of-Three lists.
        if not is_table and not is_heading:
            for m in RULE_OF_THREE_RE.finditer(line):
                items = (m.group(1), m.group(2), m.group(3))
                abstract_hits = sum(1 for item in items if ABSTRACT_SUFFIX_RE.search(item))
                multi_word_hits = sum(1 for item in items if len(item.split()) >= 2)
                if abstract_hits >= 2 or (abstract_hits >= 1 and multi_word_hits >= 2):
                    if is_exempt and _is_inside_quotes(line, m.start(), m.end()):
                        continue
                    snippet = m.group(0).strip()[:80]
                    findings.append(
                        Finding(
                            severity="WARN",
                            rule="rule-of-three",
                            line=idx,
                            match=snippet,
                            message=f"Heuristic Rule-of-Three triad: {snippet!r}",
                            source=source,
                        )
                    )

        # 6. WARN: Balanced concession clauses ("While ..., ").
        if not is_table and not is_heading:
            check_line = re.sub(r"^\s*(?:>\s*|[-*+]\s+|\d+\.\s+)", "", line)
            for m in CONCESSION_RE.finditer(check_line):
                if is_exempt and _is_inside_quotes(check_line, m.start(), m.end()):
                    continue
                snippet = m.group(0).strip()[:80]
                findings.append(
                    Finding(
                        severity="WARN",
                        rule="balanced-concession",
                        line=idx,
                        match=snippet,
                        message=f"Balanced concession clause: {snippet!r}",
                        source=source,
                    )
                )

        # 7. WARN: Mic-drop closers.
        for m in MIC_DROP_RE.finditer(line):
            if is_exempt and _is_inside_quotes(line, m.start(), m.end()):
                continue
            snippet = m.group(0).strip()
            findings.append(
                Finding(
                    severity="WARN",
                    rule="mic-drop-closer",
                    line=idx,
                    match=snippet,
                    message=f"Mic-drop closer: {snippet!r}",
                    source=source,
                )
            )

        # 8. WARN: Copywriter idioms.
        for m in COPYWRITER_IDIOM_RE.finditer(line):
            if is_exempt and _is_inside_quotes(line, m.start(), m.end()):
                continue
            snippet = m.group(0).strip()
            findings.append(
                Finding(
                    severity="WARN",
                    rule="copywriter-idiom",
                    line=idx,
                    match=snippet,
                    message=f"Copywriter idiom: {snippet!r}",
                    source=source,
                )
            )

        # 9. WARN: Caveat closers.
        if not is_table and not is_heading:
            for m in CAVEAT_CLOSER_RE.finditer(line):
                if is_exempt and _is_inside_quotes(line, m.start(), m.end()):
                    continue
                snippet = m.group(0).strip()
                findings.append(
                    Finding(
                        severity="WARN",
                        rule="caveat-closer",
                        line=idx,
                        match=snippet,
                        message=f"Caveat closer: {snippet!r}",
                        source=source,
                    )
                )

        prev_blank = False

    # 4b. BLOCK: Tricolon summary closers on the final sentence of each paragraph.
    for _p_start, p_end, p_text in _extract_paragraphs(lines):
        p_sents = [s.strip() for s in SENTENCE_SPLIT_RE.split(p_text) if s.strip()]
        if not p_sents:
            continue
        final_sent = p_sents[-1]
        for m in TRICOLON_CLOSER_RE.finditer(final_sent):
            if is_exempt and _is_inside_quotes(final_sent, m.start(), m.end()):
                continue
            snippet = m.group(0).strip()[:80]
            findings.append(
                Finding(
                    severity="BLOCK",
                    rule="tricolon-summary-closer",
                    line=p_end,
                    match=snippet,
                    message=f"Tricolon summary closer: {snippet!r}",
                    source=source,
                )
            )

    findings.extend(
        _lint_prose_rhythm(
            lines,
            surface=resolved_surface,
            source=source,
            is_exempt=is_exempt,
        )
    )

    return LintResult(
        source=source,
        slug=resolved_slug,
        findings=findings,
        surface=resolved_surface,
    )


def lint_file(
    path: Path,
    *,
    slug: str | None = None,
    exempt_slugs: Iterable[str] = (),
    surface: str = "docs",
) -> LintResult:
    """Read a UTF-8 file and lint its contents."""
    text = path.read_text(encoding="utf-8")
    return lint_text(
        text,
        slug=slug,
        exempt_slugs=exempt_slugs,
        source=str(path),
        surface=surface,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deterministic AI-slop linter (BLOCK + WARN checks)."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help="File(s) to lint. Omit or pass '-' to read from stdin.",
    )
    parser.add_argument(
        "--slug",
        default=None,
        help="Explicit skill slug for stdin or single-file runs.",
    )
    parser.add_argument(
        "--exempt-slug",
        action="append",
        dest="exempt_slugs",
        default=[],
        help="Exempt slug from banned-buzzword checks (repeatable, e.g. --exempt-slug unslop).",
    )
    parser.add_argument(
        "--surface",
        choices=VALID_SURFACES,
        default="docs",
        help="Target prose surface (default: docs). Rhythm WARNs run only on email, medium, studio, docs.",
    )
    parser.add_argument(
        "--warn-only",
        action="store_true",
        help="Always exit 0 even when BLOCK findings are present.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit machine-readable JSON output.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    exempt_slugs: list[str] = []
    for raw in args.exempt_slugs:
        for part in raw.split(","):
            if part.strip():
                exempt_slugs.append(part.strip())

    results: list[LintResult] = []
    targets = args.paths if args.paths else ["-"]

    for target in targets:
        if target == "-":
            text = sys.stdin.read()
            results.append(
                lint_text(
                    text,
                    slug=args.slug,
                    exempt_slugs=exempt_slugs,
                    source="<stdin>",
                    surface=args.surface,
                )
            )
        else:
            p = Path(target)
            if not p.is_file():
                print(f"ERROR: file not found: {target}", file=sys.stderr)
                return 2
            results.append(
                lint_file(
                    p,
                    slug=args.slug if len(targets) == 1 else None,
                    exempt_slugs=exempt_slugs,
                    surface=args.surface,
                )
            )

    total_blocks = sum(len(r.blocks) for r in results)
    total_warns = sum(len(r.warns) for r in results)

    if args.as_json:
        payload = {
            "ok": total_blocks == 0,
            "block_count": total_blocks,
            "warn_count": total_warns,
            "results": [
                {
                    "source": r.source,
                    "slug": r.slug,
                    "surface": r.surface,
                    "ok": r.passed,
                    "block_count": len(r.blocks),
                    "warn_count": len(r.warns),
                    "findings": [asdict(f) for f in r.findings],
                }
                for r in results
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        for r in results:
            for f in r.findings:
                print(f"{f.severity}: {f.source}:{f.line}: [{f.rule}] {f.message}")
        if total_blocks == 0 and total_warns == 0:
            print(f"OK: {len(results)} file(s) clean (0 BLOCK, 0 WARN)")
        else:
            print(
                f"SUMMARY: {len(results)} file(s), {total_blocks} BLOCK, {total_warns} WARN"
            )

    if total_blocks > 0 and not args.warn_only:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
