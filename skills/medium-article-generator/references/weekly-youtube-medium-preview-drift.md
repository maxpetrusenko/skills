# Weekly YouTube → Medium preview drift

Use this for Hermes cron runs that poll the `Create Article` YouTube playlist and manage public Medium previews.

## Durable lesson

A run with no new eligible playlist video can still have useful work: previously verified public previews can drift stale after later site/package changes. Do not stay silent merely because every playlist item already has a package.

## Recommended check

1. Fetch the monitored playlist first.
2. Map each current YouTube ID to an existing article package.
3. If all are already packaged, verify every pending/review/approved public preview from the clean public URL, not just the newest package.
4. Require each URL to return HTTP 200 and contain:
   - `noindex`
   - the current final title from `article-vN.md` / `version.json`
   - one unique source/research marker
5. If a preview fails because the title or marker is stale, re-export only that package, deploy the public site, and rerun verification for all current previews.
6. Record the repair in the package `workflow.json` / `version.json` and the playlist state.

## Proof pattern

Use the existing Social Poster scripts where available:

```bash
npm run articles:export-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --article article-vN.md \
  --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs

cd /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs
npm run pages:build
doppler run --project api_keys --config prd -- \
  npx wrangler pages deploy .vercel/output/static \
  --project-name maxpetrusenko-nextjs \
  --branch main \
  --commit-dirty=true

cd /Users/maxsmacmini/Desktop/Projects/social-poster
npm run articles:verify-public-preview -- \
  --package data/article-workspace/articles/<slug>
```

## Reporting rule

If no new article was created but a preview was repaired, report `DONE_WITH_CONCERNS`, not `[SILENT]`. Include the clean URL verification and any remaining Medium visible-UI blockers.
