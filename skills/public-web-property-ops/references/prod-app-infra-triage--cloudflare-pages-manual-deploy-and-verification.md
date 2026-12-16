# Cloudflare Pages manual deploy + content-risk verification

Use this when a static/Next.js site needs an immediate production publish and GitHub-only deployment is too slow or absent.

## Pattern

1. Verify locally before publishing:

```bash
cd nextjs
npm run verify:predeploy
npm run pages:build
```

2. Deploy the Next.js Pages project with explicit account and commit metadata:

```bash
set -a
[ -f ../.env ] && . ../.env
set +a
CLOUDFLARE_ACCOUNT_ID=<account_id> \
  npx wrangler pages deploy .vercel/output/static \
  --project-name=<pages-project> \
  --branch=main \
  --commit-hash=$(git -C .. rev-parse HEAD) \
  --commit-message="$(git -C .. log -1 --pretty=%s)" \
  --commit-dirty=true
```

3. For standalone static Pages projects, confirm the production branch. Some projects use `production`, not `main`. A deploy to the wrong branch creates only a preview URL while the custom domain keeps serving old content.

```bash
CLOUDFLARE_ACCOUNT_ID=<account_id> npx wrangler pages deployment list --project-name=<project>

# If production branch is `production`:
CLOUDFLARE_ACCOUNT_ID=<account_id> \
  npx wrangler pages deploy <static-dir> \
  --project-name=<project> \
  --branch=production \
  --commit-hash=$(git rev-parse HEAD) \
  --commit-message="$(git log -1 --pretty=%s)" \
  --commit-dirty=true
```

## Verification probe

After deploy, verify the custom domain, not only the preview URL.

```bash
python3 - <<'PY'
from urllib.request import Request, urlopen
urls = [
  'https://www.example.com/path',
  'https://subdomain.example.com/',
]
terms = ['Ubud','Bali','Rp ','$111','$222','$333','ProfessionalService','LocalBusiness','addressLocality','priceRange']
for url in urls:
    req = Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'})
    txt = urlopen(req, timeout=20).read().decode('utf-8','ignore')
    hits = {t: txt.count(t) for t in terms if t in txt}
    print(url, hits or 'OK')
PY
```

## Pitfalls

- `wrangler pages deploy --branch=main` may be a preview deploy if the Pages project production branch is configured as `production`.
- The deploy success URL is not proof that the custom domain changed. Fetch the custom domain and scan for the risky/residual text.
- If Wrangler membership lookup fails but lists accounts, set `CLOUDFLARE_ACCOUNT_ID=<account_id>` in the environment; this avoids guessing the wrong account.
- Schema risk can survive visible copy cleanup. Scan rendered HTML for `ProfessionalService`, `LocalBusiness`, `addressLocality`, and `priceRange`, not just page text.