# Gottman deploy + hero recipe (2026-09-04)

Concrete commands from the Gottman run (`youtube-gottman-5-to-1-couples-hqa06hmcayo`). These complement the SKILL.md bullets.

## Warm editorial no-face hero (rejected the gloss ratio-infographic)

Generate with the image generator, prompt for a specific editorial scene tied to the cold-open motif, no faces, no text:
> A warm cinematic editorial close-up: two people's hands over a worn wooden kitchen table. One hand gently sets a soft crumpled linen towel aside while the other pushes a steaming mug toward it. Warm dusk window light, film grain, shallow depth of field, intimate and tender, earthy tones. No faces, no people's features, no text, no logos, no watermark.

The generator returned 1024x1024; the model backend's aspect_ratio enum was unknown, so the request defaulted to square — always check `sips -g pixelWidth -g pixelHeight` afterwards.

Then center-crop to 16:9, resize to 1600x900, add a subtle top scrim, and composite a single centered overlay (2-3 words, warm serif). Keep the SAME `assets/hero-overlay.jpg` filename the article/version.json reference:
```python
from PIL import Image, ImageDraw, ImageFont
im=Image.open(SRC).convert("RGB"); w,h=im.size
ch=int(w*9/16); top=(h-ch)//2
im=im.crop((0,top,w,top+ch)).resize((1600,900),Image.LANCZOS)
# subtle top scrim for legibility, then centered overlay text in the upper third
im.save(OUT,quality=94)
```
Verify no-face with `medium-image-face-gate.py`, and check the overlay is legible via `vision_analyze` (reject if clipped).

## Shared-repo deploy race + stale hero asset

Symptom: article committed + pushed, workflow "completed", but live URL still serves old title/hero. Two causes seen together:

1. **Another thread's push+dispatch cancelled your run.** `gh run list --limit 1 --json status,headSha` showed a different headSha than your commit, and YOUR run (matched by headSha) had `conclusion=cancelled` (concurrency group `cloudflare-pages-fallback-deploy`). The deploy runs with `--branch=main`, so what matters is what `main` HEAD contains, not your cancelled run.
2. **The export reuses a stale asset in the git worktree.** `export-medium-public-preview.mjs` succeeded and `main` had your content, but the live asset `shasum` differed from your local new file (it kept the old 99KB hero over the new 378KB one).

Reconcile + push:
```bash
# 1) confirm your content is actually in the branch the deploy builds
git fetch origin main
git merge-base --is-ancestor <your_sha> origin/main   # must exit 0
git show origin/main:nextjs/public/medium/<slug>/index.html | grep -oE "<your title marker>"

# 2) force-copy the new asset into the worktree (export won't overwrite it)
cp -f <pkg>/assets/hero-overlay.jpg <worktree>/nextjs/public/medium/<slug>/assets/hero-overlay.jpg

# 3) if push stalls on non-fast-forward, DON'T reset --hard (reverts your content)
git fetch origin main && git rebase origin main
git add nextjs/public/medium/<slug>/ && git commit -m "..." && git push origin HEAD:main

# 4) redeploy + verify the LIVE asset is the NEW one (shasum, not just HTTP 200)
gh workflow run "Cloudflare Pages Fallback Deploy" -R appDevelopment-tech/maxpetrusenko.com --ref main
shasum <downloaded-live-asset>   # must equal shasum <local-new-asset>
```

## Title iteration (what Max rejected -> accepted)

- rejected: "The 5:1 Ratio Is a Signal, Not a Scorecard" (abstract, no topic)
- rejected: "The 5:1 Ratio That Keeps a Relationship From Becoming a Scorecard" (scorecard word conceals the subject; "scorecard is just a word")
- accepted: "Why Some Couples Stay Together and Others Leave" (names the real subject)

Check the structure gate title-discipline (bans explanatory connectives like "or why" / "that's why" and frame-openers) before setting the title — but the bigger trap is naming the actual topic, not the gate's wordlist.
