# Custom-domain bind, production-branch trap, redirect loop — tantrastudio.app (2026-08-06)

Session detail for `cloudflare-pages-static-launch`. Real incident: moving the
Presence Atelier site from `tantra-studio.pages.dev` to `tantrastudio.app`
(newly registered in Cloudflare Registrar).

## 1. Register domain in Cloudflare Registrar

- `.app` and `.studio` are both supported (verify at
  https://www.cloudflare.com/tld-policies/ — table cells
  `<p class="f2 fw4 ma0 lh-copy">tld</p>` inside `col-lg-3 col-md-3 col-2`).
- Domain born in CF → zone appears automatically with CF nameservers
  (observed: `bruce.ns.cloudflare.com`, `journey.ns.cloudflare.com`).
- Zone is EMPTY of DNS records after registration — you add everything.
- `.app` requires HTTPS (forced) — Pages provides free SSL automatically.
- Max pays at the UI; agents must not touch payment UI. Registrant info on
  the CF form is the legal owner; do NOT put a company name for a not-yet-
  formed LLC (violates ICANN accurate-contact-data). CF redacts WHOIS;
  `.app` registry (Google) doesn't publish personal WHOIS. Transfer registrant
  to the LLC later via dashboard.

## 2. Bind custom domain to Pages via API

wrangler has no `pages project domain` command (checked 4.55.0). Use the API:

```bash
# Token from repo .env.local, e.g. MAXPETRUSENKO_COM_CF_API_TOKEN (do NOT print it)
set -a && source .env.local && set +a
export CLOUDFLARE_API_TOKEN="$MAXPETRUSENKO_COM_CF_API_TOKEN"
export CF_ACCOUNT="f56dca6ee3b28dba800f82fb63f548e0"   # wrangler whoami shows accounts

# POST (PUT /domains/<name> → method_not_allowed; POST is the create op)
curl -s -X POST \
  "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT/pages/projects/tantra-studio/domains" \
  -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"tantrastudio.app"}'
```

Observed lifecycle: `initializing → pending → active`. At ~15 min it was still
`pending` with `verification_data: active` + `validation_data: pending`
(method `http`, cert CA `google`). Do not panic; it cleared to `active`.

## 3. DNS records

```bash
ZONE=$(curl -s "https://api.cloudflare.com/client/v4/zones?name=<domain>" -H "Authorization: Bearer $TOKEN" | python3 -c "import json,sys; print(json.load(sys.stdin)['result'][0]['id'])")
# root CNAME → pages.dev (proxied; CF flattening serves apex)
# www   CNAME → pages.dev
# app.  A     → 173.249.52.27 (Contabo, for the Coolify studio app)
```

All three proxied (`"proxied":true,"ttl":1`).

## 4. THE production-branch trap (cost ~10 min)

Deployed with `wrangler pages deploy . --project-name=tantra-studio --branch=production`
→ landed as **Environment: Preview** (deployment list showed `a4f71afc… Preview /
production`). The custom domain and `production.tantra-studio.pages.dev` alias
kept serving the OLD build (canonical still `tantra-studio.pages.dev`).

Fix: `wrangler pages deployment list --project-name=tantra-studio` — the
Environment column shows the project's production branch is `main`, NOT
`production`. Redeploy with `--branch=main --commit-dirty=true` → landed as
**Environment: Production**. Then canonical check on the custom domain passed.

## 5. The `_redirects` 301-loop trap

First `_redirects` attempt (relative rules):

```text
/ https://tantrastudio.app/ 301
/* https://tantrastudio.app/:splat 301
```

→ `tantrastudio.app` itself started returning 301 (self-loop). Relative rules
match every host serving the project. Reverted to absolute-URL source
patterns:

```text
https://tantra-studio.pages.dev/* https://tantrastudio.app/:splat 301
https://tantra-studio.pages.dev/ https://tantrastudio.app/ 301
```

