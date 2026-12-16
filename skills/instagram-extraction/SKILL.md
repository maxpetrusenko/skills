---
name: instagram-extraction
description: Use for Instagram reel/post transcripts, captions, media.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [instagram, transcript, captions, extraction, seo, media]
    related_skills: [video-understanding, youtube-content, scrapling-official]
---

# Instagram Extraction

## When to Use
- Max pastes an `instagram.com/reel/<shortcode>/...` or `/p/<shortcode>/...` URL and wants the transcript, caption, summary, or "what does it say".
- Max wants the video/audio from an IG post for media or audio transcription.
- Any task where an IG reel's spoken content needs to become text (articles, review pages, LLM-visible content).

Get the full spoken transcript / caption / content of an Instagram reel or post WITHOUT a logged-in session. Recurring Max need: he shares reels and wants the transcript to reuse as content (e.g. video-review-with-transcript pages for LLM/SEO visibility, per Edward Sturm's tactic: reviews + full transcripts get cited by LLMs and rank for "[brand] reviews" queries).

## Golden path (tested 2026-08-13)
The public embed endpoint serves the FULL caption text with no login:

1. Extract the shortcode (path segment after `/reel/` or `/p/`; strip `?igsh=...` and other query params).
2. Fetch `https://www.instagram.com/reel/<shortcode>/embed/captioned/` — the `/embed/captioned/` variant (NOT bare `/embed/`) carries the caption.
3. Best tool: scrapling MCP `stealthy_fetch` → `extraction_type=markdown`, `main_content_only=true`, `network_idle=true`, generous timeout. The caption is the text block after the like count, ending before "View all N comments".
4. Caption-as-transcript heuristic: for talking-head creators whose workflow is caption-as-script (e.g. @edward.builds / Edward Sturm), the caption IS the verbatim spoken transcript. State that framing ("caption = script") and offer audio verification when exact wording matters.
5. The embed markdown also exposes the direct video URL (fbcdn `*.mp4` href) — grab it when you need the actual video/audio for STT.

## Fallbacks
- **yt-dlp**: `yt-dlp --cookies-from-browser brave --skip-download --write-info-json URL`. Instagram login-gates its metadata API; you need a browser with an ACTIVE IG session. Observed 2026-08-13: even with 2000+ Brave cookies exported, a stale/logged-out session returns `Instagram sent an empty media response` — try a different logged-in profile (Chrome) or use the embed route instead.
- **Regular reel page fetch**: useless — login wall; `<title>` is just "Instagram", `og:description`/`twitter:title` empty. Don't waste a fetch on it.
- **Audio transcription** (caption missing or you need exact words): download the mp4 from the embed, `ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 out.wav`, then transcribe via the local LLM gateway STT (whisper): base `https://llm.maxpetrusenko.com/v1`, key `LLM_GATEWAY_API_KEY` in Doppler `api_keys/dev`.

## Pitfalls
- Always strip `?igsh=...` before building the embed URL.
- Reels often end with a creator promo (Sturm pitches compactkeywords.com) — flag it so the content isn't mistaken for pure advice.
- Don't call a caption a "transcript" unless the creator's style is caption-as-script; otherwise label it caption text and offer STT.
- Works for both reels and single-image posts; for carousels the caption appears once — multi-media extraction is covered by the video-understanding skill (see its instagram-carousel-media-extraction reference).

## Context for Max's sites
Edward Sturm's 3 tactics (reviews capture w/ transcripts, Reddit-suffix pages, "cheap"-in-title pages) are the play behind why Max requests transcripts. His working plan doc: `manager/docs/edward-sturm-seo-reel-transcript.md`. Tantra Studio already has `site/trust.html` with Review JSON-LD slots for REAL reviews (never fabricate on somatic/intimacy-adjacent services — hard rule).

## References
- `references/instagram-reel-embed-recipe-2026-08-13.md` — session evidence: exact working params, observed failures, output shape.
