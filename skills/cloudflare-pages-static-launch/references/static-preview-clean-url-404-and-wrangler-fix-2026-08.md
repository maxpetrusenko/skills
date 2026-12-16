# Static preview deploy: clean-URL 404 trap + wrangler direct-deploy fix

Hit 2026-08-28 on maxpetrusenko.com `/medium/<slug>/` noindex previews. A green `-L` verification was reported, but the user saw a 404 ("dont see article"). This is the correction to the older `static-pages-deploy-verify-2026-08.md` guidance.

## The trap: `curl -L` returning 200 does NOT prove the clean URL works

The clean URL is `https://<domain>/<path>/<slug>/`. `curl -L` on it walks:

```
/<path>/<slug>/            -> 308 -> /<path>/<slug>
/<path>/<slug>             -> 307 -> /<path>/<slug>/index.html
```

and lands on `index.html` **200 with the intended content** — even when a real browser on the clean URL gets the **app's not-found page**. If the site is a Next.js/App-Router host whose `app/<path>/[slug]/page.tsx` does

```ts
const dir = join(process.cwd(), "public", "<path>", slug);
if (!existsSync(dir)) notFound();           // clean URL hits THIS
const html = await readFile(join(dir, "index.html"));
```

then a freshly-added slug 404s on the clean URL (renders the platform 404, not your content) while `/<slug>/index.html` appears fine under `-L`.

**Verification rule:** always verify the CLEAN URL with a browser-like client (`web_extract` on the clean URL, or a headed browser), and confirm the article *body* markers (not just the `<title>`). `web_extract` surfaced the 404 that `curl -L` masked.

## Root cause: the workflow_dispatch GHA build didn't ship a brand-new static subfolder

Deploying via a repo GitHub Actions `workflow_dispatch` that builds in CI then runs `wrangler pages deploy .vercel/output/static --project-name=<proj> --branch=main` did **not** reliably promote a newly-added static folder under `public/<path>/<slug>/`. Confirmed facts even when the deploy "succeeded":
- branch/commit contained the files (`git ls-tree`),
- workflow `headSha` matched the branch tip,
- a NORMAL local `npm run pages:build` of the same commit DID emit `public/<path>/<slug>/index.html` + `<slug>.html` + `<slug>.rsc`.

Yet the live site served the app 404 for the new slug. Re-dispatched CI runs didn't fix it. `_routes.json` had the prefix in neither `include` nor `exclude`, and `_redirects` carried `/<path>/:slug /<path>/:slug/index.html 200`, so the request fell through to the worker function, which `notFound()`ed. Don't rely on the CI workflow to promote a brand-new static preview slug.

## Reliable fix: deploy the locally-verified build output directly

1. Clean worktree off the branch, install, build:
   ```bash
   cd /path/to/site
   git worktree add /tmp/<slug>-wt <branch>
   cd /tmp/<slug>-wt && npm ci && npm run build   # the build that emits .vercel/output/static (or dist)
   ```
2. VERIFY the output contains the intended asset before deploying:
   ```bash
   ls -d .vercel/output/static/<path>/<slug>/            # static dir present
   grep -oE "<title>[^<]*</title>" .vercel/output/static/<path>/<slug>/index.html
   ```
3. Deploy that exact output with the token from the repo `.env` (read it, never echo):
   ```bash
   cd /path/to/site
   CF=$(grep -hE '^(CLOUDFLARE_API_TOKEN|CF_API_TOKEN|CLOUDFLARE_USER_TOKEN)=' .env | head -1 | cut -d= -f2- | tr -d '"' | tr -d "'")
   export CLOUDFLARE_API_TOKEN="$CF"
   npx wrangler pages deploy /tmp/<slug>-wt/.vercel/output/static --project-name=<proj> --branch=main
   ```
   This deploys a full snapshot (existing main content + the new folder), so it doesn't disturb other pages. It gives a `*.pages.dev` deployment URL; verify the custom domain after propagation.

## Verification matrix (do the CLEAN url, browser-like)

```bash
URL="https://<domain>/<path>/<slug>/"
code=$(curl -s -o /dev/null -w "%{http_code}" -L -A "Mozilla/5.0" -H "Cache-Control: no-cache" --max-time 30 "$URL")
html=$(curl -s -L -A "Mozilla/5.0" -H "Cache-Control: no-cache" --max-time 40 "$URL")
echo "$html" | grep -oE "<title>[^<]*</title>"         # final title
echo "$html" | grep -oE "noindex,nofollow"             # preview must be noindex
echo "$html" | grep -oE "<body marker phrase>|<model name>"   # article body markers present
echo "$html" | grep -oE "<removed overclaim phrase>"   # must be empty
```
Cross-check with `web_extract` on the clean URL. Both the deploy hash URL and the custom domain must be 200 with the body.

## Notion Medium DB write (adjacent, same session)

Writing the article row into the Medium tracker data source needs the `ntn` CLI authed as the user (`ntn login`); the openClaw / API / MCP tokens are read-only there (`403 restricted_resource` on create). Create rows with the parent `database_id` (not the data_source_id) and set the status `select` to `Review`. (Also covered by the `notion` skill.)