→ custom domain back to 200. BUT the `*.pages.dev` host still returned 200
(not 301): Pages does not apply host-scoped `_redirects` to the project's own
default host. The documented solution is Bulk Redirects
(`POST /accounts/{acct}/rules/lists` — needs a token with Rules/redirect
permission; the Pages/DNS token lacked it → auth error). Decision: rely on
canonical consolidation instead (old URLs 200 but canonical → new domain;
GSC follows canonicals). Verify loop-freedom after any `_redirects` change:
`curl -sI https://<custom-domain>/` must be 200.

## 6. Coolify studio app move

- App `dj6dgxzvwuyn7e43shdtbu4m` (Tantra Studio Next app) healthy at
  `<old-studio-host>` (Docker, port 3000).
- `coolify app update dj6dgxzvwuyn7e43shdtbu4m --domains "https://<old-studio-host>,https://app.tantrastudio.app"`
  updates the fqdn — but the new domain 503'd ("no available server") while
  the old stayed 200. Forced redeploy (`coolify deploy uuid …`) FAILED (git
  build issue) and did NOT regenerate proxy routes for the new domain.
- Diagnosis technique that isolates edge vs origin:
  `curl -sk https://173.249.52.27/ -H "Host: app.tantrastudio.app"` → 503,
  while `-H "Host: <old-studio-host>"` → 200. That proves the CF edge
  is fine and Coolify's proxy config for the new host never regenerated.
- Lesson: a domain added to a Coolify app only takes effect after a SUCCESSFUL
  deploy; keep the old domain live until the new one verifies.

## 7. Canonical/sitemap swap + redeploy (the good part)

- 13 deployable files, 43 occurrences of old host. Verbatim host replace
  (pages.dev → tantrastudio.app) across html/xml/txt — no other edits.
- Deploy to PRODUCTION branch (see #4).
- Verified live by IP: title + canonical correct, 8 pages 200.

## 8. pnpm 11 Docker build fix (3 failed Coolify deploys → success)

The studio app deploy failed repeatedly at `pnpm install --frozen-lockfile`
with `ERR_PNPM_IGNORED_BUILDS: Ignored build scripts: esbuild@…, sharp@…,
unrs-resolver@…`. Sequence of what was wrong and the final fix:

1. **package.json `pnpm.onlyBuiltDependencies` is dead in pnpm 11.** pnpm
   11.20 (pulled by corepack in node:24-alpine) logs: `The "pnpm" field in
   package.json is no longer read by pnpm. The following keys were ignored:
   onlyBuiltDependencies`. Local pnpm 10.27 honored it (false green).
2. **pnpm 11 replacement = `allowBuilds` map in `pnpm-workspace.yaml`:**
   ```yaml
   allowBuilds:
     "@tailwindcss/oxide": true
     esbuild: true
     sharp: true
     unrs-resolver: true
     unrs-resolver-wasm: true
   ```
3. **The Dockerfile must COPY the workspace file into EVERY stage that runs
   pnpm.** Stage 1 (`deps`) needed it for `pnpm install`; stage 2 (`build`)
   ALSO needed it for `pnpm build` (it re-checks deps and fails separately).
   `COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./` in both.
4. **Reproduce the container env locally before redeploying** — local
   `pnpm install` passes when the workspace file exists in the repo, but the
   Docker build failed because the COPY omitted it. Mimic Docker:
   copy just `package.json pnpm-lock.yaml pnpm-workspace.yaml` into a temp
   dir, run `corepack pnpm@11.20.0 install --frozen-lockfile` with `CI=true`
   (pnpm 11 aborts node_modules purge without TTY unless CI=true).
5. After deps passed, `pnpm build` in the build stage failed on the same
   ignored-builds error (workspace file still not copied there) — same fix,
   second COPY line.

Final commits (TantraStudio main): `fix: approve pnpm build scripts…` →
`fix: use pnpm-workspace.yaml allowBuilds…` → `fix: copy pnpm-workspace.yaml
into build stage too…`. Deploy then finished; both studio domains 200.
