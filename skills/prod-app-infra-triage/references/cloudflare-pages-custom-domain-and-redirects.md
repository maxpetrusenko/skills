# Cloudflare Pages custom domain + _redirects pitfalls

Field-tested 2026-08-06 moving tantra-studio.pages.dev → tantrastudio.app
(CF Registrar .app, Pages project tantra-studio, production branch `main`).

## 1. NEVER use relative /* rules in Pages `_redirects` on a project with a custom domain

A relative source matches EVERY host serving the project — including the
custom domain itself. This creates a 301 loop on the custom domain:

```text
# WRONG — tantrastudio.app 301 → tantrastudio.app → loop
/ https://tantrastudio.app/ 301
/* https://tantrastudio.app/:splat 301
```

Verify BEFORE and AFTER any redirect deploy:

```bash
curl -s -o /dev/null -w "%{http_code}\n" --resolve tantrastudio.app:443:<cf-ip> "https://tantrastudio.app/?cb=$RANDOM"
```

If it returns 301 (not 200), you have a loop. Fix: host-specific absolute
sources only:

```text
# CORRECT — only the OLD host redirects
https://tantra-studio.pages.dev/* https://tantrastudio.app/:splat 301
https://tantra-studio.pages.dev/ https://tantrastudio.app/ 301
```

## 2. Pages `_redirects` host rules do NOT fire on the project's own *.pages.dev host

Even the correct absolute-URL `_redirects` won't redirect requests to
`<project>.pages.dev` — Cloudflare intentionally does not apply host-based
redirect rules to the project's own default pages.dev hostname (confirmed
2026-08-06; documented solution is Bulk Redirects). So:

- Don't fight the pages.dev host with `_redirects`; use Bulk Redirects if a
  301 off pages.dev is truly required (needs Rules/Bulk Redirects token
  permission), or
- Accept canonical consolidation: pages.dev still serves 200 but the HTML
  carries `<link rel="canonical" href="https://<newdomain>/...">` + the
  sitemap points at the new domain. Google consolidates the old host to the
  canonical; that is the pragmatic path when the API token lacks Rules perms.

## 3. Bind sequence for a CF-Registered domain to a Pages project

Registered in Cloudflare Registrar → domain lives in CF DNS from birth →
binding is instant (no NS migration):

1. Add custom domain to the Pages project (POST to
   `/accounts/{account}/pages/projects/{project}/domains/{domain}` — PUT on
   that path returns `method_not_allowed`; the CF dashboard "Custom domains →
   Set up a custom domain" is the reliable UI path).
2. Add DNS records in the zone:
   - root + www: `CNAME <domain> → <project>.pages.dev` (proxied, TTL auto)
   - subdomain for a separate app (e.g. Coolify): `A app.<domain> → <origin-ip>` (proxied)
3. Domain status goes `initializing → pending → active`. For .app, cert is
   Google CA (`.app` forces HTTPS). `verification_data.active` can precede
   `validation_data.active`; the HTTP validation self-resolves once the edge
   can reach the origin. Give it ~5-15 min; do NOT rebuild the site to "fix"
   a pending validation.
4. Verify the custom domain, NOT the preview URL:
   `curl -sI --resolve <domain>:443:<cf-edge-ip> https://<domain>/` → 200.
   Local resolver may show `Could not resolve host` right after registration
   even when all 4 public resolvers + `dig +trace` are fine — that is stale
   negative caching; `dscacheutil -flushcache` / browser hard-refresh, not a
   real outage (and not a reason to touch DNS).

## 4. Wrangler deploy branch gotcha

`wrangler pages deploy . --branch=production` creates a PREVIEW deployment
when the project's production branch is `main` — the custom domain keeps
serving the old production build. Check first:

```bash
wrangler pages deployment list --project-name=<project>   # read Environment + Branch columns
wrangler pages deploy . --project-name=<project> --branch=main --commit-dirty=true
```

If two accounts exist, add `CLOUDFLARE_ACCOUNT_ID=<account_id>` explicitly or
wrangler picks the first account and the deploy lands on the wrong one.

After a stale-canonical scare: fetch with a cache-buster
(`?cb=$RANDOM`) and confirm the new canonical is live on the custom domain,
not just on the production alias URL.

## 5. Canonical swap discipline (sitewide host rename)

When moving a static site to a new domain: verbatim-replace ONLY the hostname
across deployable files (`*.html *.xml *.txt *.js`), then verify
before/after counts (old host 0, new host == before). Do not let a worker
rewrite copy during a host swap (scope creep). Scope the file list to
deployable files only (exclude docs/, templates/).
