# Instagram reel embed recipe — session evidence (2026-08-13)

Source task: get full transcript of https://www.instagram.com/reel/Db8sK55Mjqc/?igsh=MXI4enZzOWRta2NxeQ== (Edward Sturm / @edward.builds, "Creative out-of-the-box SEO", 96s reel).

## What failed first (do not repeat)
1. `yt-dlp --skip-download --write-info-json` (no cookies) → `ERROR: [Instagram] Instagram sent an empty media response. Check if this post is accessible in your browser without being logged-in...`
2. `yt-dlp --cookies-from-browser brave` (2089 cookies exported) → SAME error. Brave cookie store had 16 IG/FB cookies but session was stale/logged-out from IG's perspective. Lesson: cookie presence ≠ active session; try another logged-in profile or skip yt-dlp entirely.
3. `scrapling stealthy_fetch` on `https://www.instagram.com/reel/Db8sK55Mjqc/` (HTML, 2MB) → login wall. Signature: `<title>Instagram</title>` only; no og:description/og:title with content; page contains "Log in". No caption anywhere in HTML.

## What worked
`scrapling stealthy_fetch` on the EMBED endpoint:
- URL: `https://www.instagram.com/reel/<shortcode>/embed/captioned/`
- Params: `extraction_type=markdown`, `main_content_only=true`, `network_idle=true`, `timeout=45000`
- Result: 200, full page markdown. Caption = the long text block after the like count (e.g. "270 likes") and before "View all N comments". Includes profile handle, follower count, and a direct fbcdn `*.mp4` video href in the media link.

## Output shape (the caption block)
The caption comes through as a bulleted text block where each sentence/line of the script is its own list item. For talking-head creators like Sturm, this IS the verbatim spoken script — his reels are him reading the caption. The caption ended with his product pitch (compactkeywords.com), confirming the reel is part content + part ad.

## Verification stance
- When caption = script is inferred from creator style, say so explicitly and offer raw-audio STT verification (download embed mp4 → ffmpeg 16kHz mono wav → local LLM gateway whisper STT, base https://llm.maxpetrusenko.com/v1, key LLM_GATEWAY_API_KEY from Doppler api_keys/dev) when exact wording matters.
- Transcript saved at `/Users/maxpetrusenko/Desktop/Projects/manager/docs/edward-sturm-seo-reel-transcript.md` for reuse in the site-content plan (reviews-with-transcripts play for tantrastudio.app / maxpetrusenko.com / agent-persona.org).
