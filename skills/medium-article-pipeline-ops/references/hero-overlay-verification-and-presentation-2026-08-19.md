# Hero Overlay Verification + Presentation Discipline (2026-08-19 session)

Session: 7-article batch (AI World War, Microplastics, Physics, Time Disappears, Fusion, Oil Crisis, Smarter). Max reviewed every article repeatedly and caught the same classes of failure. This file is the condensed lesson list.

## 1. Vision-verify hero overlays — NEVER trust a worker's claim

Workers repeatedly reported "overlay centered, no face" while the actual hero image had:

- **Doubled hook text** (the dominant bug): PIL/ImageMagick composite drew the hook TWICE, stacked on consecutive lines ("THE WAR LOOKS LIKE AN OUTAGE" ×2). Caused by workers re-compositing on top of an already-composited asset, or drawing text + shadow as two text layers.
- **Author's face visible**: the Fusion hero was the video thumbnail with the host's face (the exact thing Max bans).
- **People in frame**: Microplastics hero was beach-cleanup volunteers (faces masked, bodies present). Max: no people either.

Rule: after ANY hero work, fetch the hero URL from the LIVE page and run `vision_analyze` on the actual image asking: hook text present? SINGLE instance? centered (middle)? any face or people? A worker PASS + version.json heroOverlay declaration is NOT proof — the image is the proof.

## 2. The canonical ending (from `~/Desktop/Projects/medium-automation/bio.md`)

Max's approved ending, exact order, gate-enforced:
1. `Sources: [NPR](url) | [Reuters](url) ...` — source names MUST be links (not plain text)
2. `Keywords: comma, separated, topical, keywords`
3. `--` separator
4. Canonical ITALIC bio with links, verbatim: `*[Max Petrusenko](http://maxpetrusenko.com/links) works remotely ... [Cryptobase](https://cryptobase.substack.com/) ... [Medium](https://medium.com/@max.petrusenko), [Twitter](https://twitter.com/petrusenko_max), and [Substack](https://cryptobase.substack.com/).*`
5. `---` separator (this is the separation between bio and Read next)
6. `**Read next →** [Title](live-url)` — verify 200

DO NOT re-derive the bio per article — read `medium-automation/bio.md`. The old read-next-before-Sources + `## About the author` ending is REPLACED.

## 3. TLDR goes UNDER the hero image

Opening order: title → subtitle → hero (with overlay) → TLDR blockquote → body. The gate checks the first 12 lines AFTER the first image ref. Max: "TLDR block goes under the image for every article."

## 4. Present-only-verified discipline (Max's biggest frustration)

- Do NOT present an article as "ready for review" until EVERY item on the handoff list is fixed AND live-verified.
- If a fix worker is mid-deploy, say "not ready — in flight", do not add it to the review list.
- "Nothing new to fix" is almost always wrong after Max asks "are you sure?" — re-audit, don't reassure.
- Every reply that presents articles must carry link + tags per article. Max: "links dont forget links and tags!"
- Review a worker's self-report against the LIVE page; the live page is ground truth (the markdown/commit can be correct while the deploy was cancelled or stale).

## 5. Deploy race recurrence

`Cloudflare Pages Fallback Deploy` runs on a concurrency group — concurrent workers cancel each other, and a "success" badge can deploy stale content (head_sha predates your commit). Check `gh api repos/appDevelopment-tech/maxpetrusenko.com/actions/runs/<id> --jq '{head_sha,status,conclusion}'` and compare against your commit; ground truth is the live curl, never the badge. When the worker reports deploy "pending" for 10+ min, it may be queued behind another run — wait, then verify.

## 6. Other 2026-08-19 checks now in the blocking gate

- Punch-line/exclamation aphorisms banned ("The number is real. What it counts is the question.") — earn the ending through story.
- No hero/body image REUSE (same file both places).
- Negation comma-form: "not X, it is Y" caught (regex was missing the no-but form).
- robots=index,follow on previews (Max wants AI crawlers to reach previews); mobile viewport already present.
- Face-check ladder for frames: discard any frame with a face; fallback frame → websearch CC image → generate (Gemini/GPT-5.6).
- Hook text: 10+ candidates, rated like titles, winner composited CENTERED (position=center in version.json).
