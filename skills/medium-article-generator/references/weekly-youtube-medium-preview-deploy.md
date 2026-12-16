# Weekly YouTube-to-Medium preview export/deploy notes

Use this when a cron run creates a review-ready YouTube article package and must make the noindex preview phone-visible on `maxpetrusenko.com`.

## Pattern that worked

1. Export from `social-poster` only after the package has passed title, prepublish, story, standalone-voice, and anti-slop gates:

```bash
cd /Users/maxsmacmini/Desktop/Projects/social-poster
npm run articles:export-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --article article-vN.md \
  --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs
```

2. If `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com` is dirty with unrelated work, do not deploy that checkout directly. Use a clean detached worktree, then copy only retained public Medium previews from the live checkout:

```bash
MAIN_REPO=/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com
MAIN_NEXT="$MAIN_REPO/nextjs"
WT_BASE=/tmp/maxpetrusenko-preview-deploy-<slug>
rm -rf "$WT_BASE"
cd "$MAIN_REPO"
git worktree add --detach "$WT_BASE" HEAD
mkdir -p "$WT_BASE/nextjs/public"
rsync -a --delete --exclude='.tmp-*' "$MAIN_NEXT/public/medium/" "$WT_BASE/nextjs/public/medium/"
cd "$WT_BASE/nextjs"
npm run pages:build
```

3. Deploy the Pages build to production with the main branch, otherwise Cloudflare creates only a preview deployment and the clean `www.maxpetrusenko.com` URL can stay 404:

```bash
doppler run --project api_keys --config prd -- \
  env PATH="$PWD/node_modules/.bin:$PATH" \
  wrangler pages deploy --project-name maxpetrusenko-nextjs --branch main .vercel/output/static
```

4. Verify the production URL from outside the local machine:

```bash
cd /Users/maxsmacmini/Desktop/Projects/social-poster
npm run articles:verify-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --marker '<unique source/research marker>'
```

External fetch/browser verification should return HTTP 200 and contain: noindex, final title, and the unique marker.

## Pitfalls

- `node scripts/deploy.mjs` without `--branch main` can deploy to a preview alias like `head.maxpetrusenko-nextjs.pages.dev` while production still returns 404. For review URLs, production proof is the gate.
- The exporter can fail the Max Voice Anti-Formula Gate on paired aphorisms such as `X can... X can...`. Rewrite those as connected mechanism prose, then re-export.
- Do not mark review-ready from exported local HTML alone. The phone URL must be externally verified after deployment.
- Do not mutate Medium in this phase. Preview + Matrix review notice comes first; Medium update/schedule requires durable approval and the visible Medium UI mutation gate.
