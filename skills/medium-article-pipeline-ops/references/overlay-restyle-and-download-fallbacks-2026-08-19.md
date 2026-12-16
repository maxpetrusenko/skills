# Overlay restyle wave + download fallbacks (2026-08-19)

Lessons from the 7-article hero-overlay restyle pass (after the audit-fix wave) and from
the YouTube bot-check escalation that hit mid-session.

## 1. Max's reference overlay style (what a GOOD hero overlay looks like)

Reference: https://miro.medium.com/v2/resize:fit:1100/format:webp/0*DVPtq19_F6lBcuUl.png
("Why Terrible People Win" hero). Spec:
- bold WHITE sans-serif (Impact / Helvetica Neue Black / Arial Black), large, ~60-70% of image width
- thin BLACK stroke outline around the letters (stroke_width ≈ w/350), NO drop shadow
- NO semi-transparent background band
- centered horizontally, placed over the DARKEST / most uniform region of the image
- hook = 2-6 words pulled from the article's core tension, chosen from >= 10 rated
  candidates (record in evals/hook-vN.json + version.json.heroOverlay.text)

Reusable compositor: `scripts/hero-overlay-reference-style.py` (PIL; Arial Black fallback
chain; darkest-band search in the central 35-62% height; --force-center for Max's
"placed in the middle" rule).

## 2. Base-image selection rules (restyle pass)

- Hero base MUST differ from every body image (Max's NO IMAGE REUSE rule, 2026-08-19).
  A worker that falls back to `images/body-frame-1.jpg` as the hero base silently
  violates this — vision-check the final hero against the body set.
- Prefer REAL YouTube frames (technical, no talking-head closeups, minimal on-screen
  text); fall back to real photos; generated diagrams as hero base are weak/risky.
- When the base file is ambiguous (worker composited over a frame that was deleted),
  re-download from `version.json.heroChange.source` (Unsplash/Wikimedia URL) or use the
  video's maxresdefault thumbnail (below).
- Keep the SAME overlay asset path the markdown references (assets/hero-overlay.jpg /
  images/hero-overlay.jpg|png) so article text + hash stay unchanged. Overlay-only
  changes still require re-export (the live page keeps the old hero otherwise).

## 3. YouTube bot-check escalation mid-session (worked → then blocked)

Within ~40 min and ~7 downloads from one IP, yt-dlp flipped from working to
`Sign in to confirm you're not a bot` on ALL clients (android f18, web_creator,
cookies-from-browser brave). This is IP rate-limiting, not a config bug.
Fallbacks that kept the wave moving:
- `i.ytimg.com/vi/<id>/maxresdefault.jpg` — the video's OWN thumbnail, a real YouTube
  image, no bot check, 1280x720. Great hero base when the thumbnail is a clean
  technical visual; BAD when it is a talking-head closeup or text-heavy (vision-check).
- `version.json.heroChange.source` URLs (Unsplash etc.) for real-photo heroes.
- Do NOT burn time retrying yt-dlp once the bot-check message appears; pivot.

## 4. Concurrent agents on the SAME previews (deploy-queue churn)

During the restyle, other agents (Hermes Cron + workers) pushed commits on top of mine
("canonicalize article endings", "center hero hooks", "hero uses clean YouTube
thumbnail"). Rules that kept this from becoming a mess:
- Before re-pushing anything, check current main: `gh api repos/appDevelopment-tech/maxpetrusenko.com/commits/main --jq .sha[:7]`.
  If HEAD moved, your work is an ANCESTOR — verify your commit is in history and DON'T
  force your version on top; the other agent's changes may reflect Max's newer rules.
- Multiple agents triggering `Cloudflare Pages Fallback Deploy` on the concurrency group
  cancel each other. A run can show `in_progress` for 15-30+ min while content IS live
  (the deploy step ran, the badge lags on a later step). Ground truth = live asset sha,
  never the badge: `curl <preview>/<hero-asset>` vs local `sha256sum`.
- Re-triggering repeatedly adds cancellation churn — let the queue drain; verify live.
- Stale deployed hero can 404 with an HTML page (Next.js shell) at the asset path —
  `file` the downloaded asset; HTML at an image path = not deployed yet.

## 5. md ↔ exported-HTML image consistency check

The exporter normalizes some image paths (a hero referenced as `images/hero-overlay.jpg`
in markdown can land in the preview as `assets/hero-overlay.jpg`), so grepping the md is
NOT enough. After ANY export:
- parse md image refs; for each, confirm the referenced file EXISTS in the preview dir
  at the same relative path (the exporter copies package files to preview paths);
- confirm exported html `<img>` count == md image ref count;
- confirm the html's hero src points at a file that exists (curl it live after deploy).
There is a reusable checker script in this skill: `scripts/verify-preview-consistency.py`.
