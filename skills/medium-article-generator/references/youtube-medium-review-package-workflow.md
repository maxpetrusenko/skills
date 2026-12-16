# YouTube → Medium review package workflow

Use this reference when generating a Medium article package from a YouTube source, especially scheduled/cron jobs that must stop at review.

## Durable workflow

1. Select at most one eligible video per run.
   - Prefer the monitored playlist when provided before falling back to liked videos or broader feeds.
   - Skip any YouTube ID that already has a package under `data/article-workspace/articles/`.
2. Build from the actual source storyline.
   - Fetch video metadata and transcript/captions.
   - Read the video description and any linked source document.
   - If captions are in a non-English language, preserve the original transcript artifact and write the article from the translated/understood storyline, not from the topic alone.
3. Select source frames only when they carry story value.
   - Good: source-paper screenshots, charts, evidence slides, infographics, biological/technical animations, visual sequences, or contextually important people/places.
   - Avoid presenter-only frames unless the person is the point of the section.
   - Save a contact sheet or frame-selection note under `artifacts/images/` or `artifacts/sources/`.
4. Preserve article package shape.
   - `vNNN/article.md` for each loop.
   - `article-medium.md` for the final Medium-ready draft.
   - `overview.json` with title, slug, source URL, YouTube ID, review status, ratings, loop count, and preview URL.
   - `artifacts/sources/` for transcript, metadata, source notes.
   - `artifacts/images/` for selected source frames.
   - `artifacts/evals/` for rating summaries and anti-slop reports.
5. Iterate until the strict gate passes.
   - Use at least a source-faithful adversarial reviewer, a Medium-quality reviewer, and an anti-AI-slop/claim-hygiene reviewer.
   - Feed each loop's critique into the next pass.
   - Use the stricter source-faithful/claim-hygiene score as the gate when reviewers disagree.
   - Do not stop at 8.x when the task asks for 9.5+.
6. Run the anti-AI-slop pass before export.
   - Source-scaffolding cleanup: remove “the video/source document/paper on screen/for an article” residue unless attribution is needed.
   - Negation scan: preserve “not a cure,” “not proof of consciousness,” “not human proof from animal/organoid models,” etc.
   - Generic transition scan: cut repeated “pattern/backstage/map/hidden process” abstraction.
   - High-definition noun pass: prefer exact mechanisms and study types.
   - Title/subtitle gate: make the promise specific and caveated.
7. Stop at review.
   - Do not publish to Medium.
   - Do not create/update a Medium draft until Max approves the local/public preview.

## Public preview verification

When a noindex public preview is required:

- Generate static HTML with `<meta name="robots" content="noindex,nofollow">`.
- Verify the local/static file contains the title and noindex meta before deploying.
- If deploying to `maxpetrusenko.com`, the likely repo is `maxpetrusenko/maxpetrusenko.com` (moved to `appDevelopment-tech/maxpetrusenko.com`) with static assets under `nextjs/public/medium/<slug>/`.
- Pushing a file is not proof. Dispatch or wait for the real deploy pipeline, then fetch the custom domain and verify HTTP 200, expected title, and noindex meta.
- A fallback GitHub Pages URL proving the file exists is useful, but it is not a substitute for custom-domain verification.

## Notification payload

When ready, notify with:

- Title
- Source URL
- Final rating and loop count
- Public preview URL
- Package path
- Next action: “Review/approve preview; only then create/update Medium draft.”

If blocked, write the blocker into the package and notify the exact missing dependency, auth issue, permission issue, or deploy verification failure.
