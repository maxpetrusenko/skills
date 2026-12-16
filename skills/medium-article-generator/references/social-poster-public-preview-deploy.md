# Social Poster Medium Public Preview Deploy Notes

Use when a YouTube-to-Medium package has a correct local preview under `maxpetrusenko.com/nextjs/public/medium/<slug>/`, but the public URL still serves stale or missing content.

## Verified repair pattern

From `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs`:

```bash
doppler run --project api_keys --config prd -- npm run pages:build
```

Then verify the generated output contains the intended preview file before deploying:

```bash
test -f .vercel/output/static/medium/<slug>/index.html
python3 - <<'PY'
from pathlib import Path
body = Path('.vercel/output/static/medium/<slug>/index.html').read_text(errors='replace')
print('<expected title>' in body, '<source marker>' in body)
PY
```

Deploy the built output directly with Wrangler through Doppler:

```bash
doppler run --project api_keys --config prd -- \
  npx wrangler pages deploy .vercel/output/static \
  --project-name maxpetrusenko-nextjs
```

Then rerun Social Poster verification from `/Users/maxsmacmini/Desktop/Projects/social-poster`:

```bash
npm run articles:verify-public-preview -- \
  --package data/article-workspace/articles/<slug> \
  --marker '<source marker>'
```

## Pitfalls

- `npm run pages:build` may still produce a usable `.vercel/output/static` even if `@cloudflare/next-on-pages` exits non-zero because of invalid prerender config warnings. Treat the output directory and file-content check as the handoff proof before deploy.
- `scripts/deploy.mjs` invokes `wrangler` directly. If it fails without useful output in a cron shell, use `npx wrangler pages deploy ...` instead of declaring deploy blocked.
- Public preview proof must be the clean custom-domain URL returning HTTP 200 with `noindex`, final title, and a unique source/research marker. Local HTML is not enough.