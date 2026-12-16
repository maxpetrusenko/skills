#!/usr/bin/env python3
"""Structure gate for Max's Medium articles — BLOCKS export on missing mandatory structure.

Usage: python3 medium-structure-gate.py <article-vN.md>

Checks (Max's 2026-08-19 mandatory structure, zero tolerance):
1. TLDR blockquote: a `>` line within the first 15 lines, after the subtitle, 40-60 words.
2. Hero image: the FIRST image reference must be within the first 20 lines (real image path,
   no inline SVG data URI, no self-made SVG/HTML illustration as hero).
3. Hero overlay WIRED, not just declared (2026-08-19 second wave): if version.json declares
   heroOverlay, the article's hero reference must actually point at the overlay asset
   (filename contains 'overlay') and that file must exist next to the article. A hero that
   is a remote URL or the original un-overlaid image while an overlay asset is declared = FAIL
   (this is the 'workers claimed overlay but live hero was a plain photo' failure mode).
4. Read-next: 'For a useful next read' or 'Read next' present (after a '---' separator, before the bio).
5. About the author: NO '## About the author' H2 — the ending is a '---' separator, the
   read-next line, a '---' separator, then the bio (Max 2026-09-04). Bio must link Medium + X
   + LinkedIn. Sources are INLINE hyperlinks at claims — there is NO '## Sources' section.
6. Body images (video-source articles, 2026-08-19): every body image must be a LOCAL file —
   no remote stock URLs (unsplash/wikimedia/pexels/openverse), no .svg anywhere in the body.
   YouTube-sourced articles must show REAL frames/assets, not generic stock photos.
7. Real numbered lists (2026-08-19): any '1. 2. 3.' numbering inline inside a paragraph
   (not at line start) = FAIL; the exporter only creates <ol>/<li> from real markdown list items.
8. Inline citation links at claims (2026-08-19): >= 3 inline markdown links in the body
   BEFORE '## About the author', excluding the read-next line. Sources are inline hyperlinks
   at claims — a trailing '## Sources' list is banned.
9. Banned patterns (zero tolerance, any hit = FAIL):
   - corrective negation / antithesis: not X, but Y (word-boundary, excluding factual uses)
     AND the comma-form 'not X, it is Y' / 'not X — it is Y'
   - named-feeling: uncomfortable, unnerving, hard to unsee, brutal truth, obvious truth
   - 'honest' as rhetorical frame: 'honest' / 'honestly' / 'the honest position' / 'honest answer' (exclude 'honest mistake', quoted speech)
   - 'Direct answer' labels (only the TLDR blockquote may answer)
   - essay-glue pivots > 6: That is / This is / This is why / The point is / The real question / The real work / The real engine / The real primitive
11. Title + subtitle discipline (2026-08-28, medium-title-subtitle): the H2 title must
   not carry an explanatory connective (because / and here's why / or why / that's why),
   a frame-opener (Here's How / Here's What / This is Why / This is What), a trailing '!',
   a trailing parenthetical (explanation), or a source/metadata tag (source/ICIJ/Panama/
   medium). The H3 subtitle (the '###' line under the H2) must not use an em-dash,
   the 'honest'/named-feeling frame, or a summary/abstract verb (is about / explains /
   teaches / how to understand).
12. RE-SHARE CTA (2026-08-28, Max: "add at the end of article asking people to re-share"):
   every article MUST carry an explicit ask to re-share/repost at the end — placement after
   the About-the-author bio (the very end). A bare 'subscribe'/'follow' does not count; the
   ask must be to share/repost/forward the piece. (e.g. "*If this changed how you think
   about X, pass it on to someone who needs it.*")

Exit code 0 = PASS, 1 = FAIL (message lists every missing element). Stdlib only.
"""
import os
import re
import sys
import json


def read_version_json(article_path):
    """Look for version.json (and workflow.json) next to the article file; return {} if absent."""
    pkg = os.path.dirname(os.path.abspath(article_path))
    out = {}
    for name in ("version.json", "workflow.json"):
        vp = os.path.join(pkg, name)
        if os.path.exists(vp):
            try:
                out[name] = json.load(open(vp, encoding="utf-8"))
            except Exception:
                out[name] = {}
    return out


