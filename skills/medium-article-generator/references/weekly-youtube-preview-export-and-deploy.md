# Weekly YouTube Medium preview export and deploy notes

Use this when running the Hermes-owned YouTube-to-Medium factory from Social Poster.

## Source discovery

- Check the monitored playlist first: `yt-dlp --no-update --flat-playlist --dump-json 'https://www.youtube.com/playlist?list=PLOgmJw9hZGS8'`.
- Build the duplicate guard from package metadata under `data/article-workspace/articles/**/{workflow,version,sources/youtube/*.json}`. Prefer explicit `id`, `videoId`, `youtubeId`, `sourceVideoId`, and `sourceUrl` matches over broad regex hits in arbitrary JSON because subtitle language names and metadata can create false positives.
- If every playlist item already has a package, only then inspect liked videos with authenticated browser cookies, for example `yt-dlp --no-update --flat-playlist --cookies-from-browser chrome --dump-json 'https://www.youtube.com/playlist?list=LL'`.

## Transcript extraction

When `yt-dlp --write-auto-subs` does not create a subtitle file but `--dump-json` exposes `automatic_captions`, read the `json3` timedtext URL directly, then convert `events[].segs[].utf8` into timestamped transcript notes. Keep timestamps in `sources/youtube/transcript.md`, not in the public article body.

## Source-frame visuals

- Download a modest source video copy, extract candidate frames with `ffmpeg -ss <timestamp> -frames:v 1`, and create a small contact sheet for visual review.
- Prefer frames that show a concept, visual sequence, artifact, chart, or story-relevant moment. Reject presenter-only or transitional/ambiguous frames.
- Final public art must avoid visible timestamps, non-English infographic text, logos/watermarks, and readable UI chrome unless the text itself is the subject.

## Exporter gate metadata shape

`npm run articles:export-public-preview` expects specific eval metadata shapes:

- `evals/title-vN.json` needs `articleFile`, at least 10 candidates, and top-level `candidateCount`, `chosenTitleScore`, and `chosenSubtitleScore` (or equivalent `titleGate` fields). A nested `chosen.titleScore` alone is not enough.
- `evals/prepublish-vN.json` needs `articleFile` plus one of `status: "passed"`, `qualityReviewerVetoCleared: true`, `veto: false`, or an explicit reviewable blocker. Put numeric critical dimensions under `dimensions`; omit pass/fail operational gates such as Matrix and Medium scheduling from `dimensions` or the exporter will treat them as below-target numeric failures.
- `version.json.articleFile` and the latest eval `articleFile` must match the article being exported.

## Public preview deployment

On max-mini, exporting files into `maxpetrusenko.com/nextjs/public/medium/<slug>/` is not enough. The public URL can remain 404 until the site is rebuilt and deployed.

If the `maxpetrusenko.com` checkout has unrelated dirty changes, use the clean-worktree path:

1. `git worktree add --detach /tmp/maxpetrusenko-preview-deploy-<ts> HEAD`
2. `rsync -a --delete <dirty>/nextjs/public/medium/ <worktree>/nextjs/public/medium/`
3. From `<worktree>/nextjs`, run:
   - `doppler run --project api_keys --config prd -- node scripts/verify-predeploy.mjs`
   - `doppler run --project api_keys --config prd -- npm run pages:build`
   - `doppler run --project api_keys --config prd -- npx wrangler pages deploy .vercel/output/static --project-name maxpetrusenko-nextjs --branch main`
4. Verify externally with `npm run articles:verify-public-preview -- --package <pkg> --public-base-url https://www.maxpetrusenko.com --marker '<unique marker>'`.

Record the preview proof in `workflow.json.publicPreview` only after the external URL returns HTTP 200 with `noindex`, final title, and a unique source/research marker.

## Medium mutation reminder

Creating/updating/scheduling Medium remains blocked until Max approves the preview and the already-open visible Medium editor/submission UI is reachable. Do not use `gstack browse`, CDP, DOM, API, cookies, AppleScript, accessibility-tree dumps, or Playwright fallback for Medium mutation without same-turn explicit approval.