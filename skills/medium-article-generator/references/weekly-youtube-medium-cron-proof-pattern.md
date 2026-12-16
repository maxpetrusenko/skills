# Weekly YouTube → Medium cron proof pattern

Use this reference when the scheduled Hermes job creates review-ready Medium article packages from Max's monitored YouTube playlist.

## Durable pattern

1. Read `docs/hermes/weekly-youtube-medium-article.md` first, then the Medium visible UI mutation/proof-reviewer gates before any Medium draft, preview, publish, or schedule mutation.
2. Process at most one new playlist video. Use `yt-dlp --flat-playlist --dump-json 'https://www.youtube.com/playlist?list=PLOgmJw9hZGS8'` and skip any YouTube ID already represented under `data/article-workspace/articles/`.
3. Capture source proof into the package, not just prose:
   - `sources/youtube/transcript.md`
   - `sources/youtube/metadata.json`
   - `sources/source-notes.md`
   - `sources/youtube/frames.md`
   - `workflow.json` story engine and source discovery proof
4. Public body rules that should be machine-scanned before export:
   - no timestamp links or timestamp captions
   - no repeated source-recapping voice such as `the source says`, `the video shows`, `the conversation`
   - no generic caveat blocks like `Reality check`, `Limitations`, or detached `Practical takeaways`
   - important factual claims get nearby source links
5. Use source frames only when they carry story evidence. Prefer infographic/process/visual-sequence/body/system visuals. Reject presenter-only frames unless the person is contextually important. Record rejected frames in `sources/youtube/frames.md`.
6. Export with Social Poster’s package exporter and verify externally:
   ```bash
   npm run articles:export-public-preview -- \
     --package data/article-workspace/articles/<slug> \
     --article article-vN.md \
     --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs

   npm run pages:build
   doppler run --project api_keys --config prd -- \
     npx wrangler pages deploy .vercel/output/static \
       --project-name maxpetrusenko-nextjs --branch main --commit-dirty=true

   npm run articles:verify-public-preview -- \
     --package data/article-workspace/articles/<slug> \
     --marker '<unique source/research marker>'
   ```
7. Add GStack/browser proof when available: page title, `noindex,nofollow`, unique marker, image natural widths/HTTP 200, console errors, screenshot path.
8. Matrix notification fallback:
   - Try `hermes send --to matrix:hermes --file <message> --json`.
   - If alias resolution fails, run `hermes send --list matrix --json` and send to the exact Matrix target id with Python/Node argv, preserving the literal `$THREAD_ID`.
   - Record the Matrix `message_id` in `workflow.json`.

## Medium scheduling blocker rule

After Max approves a preview, Medium update/schedule still requires visible UI proof. In a non-interactive cron turn, if there is no permitted visible Medium editor/submission control surface, do **not** use browse CLI, CDP, DOM scripts, Medium private APIs, cookie inspection/import, AppleScript, accessibility-tree dumps, Playwright/Puppeteer, or direct HTTP mutation. Record a `medium_schedule_blocked` / `blocked_visible_medium_ui_not_available_in_cron` object in `workflow.json`, notify Matrix with the exact blocker, and stop.

## Why this exists

The cron workflow’s completion proof is external-surface proof, not internal status. A package is not review-ready until the public URL returns HTTP 200 with the title and marker and Matrix notification succeeds. A Medium schedule is not complete until the visible Medium Stories row proves exact title/date/time.