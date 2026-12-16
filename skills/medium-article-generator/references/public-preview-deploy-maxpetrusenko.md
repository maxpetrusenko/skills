# Public preview deploy notes for maxpetrusenko.com

Use this when a YouTube-to-Medium package exports a preview under `maxpetrusenko.com/nextjs/public/medium/<slug>/` and the public URL is still 404.

Observed working path on max-mini:

```bash
cd /Users/maxsmacmini/Desktop/Projects/social-poster
npm run articles:export-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --article article-vN.md \
  --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs

cd /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs
# Full deploy may fail predeploy when the shell lacks Cloudflare env, even if Doppler has it.
doppler run --project api_keys --config prd -- npx @cloudflare/next-on-pages || true
# If .vercel/output/static exists and contains the preview, deploy that output directly.
doppler run --project api_keys --config prd -- \
  npx wrangler pages deploy .vercel/output/static --project-name maxpetrusenko-nextjs

cd /Users/maxsmacmini/Desktop/Projects/social-poster
npm run articles:verify-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --marker '<unique source marker>'
```

Notes:

- `npm run deploy` in the website repo may fail at `verify-predeploy` with missing `CLOUDFLARE_API_TOKEN` in the plain shell. Prefer Doppler `api_keys/prd` on max-mini.
- `@cloudflare/next-on-pages` can print `Invalid prerender config for /medium/[slug]` and exit nonzero while still producing a usable `.vercel/output/static`. Check for the preview files under `.vercel/output/static/medium/<slug>/` before declaring deploy blocked.
- Verify from the external URL, not only from local files. Require HTTP 200, noindex, final title, and one unique source/research marker.
- If a just-deployed URL appears stale, retry the external fetch with `Cache-Control: no-cache` and verify again. Do not record the stale response as final proof unless the fresh fetch still fails.
