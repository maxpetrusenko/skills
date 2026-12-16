# Pipeline board, deploy rules, and hard-rule greps (2026-08-21)

Session: 23-article rule-enforcement wave + 3-agent cleanup (duplicates / board / local preview). Applies to Max's Medium pipeline on the mini.

## Pipeline board — the shared state layer

- Board: `social-poster/data/article-workspace/PIPELINE-BOARD.md`
- Snapshot: `social-poster/data/article-workspace/pipeline-snapshot-<date>.json`
- Regenerate script: `social-poster/data/article-workspace/scripts/regenerate-pipeline-board.py`
- Regenerate after ANY article edit:
  `ssh mini 'cd /Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace && python3 scripts/regenerate-pipeline-board.py'`
- The board is what keeps parallel agents from lagging/duplicating work. It reads version.json `articleFile` (NOT the possibly-stale `article-medium.md`), sorts by status priority (READY_TO_SCHEDULE > NEEDS_FIXES > NEEDS_REVIEW > PUBLISHED > SCHEDULED), and flags banned names / duplicate images / missing heroes per article.

### Two false-positive bugs fixed in the board script (2026-08-21)

1. `banned_names` was scanning `text.lower() OR json.dumps(v).lower()` — the version.json dump carried stale metadata ('transcript', 'arthur brooks' inside old source URLs), so fixed articles kept showing banned flags. Fix: scan ONLY the article md text.
2. `duplicate_images` was counting ANY repeated `[...](...)` match, including repeated URL citations (same source URL in body AND Sources is normal). Fix: count only non-http image paths.

### version.json metadata lag trap

After editing article prose, version.json `title` (from md `# ` line) and `subtitle` (from first `*...*` italic line) can still carry banned names or old wording. Sync them in the SAME pass as the md edit, or the board and future exports keep the banned names. The board's banned scan only reads article text, so the metadata lag only shows at export/paste time.

## Preview deploy: desktop vs mobile (Max rule 2026-08-21)

Max verbatim: "i im texting from mac or mini dont deploy and show url local to save time if mobile - then fast deploy."

- Desktop (Mac/mini): show the LOCAL preview URL, do NOT run Cloudflare Pages deploy.
- Mobile or explicit ask: production deploy.

### Local fast path

- Script: `social-poster/scripts/serve-preview.sh` on the mini (auto-starts `python3 -m http.server 8765 --bind 0.0.0.0` serving `maxpetrusenko.com/nextjs/public`; pid file /tmp/medium-preview-server.pid).
- URL template: `http://<mini-tailscale-ip>:8765/medium/<slug>/` (mini tailscale IP observed: 100.121.158.120).
- Check a slug: `serve-preview.sh <slug>` → prints URL + HTTP code.
- Verified HTTP 200 on the local path; no rebuild, no workflow, instant.

### Production path (mobile / explicit only)

`gh workflow run "Cloudflare Pages Fallback Deploy" -R appDevelopment-tech/maxpetrusenko.com --ref main` then verify 200 with article-unique body markers (~4-6 min). The fallback deploy is manual workflow_dispatch only — git push alone never publishes previews. (See SKILL.md deploy-race and stale-success pitfalls for verification traps.)

## Hard-rule greps — audit EVERY article (Max 2026-08-21)

In addition to the structure gate and anti-slop script, every audit must check:

1. **Banned author/channel/presenter/guest names** — grep: veritasium, kurzgesagt, scione, big think, asian boss, modern wisdom, sidney explains, fireship, chris williamson, arthur brooks, sam corcos, todd humphreys, chase hughes, rian doris, sophie leroy, richard cytowic, ramsey faragher, geraint lewis, giovanni barontini. Any hit = FAIL. Rephrase to neutral ('the source', 'the investigation', 'the researcher'); keep URL links. EXCEPTION: historical/scientific figures who are SUBJECTS of the narrative (Hoyle, Keynes, Wakefield, Holmes, Sunstein, Altman, Lee Sedol, McGilchrist) stay.
2. **The word `transcript`** anywhere (body, subtitle, Sources) = FAIL.
3. **Presenter-face images** — vision-check hero AND body frames for the source presenter/host/guest's face; replace with face-free frames. Historical-subject scenes (e.g. a Lee Sedol AlphaGo frame) are acceptable.
4. **Duplicate hero/overlay markup** — same hero image appearing twice in the md = FAIL; overlay must not duplicate title/subtitle/alt wording.

Rule sources: `article-hero-image-pipeline` references/overlay-and-duplicate-rules-2026-08-21.md; `anti-slop-prose-check` SKILL.md; `source-of-truth-article-writer` SKILL.md. The `unslop` pass must run BEFORE the anti-slop script — a report that only ran the script is incomplete.

## Duplicate-source reconciliation (2026-08-21)

- Two packages can share one source URL: Arthur Brooks / Modern Wisdom produced BOTH 'Modern Life Has No Empty Moments...' (youtube-want-management-modern-life-iyuw2gmnvi) and 'Modern Life Feels Fake...' (youtube-modern-life-feels-fake-iy-uw2gmnvi). Distinct articles are fine, but only one should be scheduled from a shared source — check RSS + the other package before scheduling either; archive the weaker one.
- Already-published titles that still look pending locally (mark `status: published_on_medium_<date>` in version.json):
  - 'Modern Life Has No Empty Moments...' = published as "Why Your Life Feels Empty Even When You're Never Bored"
  - 'The AI Agent You Choose...' (youtube-use-hermes-right-now-qqegio4juxg) = published as "Hermes Agent: Learn to Brake Before You Learn to Drive"
  - 'A Million Tokens Is Useless Without a Memory Economy' = live
- Worked example: `social-poster/data/article-workspace/DUPLICATE-AUDIT-2026-08-21.md`.

## Enforcement wave mechanics (23 articles, 7-8 lanes)

- Dispatch rule-fix lanes as background leaf subagents with per-article violation manifests (banned names per article, transcript line numbers, presenter-face heroes, duplicate heroes, word-count targets). Each lane edits the CURRENT articleFile md on the mini (read version.json first), recomputes sha256, updates version.json articleSha256/articleHash + updatedAt, runs the unslop pass + anti-slop checker, and does NOT export/commit (parent handles that).
- After lanes return, verify md-side with a sweep script (banned names, transcript, duplicate image paths, hash validity), fix residuals inline, re-export each preview with `--site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs --allow-low-rating`, then scoped-commit `nextjs/public/medium/<slug>/` only (the mini repo often carries unrelated WIP — never `git add -A` at repo root), push, and trigger ONE deploy.
- Node on the mini is at /usr/local/bin/node (off non-interactive PATH) — export via `export PATH=/usr/local/bin:$PATH` first.
