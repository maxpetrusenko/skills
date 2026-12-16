# Hero-Image Swap + Mini Claude Vision (worked 2026-08-17, amazon v7)

Image-only revision round: replace the hero image of an already-rated article (body untouched,
NO re-rating). Run from the "The Same Toy Is $27.99 Everywhere." package
(youtube-amazon-inflate-prices-5otf7bj5lxi, v6 -> v7). Max's trigger: "4. still has same hero
image. change it." (the Godzilla product-page screenshot).

## Rules that shaped the run
- At most ONE person frame per article — the ending frame may already hold it, so the hero
  must be person-free.
- Prefer diagrams/infographics over photos; rights-safe only (Wikimedia Commons / CC0 / PD).
- CC BY-SA requires attribution: no credits section exists in the article and the diff must
  stay minimal, so the credit goes INSIDE the caption/alt line. Keep the alt's total commas
  <= 2 so the 4+ comma cascade gate can't trip.
- Image-only change => no Opus re-rate (pipeline rule). Record the decision instead.

## 1. Web-search the candidate (Wikimedia Commons)
- Fulltext `generator=search` on the Commons API is NOISY (BMW cars, bridges, war photos for
  "shopping cart" queries). Discover via `list=categorymembers` on topical categories
  (`Category:Supply chain`, `Category:Online shopping`, `Category:Price tags`, ...) plus
  known-good titles; read size/license/artist via
  `prop=imageinfo&iiprop=url|size|mime|extmetadata` (extmetadata.LicenseShortName + Artist).
- **429 trap**: burst-downloading full-res files gets the IP hard-throttled for many minutes
  ("Your request does not comply with our robot policy, https://w.wiki/4wJS") — even the API
  and thumb URLs keep failing. The reliable low-impact fetch:
  `https://commons.wikimedia.org/wiki/Special:FilePath/<File:Name>?width=1400` with 5-6s
  delays between files. Alternative: download from the mini (different IP).
- Filter: w >= ~1400, landscape-ish (w >= h*1.15), mime jpeg/png, drop logos/people.

## 2. Mini claude vision comparison (Claude Code CLI has NO --image flag)
Attach images as POSITIONAL ARGS after the prompt; the Read tool does vision in print mode:

```bash
ssh mini 'cd /tmp/hero-compare && /usr/local/bin/claude -p "Use the Read tool to examine
each image. For EACH: filename | sharpness 1-10 | on-topic 1-10 | persons visible (yes/no) |
one-line description. Then WINNER: <file> + why." a.jpg b.jpg c.jpg --model sonnet
--permission-mode bypassPermissions 2>&1 | tail -40'
```

- Needs `--permission-mode bypassPermissions` for the Read tool in print mode.
- Two-stage eval: sonnet for batch screening (10-13 images in one call is fine), then opus
  for the final A-vs-B face-off. In the face-off prompt, state each file's resolution and
  rights ("A is a 1920px CC BY-SA Wikimedia photo; B is an 854px compressed video frame") —
  frames are 854x480/960x540, so web candidates at 1920px win sharpness ~4x over.
- Don't let a later casual one-off check overturn the binding face-off (a stray sonnet call
  quibbled "reads as a Walmart ad" after opus chose the Walmart endcaps decisively; the opus
  face-off per the task spec is the decision).

## 3. Download + optimize
- Grab the FULL-RES original (Special:FilePath without width), then `sips -Z 1920 -s format
  jpeg -s formatOptions 85 in.jpg --out hero-marketplace.jpg` (target a few hundred KB, not
  10MB). Keep the full-res as a local backup.
- scp to mini package `assets/hero-marketplace.jpg`. Record sha256.

## 4. Patch the article (minimal diff)
- `cp article-v6.md article-v7.md` on the mini, then python-replace ONLY the first image line
  (assert the old line occurs exactly once). Verify with `diff article-v6.md article-v7.md`
  that exactly one line changed.
- Caption with credit, e.g.:
  `![Walmart "Everyday Low Price" endcaps, the promise Amazon's price floor quietly breaks. Photo: Daniel Case, CC BY-SA 3.0 via Wikimedia Commons.](assets/hero-marketplace.jpg)`
- craft-gates.py is copied per-package ON the mini (`ssh mini 'cp
  <other-pkg>/craft-gates.py <pkg>/'`) — it does NOT exist on the main Mac; don't scp a local
  path. A pre-existing gate FAIL ("2 blockquotes -- 1") is fine when the body is unchanged:
  confirm the prior version fails identically, then export with `--allow-low-rating`.

## 5. Export + local verification
- `cp article-v7.md article-medium.md`, then the standard export command with
  `--allow-low-rating`.
- `export-medium-public-preview.mjs` (`copyReferencedLocalImages`) DELETES unreferenced
  images from the preview assets dir — the old hero disappears automatically, no manual rm.
- Verify in exported index.html: new hero filename is the FIRST `<img>`/`<figure>`; old hero
  filename count == 0; alt carries the caption (entities: `&quot;`/`&#39;`).

## 6. Git + deploy + live verify
- Commit scoped from nextjs/: `git add -A public/medium/<slug>/` (stages A/M/D), commit,
  push (pull --rebase if rejected). Confirm remote main via
  `gh api repos/appDevelopment-tech/maxpetrusenko.com/contents/nextjs/public/medium/<slug>/assets/<new>?ref=main`
  (present) and old hero (404).
- Deploy: `gh workflow run 'Cloudflare Pages Fallback Deploy' -R
  appDevelopment-tech/maxpetrusenko.com --ref main`; verify run conclusion=success AND
  head_sha == your commit AND "Deployment complete!" in the run log (git-128 Post-Checkout
  warning is cosmetic — same family as the phone-dreams/iran pitfalls).
- Live (after propagation): final url_effective ends in `/index.html`; h1 + body fragments
  present; "This page does not exist" absent; new hero asset 200 with byte size matching the
  committed file (curl + shasum match); old hero asset 404.

## 7. State (write locally + scp, never ssh heredoc for JSON)
- version.json: version+1, articleFile, articleSha256 (new), previousArticleSha256 (old),
  previewDeployed {workflowRun, commit, articleSha256}, publicPreviewDeployStatus, and a
  `heroChange` block {version, maxFeedback, oldHero, newHero, decision, bodyChanged:false,
  reRated:false}.
- workflow.json: currentArticle, loopCount+1, versions[] entry with the hero-change notes.
- Confirm the mini package files match after scp (sha256 drift check per the
  two-workers-same-slug pitfall).
