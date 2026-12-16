# Doubled-headline hero (second overlay root cause) + tokenless deploy (verified 2026-08-21, ai-world-war article)

Second instance of Max reporting a "duplicate overlay" on an article hero — DIFFERENT root cause than the
burned-in channel watermark (see `hero-overlay-burned-watermark-diagnosis-2026-08-21.md`).

## Symptom and diagnosis

- Article: youtube-ai-world-war-gw_hnd7m00m — hero "THE WAR LOOKS LIKE AN OUTAGE" appeared TWICE, stacked:
  a thin/light upper copy over a heavier/bolder lower copy of the exact same phrase. Max: "you stil have
  duplicate overlay."
- The deployed file (assets/hero-overlay.jpg) itself contained both copies — NOT a rendering/cache issue.
  The PIL compositing step had drawn the headline twice.
- Diagnosis: one vision_analyze call on the deployed asset with an explicit count instruction
  ("count EVERY text overlay... is the headline present once or twice?") immediately found both copies.
  The chart labels ("A SCENARIO", "0$", "100B$", "1 DAY"...) are baked into the source graphic and are
  NOT overlays — don't count them as the problem.
- Clean original frame was already in the workspace: `images/hero-frame-v4.jpg` (1280x720, chart+monster
  graphic, NO headline, NO watermark). The version.json `heroOverlay.text` confirmed intended copy.

## Fix pattern (same as watermark case, simplified)

1. Use the clean original frame (workspace images/, or extract from source video — see
   `hero-overlay-burned-watermark-diagnosis-2026-08-21.md` for the frame-hunt workflow).
2. Composite exactly ONE headline: white fill + black stroke (stroke ≈ font_size/12), centered, Arial Bold
   (`/System/Library/Fonts/Supplemental/Arial Bold.ttf`). ai-world-war used 1280x720 source so NO 3:2 crop
   needed; headline at ~58% height to clear top-left title and axis labels.
3. Vision-verify the rebuilt file (Luna): exactly one instance, no ghost, no emblem, no distortion.
4. Copy to BOTH the article workspace `assets/hero-overlay.jpg` AND the site repo
   `nextjs/public/medium/<slug>/assets/hero-overlay.jpg`, commit ONLY that file, push main, deploy, then
   re-curl the LIVE asset and vision-verify the served file (md5 must match the rebuild).

## Deploy when local CLOUDFLARE_API_TOKEN is missing (proven 2026-08-21)

The maxpetrusenko.com repo on mini has NO `.env` with CLOUDFLARE_API_TOKEN and `npm run deploy` /
`scripts/deploy.mjs` will fail with "Missing CLOUDFLARE_API_TOKEN". The verified tokenless path:

1. Commit + push the fix to `main` (use `git rebase --autostash origin/main` before push when the
   worktree has unrelated dirty files).
2. Trigger the repo's GitHub Actions fallback workflow — it has the CF token as a repo secret:
   ```bash
   export PATH=/opt/homebrew/bin:$PATH   # gh, node, npx live there on mini, not on default PATH
   cd ~/Desktop/Projects/maxpetrusenko.com
   gh workflow run cloudflare-pages-fallback-deploy.yml --ref main
   gh run view <run-id> --json status,conclusion -q '.status + "/" + (.conclusion // "running")'
   ```
   The workflow checks out main, npm ci, verify:predeploy, pages:build, JSON-LD check, and deploys to
   Cloudflare Pages Production (`--branch=main`). Takes ~3-5 min.
3. Verify: `curl -s -o /tmp/x.jpg <live-asset-url> && md5 /tmp/x.jpg` must equal the rebuild hash
   (CF edge cache lags a few seconds — sleep ~5s and re-curl).

## Pitfalls

- zsh: `status` is a READ-ONLY variable — don't use it as a loop var in shell loops on mini
  (`zsh:1: read-only variable: status`). Use `st` or similar.
- The GH Actions fallback requires the fix to be PUSHED first — it deploys from `main`, not local files.
- Same dual-write rule as always: update BOTH the mini workspace asset AND the site-repo mirror copy.
