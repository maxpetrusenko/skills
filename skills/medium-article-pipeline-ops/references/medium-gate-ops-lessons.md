# Medium gate/pipeline ops — lessons from source-of-truth packages

Class-level notes captured while running the full gate suite (structure / image-face / audit / GPT-5.6 adversarial) on source-of-truth article packages. Applies on top of the Berlin-style workflow in the main SKILL.md.

## 1. GPT-5.6 evidence floor is structurally unreachable for very-recent events

The adversarial gate's strict grader is GPT-5.6, which sits BEHIND the knowledge cutoff for events happening shortly before the session date. When an article covers an event dated AFTER that cutoff (e.g. a fund crisis in July 2026 graded in a session in the same year), GPT-5.6 cannot verify it and flags the piece as "fabricated future news" — scores.evidence drops to ~1.0 and overall fails, no matter how well-cited.

- Symptom: `medium-adversarial-gate.py` verdict=revise, scores.evidence ≈ 1.0, mustFix says "dated ... presented as completed reporting ... fabricated future news." (titleSpoilsTwist is a SEPARATE, real title problem — fix that independently.)
- Confirm it's a rating-model recency limit, not a content defect: run `medium-three-model-feedback.py` (gpt-5, gemini-3.8-flash, deepseek-chat). If those newer models verify the events (no "fabricated/cutoff" flags) and rate ~6.5-8, the piece is fine — it is GPT-5.6 that cannot see the future.
- Action: do NOT chase evidence edits for the GPT-5.6 lane on post-cutoff events. Ship the deterministic gates (structure/image/audit) + the three-model rating as the meaningful signal, and tell the user explicitly that GPT-5.6 floors evidence on recency (rater limitation, not an article defect).

## 2. Source-of-truth package shape vs the Berlin-style package

Two package shapes exist:
- **Berlin-style**: `article-vN.md` + `version.json` with `heroOverlay` + `youtubeId` + `body_images`.
- **Source-of-truth / legacy**: `article-medium.md` is the live edit and becomes an `article-vN.md` snapshot; `version.json` uses `heroImage: assets/hero.jpg`, NO `heroOverlay`, NO `youtubeId`, key `articleSha256`.

A structure-gate "PASS" on a legacy package with no `heroOverlay` in version.json is **LENIENT** — the overlay-wiring check is skipped. To make it a TRUE pass, rewrite `version.json` to declare `heroOverlay: {asset, position:"center", text:"<2-6 words>"}` and add `youtubeId`. Re-run the structure gate after. Also: after each rewrite, snapshot `article-medium.md` → `article-vN.md` and keep `articleFile` pointing at a version the gate actually reads (not a stale `article-v1.md`).

## 3. Deploy verification: same-URL re-deploys serve stale CDN until cache-bust

Re-exporting to the SAME preview URL: first curl may return HTTP 308 (redirect) then serve STALE content (old title) because Cloudflare's CDN cache returns the previous build. Verify by cache-busting and following redirects:
```
curl -sL "https://www.maxpetrusenko.com/medium/<slug>/?cb=$(date +%s)" | grep -oE "TITLE_A|TITLE_B"
git show origin/main:nextjs/public/medium/<slug>/index.html | grep -oE "TITLE_A|TITLE_B"
```
A stale first read is NOT a failed deploy — cache-bust to confirm.

## 4. Concurrent workers on the same slug rewrite version.json

A parallel worker/job editing the same slug can overwrite `version.json` mid-run: different title, stripped `heroOverlay`, a `gates-blocked` flag, `articleFile` pointing at a different version. tool then warns "modified since you last read on disk." Handle it:
- Re-read the full `version.json`, identify inconsistent fields (title that does not match the article it points at, missing heroOverlay).
- Re-assert the canonical version — rewrite version.json to match the article you intend to ship — and tell the user a concurrent worker touched it.
- Trust the article-medium.md content, not version.json's title field, then reconcile version.json.

## 5. Recurring deterministic-gate fixes (applies broadly)
- No TLDR blockquote under the hero → add one (~40-60 words).
- Named-feeling word in a heading (e.g. "uncomfortable") → reword.
- No re-share CTA after the bio → add it.
- `## About the author` H2 → convert to a `---` separator.
- read-next MUST be a verified-live MEDIUM URL (`medium.com/@max.petrusenko/...`), NOT a `maxpetrusenko.com/blog/...` URL; pull the top-RSS feed (`https://medium.com/feed/@max.petrusenko`) to pick one.
- LinkedIn bio link must be the canonical `linkedin.com/in/max-petrusenko-40574b4a`, not `.../maxpetrusenko`.
- Fact checks: verify the figure against the transcript/source before "fixing" it. In this case "$45B" was CORRECT (gross exposure on ~$11.5B investor money, ~4x leverage); the claim ledger's "~$5B" was a bad extract. Don't blindly trust the claim ledger over the transcript.
- Generic citation links (SEC search index, category homepages, author site) read as "authority wallpaper" to GPT-5.6; named, pinpoint sources (CNBC/WSJ/FT article URLs, SEC Form 13F/ADV) raise evidence.
- Non-spoiler title matters: a title that pre-reveals the outcome ("The Trade That Looked Like Intelligence") trips titleSpoilsTwist; pick one that promises the mechanism, not the verdict.
