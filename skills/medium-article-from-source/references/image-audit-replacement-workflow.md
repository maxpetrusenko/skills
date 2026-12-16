# Image Audit + Replacement Workflow (5-article playlist, 2026-08-16)

Max's Image Selection Rules (see SKILL.md) applied at scale to 5 article packages
(tap water, solar system, amazon, gaming, iran). This is the exact recipe that
worked — batch vision audit → transcript-timestamp targeting → OCR shortlist →
vision-check winners → re-extract → swap → export → deploy → verify.

## Step 1: Batch-audit existing frames (ONE claude call per article)

Write an audit prompt per article listing every USED frame with its section
context, demanding a compact output contract. Thresholds: replace if sharp < 7,
person prominently visible, or fit < 6.

Prompt shape (per article, all images in one call):

```
You are auditing images for a Medium article titled "<TITLE>". For EACH image
answer in a compact list with format: FILE | sharp 1-10 | hasPerson yes/no |
content one short phrase | fit 1-10 | verdict keep/replace.
sharp=10 crisp clear, 1=very blurry/soft. hasPerson=yes only if a human
face/person is prominently visible. fit=how well the image supports its
section (10=perfect infographic/data match, 1=unrelated). verdict=replace if
blurry, person-focused, or fit below 6. Be strict about blur.

FILE: assets/frame-01-bottles-table.jpg
Section: <what the section claims, what the image should show>
...
```

Run it (mini claude, paths extracted from the prompt file):

```bash
ssh mini 'cd <pkg> && /usr/local/bin/claude -p "$(cat /tmp/audit-prompt.txt)" \
  $(grep "^FILE:" /tmp/audit-prompt.txt | sed "s/^FILE: //") --model sonnet'
```

2026-08-16 results: tap water 3/4 replace, solar 3/5, amazon 5/5, gaming 3/6,
iran 3/6. Most failures were talking-head close-ups and b-roll passed by the
original extractor. Lesson: prior "selected" frames are NOT trustworthy.

## Step 2: Locate sections via transcript timestamps

Videos with [MM:SS] markers in the transcript: grep keywords per section.

```bash
# find the [MM:SS] nearest each keyword — regex the last timestamp within ±400 chars
grep -n -i "oort\|dust" transcript.md | head
```

Extract dense 1fps windows around each beat (±30-60s):

```bash
ffmpeg -y -ss <T1> -i video.mp4 -t <T2-T1> -vf "fps=1,scale=960:-2" -q:v 3 out/w%03d.jpg
```

Videos WITHOUT timestamps (plain transcript, e.g. gaming): OCR the every-20s
pool and match on-screen text to section keywords instead.

## Step 3: OCR pre-filter (free) → vision shortlist (paid)

Even when a vision model is available, OCR is the cheap first pass: it finds
text-bearing infographic frames (charts, data screens, maps, court docs, quote
cards, price cards) and skips b-roll. Use `scripts/batch_ocr.swift` from this
skill:

```bash
swift <skill>/scripts/batch_ocr.swift /tmp/cand-amazon /tmp/cand-iran
# output: FILE<TAB>OCR text lines
# grep the output for section keywords: EWG|zip|contaminant, Oort|AU, OIL|CIA|1953, etc.
```

Then copy only the shortlisted files (one `cp` per file — multi-source `cp`
needs an existing directory target) to a flat dir, scp to mini, vision-check in
1-2 batched calls with per-file section context (same output contract as Step 1,
thresholds: keep if sharp>=7 AND no person AND fit>=7).

Winning frames found this way (examples): EWG Tap Water Database contaminant
screens (arsenic 0.109ppb vs 10ppb legal), Oort Cloud "5,000-100,000 AU ~2,500
Years" diagram, 1903 NYT "Flying Machines Which Do Not Fly" front page, Amazon
$27.99 price-parity screenshots across 3 retailers, California Superior Court
filing page, Seller Central repricer dashboard, "OIL DISCOVERED IN IRAN 1908"
map, "1953 CIA GETS INVOLVED" diagram, IRGC/ARTESH/morality-police org chart.

## Step 4: Re-extract winners at final quality

```bash
ffmpeg -y -ss <T> -i video.mp4 -frames:v 1 -vf "scale=1280:-2" -q:v 2 out.jpg
# -ss BEFORE -i for speed
```

Copy into the package `assets/` on the mini, update the article (bump version:
tapwater v3, solar v3, amazon v5, gaming v5, iran v11), re-export:

```bash
cd /Users/maxsmacmini/Desktop/Projects/social-poster && export PATH=/usr/local/bin:$PATH && \
npm run articles:export-public-preview -- --package data/article-workspace/articles/<slug> \
  --article article-v<N>.md --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs \
  --allow-low-rating
```

Commit + push only YOUR slugs' preview dirs (other workers share the repo):

```bash
cd /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs && \
git add public/medium/<slug>/ && git commit -m 'chore: <slug> image audit v<N>' && \
git push origin main   # if rejected: git pull --rebase origin main && git push
```

Deploy (from the main Mac) and verify:

```bash
export PATH=/usr/local/bin:$PATH
gh workflow run 'Cloudflare Pages Fallback Deploy' -R appDevelopment-tech/maxpetrusenko.com --ref main
gh run list && gh run watch <id> -R appDevelopment-tech/maxpetrusenko.com --exit-status  # retry once on fonts.gstatic.com flakes
curl -s -o /dev/null -w '%{http_code}' 'https://www.maxpetrusenko.com/medium/<slug>/'  # expect 200
```

Update version.json + workflow.json on the mini last.

## Pitfalls (all hit in production 2026-08-16)

- **cp with multiple sources fails unless the destination dir exists** — copy
  shortlist files one at a time.
- **Inline multi-command SSH with nested quotes mangles regexes** (`grep -E
  '^#{1,3}'` blew up inside eval). Write the loop to a local script, scp it,
  run `ssh mini 'bash /tmp/script.sh'`.
- **yt-dlp DRM 403**: default + tv clients refused the iran video; 
  `--extractor-args "youtube:player_client=web_embedded"` downloaded it fine
  (89MB, 39.5 min). Try clients in order: web_embedded → mweb → android → ios.
- **Keep at most ONE person frame per article, only if it shows something
  interesting.** A named individual's face on a quote card (e.g. "ASHA SHARMA"
  on a cost-warning card) still fails — swap for the text-only card or crop.
- **Attribution on-screen can contradict the article** — a frame naming a
  person whose quotes the article deliberately attributes to the company
  ("Microsoft said") must be skipped or captioned "as shown in the source
  video".
- **Batch-delegation tail**: leaf workers often hit the 50-call iteration cap
  mid-tail (this session included — audit + extraction + OCR done, final
  selection/deploy left staged). Orchestrator must finish: select winners from
  the staged shortlist → swap → export → commit/push → deploy → curl-verify.
- **`set -- $spec` does NOT word-split in zsh** — a `for spec in "slug
  article-vN.md"; do set -- $spec; ...` loop silently fails (zsh doesn't split
  unquoted variables like bash). Run the export/commit tail explicitly per
  slug, or use a bash array.
- **Verify new images on the LIVE page, not just the local export** — after
  deploy, curl the live URL and grep for the new basenames; a grep for a
  substring with a dash mismatch (e.g. checking `frame-06-market-chart` against
  a page that serves `frame-06-market-chart.jpg`) can false-negative, so grep
  the actual `src="..."` values. Also grep the LOCAL export for broken paths
  before pushing: every `src` must resolve to a file in the slug dir.