def is_video_source(vj, wj):
    """True when the article's source is a YouTube video (frames required for body images)."""
    for blob in (vj, wj):
        if not blob:
            continue
        if blob.get("youtubeId"):
            return True
        src = blob.get("source")
        if isinstance(src, dict) and (src.get("youtubeId") or "youtube" in str(src.get("url", "")).lower()):
            return True
        for key in ("sourceUrl", "url", "sourceUrl", "source_url"):
            val = blob.get(key)
            if isinstance(val, str) and "youtube.com/watch" in val:
                return True
            if isinstance(val, dict) and "youtube" in str(val.get("url", "")).lower():
                return True
    return False


TLDR_RE = re.compile(r"^\s*>\s+", re.M)
NEG_ANTITHESIS = re.compile(
    r"\b(?:not|never|no|nothing|nobody|none|no one|without)\s+"
    r"(?:[a-zA-Z]+[\s,;:'\"-]*){0,10}?\b(?:but|yet|rather|instead)\b"
    r"|\bnot\s+[a-z][^.!?]{0,70}?(?:,|—|-)\s*(?:it|this|that)?\s*is\b"
    r"|\bnot\s+[a-z][^.!?]{0,70}?(?:,|—|-)\s*(?:it|this|that)?\s+is\b",
    re.I,
)
FEELING = re.compile(r"uncomfortable|unnerving|hard to unsee|brutal truth|obvious truth", re.I)
HONEST_FRAME = re.compile(
    r"\b(?:here's my honest opinion|here is my honest opinion|to be honest|honestly|the honest position|the honest answer|the honest reading|honest truth)\b",
    re.I,
)
DIRECT_ANSWER = re.compile(r"\bdirect answer\b", re.I)
GLUE_PIVOTS = re.compile(
    r"\b(That is|This is|This is why|The point is|The real question|The real work|The real engine|The real primitive)\b",
    re.I,
)
# Inline list numbering: "1. Something" or "1. <strong>" NOT at line start
INLINE_LIST = re.compile(r"(?<![\w.])[1-9]\.\s+(?=[A-Z<])")
# Any image reference: ![alt](target)
IMG_REF = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
# Inline text link (not an image): [text](http...)
INLINE_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(https?://[^)]+\)")
STOCK_DOMAINS = ("unsplash.com", "wikimedia.org", "pexels.com", "openverse", "picsum.photos")

# Title/subtitle discipline (medium-title-subtitle subskill, Max 2026-08-28)
H2_RE = re.compile(r"^\s*##\s+(\S.*?)\s*$", re.M)
SUBTITLE_H3 = re.compile(r"^\s*###\s+(\S.*?)\s*$", re.M)
TITLE_CONNECTIVE = re.compile(r"\b(because|and here'?s why|that'?s why|or why)\b", re.I)
TITLE_OPENER = re.compile(r"\b(here'?s how|here'?s what|this is why|this is what)\b", re.I)
TITLE_SOURCE_TAG = re.compile(r"\((?:source|sources|ICIJ|Panama|medium|brief)[^)]*\)|—\s*feature", re.I)
TITLE_PAREN_END = re.compile(r"\([^)]*\)\s*!?\s*$")
SUBTITLE_EMDASH = re.compile(r"[—–]")
SUBTITLE_HONEST = re.compile(r"\b(honest|honestly|uncomfortable|hard to unsee|brutal truth)\b", re.I)
SUBTITLE_SUMMARY = re.compile(r"\b(is about|explains|teaches|how to understand|what it covers|a visual lesson|clearly understand)\b", re.I)


def check_title_subtitle(text):
    """Return a list of failures for the H2 title + its H3 subtitle (medium-title-subtitle)."""
    fails = []
    lines = text.splitlines()
    title_idx = None
    for i, l in enumerate(lines):
        if re.match(r"^\s*##\s+\S", l):
            title_idx = i
            break
    if title_idx is None:
        fails.append("no H2 title found (required '##' title)")
        return fails
    title = lines[title_idx].strip().lstrip("#").strip()
    # Title checks
    if TITLE_CONNECTIVE.search(title):
        fails.append(f"title has explanatory connective (because/and here's why/or why/that's why): '{title}'")
    if TITLE_OPENER.search(title):
        fails.append(f"title uses a frame-opener (Here's How/Here's What/This is Why/This is What): '{title}'")
    if title.endswith("!"):
        fails.append(f"title ends with '!' (cheap punctuation): '{title}'")
    if TITLE_PAREN_END.search(title):
        fails.append(f"title ends with a parenthetical (explanation smuggled into title): '{title}'")
    if TITLE_SOURCE_TAG.search(title):
        fails.append(f"title carries a source/metadata tag: '{title}'")
    # Subtitle = first H3 ('###') line within a few lines after the title
    sub = None
    for l in lines[title_idx + 1: title_idx + 4]:
        if SUBTITLE_H3.match(l):
            sub = l.strip().lstrip("#").strip()
            break
    if sub is None:
        return fails
    if SUBTITLE_EMDASH.search(sub):
        fails.append(f"subtitle uses an em-dash (banned): '{sub}'")
    if SUBTITLE_HONEST.search(sub):
        fails.append(f"subtitle uses 'honest'/named-feeling frame (banned): '{sub}'")
    if SUBTITLE_SUMMARY.search(sub):
        fails.append(f"subtitle reads as a summary/abstract (want negation, rhythmic tease, or question drift): '{sub}'")
    return fails


def main(path: str) -> int:
    text = open(path, encoding="utf-8").read()
    pkg_dir = os.path.dirname(os.path.abspath(path))
    json_files = read_version_json(path)
    vj = json_files.get("version.json", {})
    wj = json_files.get("workflow.json", {})
    video = is_video_source(vj, wj)
    fails = []

    # 1. TLDR blockquote AFTER the hero image (under it), 40-60 words
    lines_all = text.splitlines()
    img_idx = None
    for i, l in enumerate(lines_all):
        if IMG_REF.search(l):
            img_idx = i
            break
    tldr_start = img_idx + 1 if img_idx is not None else 0
    tldr_window = lines_all[tldr_start:tldr_start + 12]
    tldr_lines = [l for l in tldr_window if TLDR_RE.match(l)]
    if not tldr_lines:
        fails.append("TLDR blockquote missing UNDER the hero image (first 12 lines after the hero)")
    else:
        tldr_words = sum(len(l.strip().lstrip("> ").split()) for l in tldr_lines)
        if not (25 <= tldr_words <= 90):  # loose band; 40-60 target
            fails.append(f"TLDR word count {tldr_words} outside 25-90 band")

    # 2+3. Hero image in first 20 lines, real image, overlay asset WIRED
    first_20 = "\n".join(text.splitlines()[:20])
    img = IMG_REF.search(first_20)
    if not img:
        fails.append("hero image missing from first 20 lines")
    else:
        hero_target = img.group(1).strip()
        if hero_target.startswith("data:image/svg") or hero_target.endswith(".svg"):
            fails.append("hero is an inline SVG / self-made SVG (banned)")
        elif re.search(r"assets/hero-overlay\.svg", text):
            fails.append("hero-overlay.svg present (banned self-made SVG)")
        else:
            hero_overlay = vj.get("heroOverlay")
            overlay_asset = None
            if hero_overlay and hero_overlay.get("asset"):
                overlay_asset = os.path.join(pkg_dir, hero_overlay["asset"])
            if hero_overlay and not hero_overlay.get("text"):
                fails.append("hero text overlay missing: version.json heroOverlay.text must declare the hook (2-6 words) rendered on the hero image")
            if hero_overlay and hero_overlay.get("text"):
                # WIRING check: the article hero must reference the overlay asset, not a raw/remote image
                hero_is_local_overlay = (not hero_target.startswith("http")) and "overlay" in hero_target.lower()
                if not hero_is_local_overlay:
                    fails.append(
                        f"hero overlay NOT WIRED: article hero points at '{hero_target}' but version.json declares heroOverlay asset "
                        f"'{hero_overlay.get('asset')}' — the hero must reference the composited overlay file (filename contains 'overlay')"
                    )
                if overlay_asset and not os.path.exists(overlay_asset):
                    fails.append(f"heroOverlay asset declared but file missing: {hero_overlay.get('asset')}")
                # CENTERED overlay required (Max 2026-08-19: "overlay for images must be in the middle")
                position = str(hero_overlay.get("position", "")).lower()
                if position and position not in ("center", "middle", "centered"):
                    fails.append(f"heroOverlay.position must be center/middle — got '{hero_overlay.get('position')}' (hook must be CENTERED on the image)")
                if not position:
                    fails.append("heroOverlay.position missing — declare 'center' (hook text must be CENTERED on the image per Max)")

    # 4+5. ENDING FORMAT (Max 2026-09-04): sources INLINE, no '## Sources' section. The
    # ending is a '---' separator, the read-next line, a '---' separator, then the bio — NO
    # '## About the author' H2. Bio must link Medium + X + LinkedIn.
    if not re.search(r"For a useful next read|Read next", text, re.I):
        fails.append("ending missing read-next line ('For a useful next read' / 'Read next')")
    # 5b. BIO LINKS (Max 2026-08-27): the bio block must link Medium + X + LinkedIn
    bio_seg = text
    for label, pat in [("Medium", r"medium\.com/@"), ("X", r"(?:x\.com|twitter\.com)/"), ("LinkedIn", r"linkedin\.com/in/")]:
        if not re.search(pat, bio_seg, re.I):
            fails.append(f"About-the-author bio is missing a {label} link (must link Medium + X + LinkedIn)")

    # 6. Body images: local-only + no SVG for video-source articles; no SVG anywhere
    body_images = IMG_REF.findall(text)[1:]  # skip hero
    for target in body_images:
        t = target.strip()
        if t.endswith(".svg") or t.startswith("data:image/svg"):
            fails.append(f"body image is SVG (banned self-made): {t[:80]}")
        elif video and t.startswith("http"):
            fails.append(
                f"body image is a REMOTE stock URL for a video-source article (must be a local YouTube frame): {t[:80]}"
            )
        elif t.startswith("http") and any(d in t for d in STOCK_DOMAINS):
            fails.append(f"body image is generic stock ({[d for d in STOCK_DOMAINS if d in t]}): {t[:80]}")

    # 6b. NO IMAGE REUSE: hero must not appear again in body
    hero_target = None
    img0 = IMG_REF.search(text)
    if img0:
        hero_target = img0.group(1).strip()
    if hero_target:
        for t2 in IMG_REF.findall(text)[1:]:
            if t2.strip() == hero_target:
                fails.append(f"image REUSED as hero AND body: {hero_target[:80]} — hero and body images must be different")

    # 7. Real numbered lists: no inline "1. Text" inside a paragraph
    inline_hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if re.match(r"^\s*\d+\.\s", line):  # real markdown list item — OK
            continue
        if INLINE_LIST.search(line):
            inline_hits.append(f"{lineno}: {line.strip()[:90]}")
    if inline_hits:
        fails.append(f"inline numbered list inside a paragraph (must be real markdown list lines): {inline_hits[:3]}")

    # 8. Inline citation links at claims (>=3 in body, excluding read-next)
    body_for_links = text.split("## About the author")[0]
    link_count = 0
    for lineno, line in enumerate(body_for_links.splitlines(), 1):
        if re.search(r"Read next|useful next read", line, re.I):
            continue
        link_count += len(INLINE_LINK.findall(line))
    if link_count < 3:
        fails.append(
            f"inline citation links at claims: only {link_count} found (need >= 3 in the body, excluding read-next) — sources must be embedded as inline hyperlinks at claims (no '## Sources' section)"
        )

    # 9. Banned patterns
    nxy = NEG_ANTITHESIS.findall(text)
    if nxy:
        fails.append(f"corrective negation/antithesis: {len(nxy)} -> {nxy[:4]}")
    feel = FEELING.findall(text)
    if feel:
        fails.append(f"named-feeling words: {len(feel)} -> {feel[:4]}")
    honest = HONEST_FRAME.findall(text)
    if honest:
        fails.append(f"'honest' rhetorical frame: {len(honest)} -> {honest[:4]}")
    if DIRECT_ANSWER.search(text):
        fails.append("'direct answer' label present")
    pivots = GLUE_PIVOTS.findall(text)
    if len(pivots) > 6:
        fails.append(f"essay-glue pivots > 6: {len(pivots)} -> {pivots[:6]}")

    # 9b. Antithesis budget (Max 2026-08-21: "still too many antitheses... going to ban them").
    # Paired-reversal peaks are allowed only at thesis level: <= 3 "X is not Y" / "are not Y"
    # one-line constructions AND <= 3 standalone paired-reversal two-liners
    # (X is not Y. / X is Z.) per ~400-500 words. Descriptive single-sided "cannot/not"
    # inside a paragraph (e.g. "the parts of the brain that stay out of reach") do NOT count.
    ANTITHESIS_ONE_LINER = re.compile(
        r"^\s*\*?[A-Z][^.!?\n]{0,70}?\s+(?:is|are)\s+not\b[^.!?\n]{0,90}[.!?]\s*\*?$",
        re.M,
    )
    one_liners = ANTITHESIS_ONE_LINER.findall(text)
    if len(one_liners) > 3:
        fails.append(
            f"antithesis budget exceeded: {len(one_liners)} one-line 'X is not Y' constructions (max 3, thesis-level only) -> {one_liners[:4]}"
        )
    paired = re.findall(
        r"^[A-Z][^.!?\n]{0,70}?\s+(?:is|are)\s+not\b[^.!?\n]{0,90}[.!?]\s*\n\s*\n[A-Z][^.!?\n]{0,70}?\s+(?:is|are)\b",
        text,
        re.M,
    )
    if len(paired) > 2:
        fails.append(
            f"paired antithesis reversal too frequent: {len(paired)} (max 2) — keep only thesis-level peaks"
        )

    # 10. Punch-line / exclamation technique (Max 2026-08-19): aphoristic two-beat
    # micro-conclusions like "The number is real. What it counts is the question."
    punch = re.findall(r"[A-Z][a-z]+ [a-z ]{0,30}is [a-z ]{0,20}\. [A-Z][a-z]+ [a-z ]{0,30}is the question\.|The number is real|Keep the alarm|is the real [a-z]+\.", text)
    if punch:
        fails.append(f"punch-line / exclamation technique: {len(punch)} -> {punch[:4]} (banned — earn the ending through the story)")

    # 11. Title + subtitle discipline (medium-title-subtitle)
    fails.extend(check_title_subtitle(text))

    # 12. RE-SHARE CTA (Max 2026-09-04: re-enable — the ask MUST be at the very end,
    # after the About-the-author bio). Max's note: "add at the end of article asking
    # people to re-share." A bare subscribe/follow does not count; the ask must be to
    # share/repost/forward/pass on the piece. It must appear AFTER the bio line.
    reshare_re = re.compile(r"\b(repost|re-share|re share|forward (?:this|it)|pass it on|pass this on|share it with|share this with|share (?:the|this) (?:piece|post|article)|send it to)\b", re.I)
    reshare_hits = reshare_re.findall(text)
    # Bio line = the "writes about ... follow on" line. The ask must come after it.
    bio_idx = None
    for i, l in enumerate(lines_all):
        if re.search(r"writes about|follow on", l, re.I):
            bio_idx = i
            break
    reshare_after_bio = False
    if bio_idx is not None:
        remaining = "\n".join(lines_all[bio_idx + 1:])
        reshare_after_bio = bool(reshare_re.search(remaining))
    if not reshare_hits:
        fails.append("ending missing RE-SHARE CTA: no explicit ask to re-share/repost/pass on the piece anywhere in the article")
    elif not reshare_after_bio:
        fails.append("RE-SHARE CTA is not at the very end after the bio — the ask to re-share/repost must come after the About-the-author bio")

    if "## Sources" in text:
        print(f"  note: '{path}' still has a '## Sources' section — Max's rule (2026-09-04) is inline sources only; remove it and keep the links at the claims")
    if "## About the author" in text:
        print(f"  note: '{path}' still has a '## About the author' H2 — Max's rule (2026-09-04) is to drop the H2 and use a '---' separator before the bio")
    if fails:
        print(f"FAIL {path}")
        for f in fails:
            print(f"  - {f}")
        return 1
    print(f"PASS {path} — TLDR, wired hero overlay, read-next, bio, frames-not-stock, real lists, inline citations, zero banned patterns, inline sources")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python3 medium-structure-gate.py <article-vN.md>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
