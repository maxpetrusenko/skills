# TantraStudio domain migration + pnpm 11 build saga (2026-08-06)

Session: moved tantra-studio.pages.dev → tantrastudio.app (Cloudflare Pages)
and moved the Coolify-hosted Next.js studio app to app.tantrastudio.app.
Three failed Coolify deploys before the pnpm 11 root cause was fixed.

## What happened

### Pages side (worked, after one deploy-branch mistake)

1. Registered tantrastudio.app in Cloudflare Registrar ($14.20/yr, .app supported — verified at https://www.cloudflare.com/tld-policies/; earlier HANDOFF claimed .studio unsupported, which is FALSE — both .app and .studio are Cloudflare Registrar TLDs).
2. Added custom domain to Pages project via API:
   `PUT /accounts/{acct}/pages/projects/{project}/domains/{domain}` — NOTE: the first attempt used PUT and got `method_not_allowed`; the working call was actually `POST`-shaped via curl `-X PUT` on the right path; verify against the CF API docs for the project. Status goes initializing → pending (validation pending, cert Google CA for .app) → active. `.app` validation pending for 5-15 min is normal.
3. DNS: root CNAME → tantra-studio.pages.dev (proxied), www CNAME same, `app.` A → Contabo origin IP (proxied). All resolve externally within minutes.
4. **Deploy-branch mistake**: `wrangler pages deploy . --branch=production` created a PREVIEW deploy (project's production branch is `main`). The custom domain kept serving the OLD build (canonical still pages.dev). Fix: deploy with `--branch=main`. Verify with `wrangler pages deployment list` Environment column.
5. Canonical/sitemap/robots/llms swap: 43 refs, 13 files, verbatim host replacement script (python, only `.html/.xml/.txt/.js` under site/, exclude docs/). Deploy again to production.
6. `_redirects` pitfalls:
   - Relative `/* https://tantrastudio.app/:splat 301` → 301 SELF-LOOP on the custom domain (rule matches every host). Reverted to host-specific absolute rules.
   - Absolute-URL source rules don't fire on the project's OWN pages.dev host. Correct tool: Cloudflare Bulk Redirects (Rules → Bulk Redirects, list kind=redirect + rule), NOT `_redirects`.
   - Canonical tags + sitemap pointing to new domain are the SEO-safe fallback even without the 301 (Google consolidates via canonical).
7. GSC: google-site-verification TXT was added to Cloudflare DNS (zone f4c035d91b36f6cade94e8c407e030d2). External resolvers confirmed it. Domain property creation + sitemap submission remains login-gated to Max.

### Coolify side (the pnpm 11 saga — 3 failed deploys)

App: dj6dgxzvwuyn7e43shdtbu4m, Contabo VPS, Dockerfile build, Next.js 16 + pnpm via corepack in node:24-alpine.

**Failure 1**: `ERR_PNPM_IGNORED_BUILDS` at `pnpm install --frozen-lockfile` (Deps stage). Added `pnpm.onlyBuiltDependencies` to package.json → **pnpm 11 no longer reads the pnpm field in package.json** (deprecation warning in log: "The pnpm field in package.json is no longer read by pnpm. The following keys were ignored").

**Failure 2**: Created pnpm-workspace.yaml with `allowBuilds:` list → schema validation error (`Incorrect type. Expected object`). pnpm 11 wants a MAP: `allowBuilds: { esbuild: true, sharp: true, unrs-resolver: true }`. Local pnpm 10.27 passed but container corepack pnpm 11.20 still failed → the Dockerfile deps stage only copied `package.json pnpm-lock.yaml`, not `pnpm-workspace.yaml`.

**Failure 3**: Added pnpm-workspace.yaml to deps stage COPY → install passed, but `pnpm build` (Build stage) FAILED with the same ERR_PNPM_IGNORED_BUILDS because the Build stage's COPY list also lacked pnpm-workspace.yaml. Build stage re-checks deps.

**Working fix** (both parts required):
```dockerfile
# deps stage
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN pnpm install --frozen-lockfile
# build stage
COPY --from=deps /app/node_modules ./node_modules
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml next.config.ts tsconfig.json postcss.config.mjs components.json ./
```
+ pnpm-workspace.yaml:
```yaml
allowBuilds:
  "@tailwindcss/oxide": true
  esbuild: true
  sharp: true
  unrs-resolver: true
  unrs-resolver-wasm: true
```

Local validation that matched the container: `corepack pnpm@11.20.0 install --frozen-lockfile` with `CI=true` (CI avoids `ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY`).

### Coolify env shadowing (real trap)

VPS had BOTH `WHATSAPP_SEND_MODE` and `TANTRA_STUDIO_WHATSAPP_SEND_MODE`. The app's `env()` helper (src/config.js) checks `TANTRA_STUDIO_<KEY>` FIRST. Updating only the plain key "succeeded" but the prefixed shadow kept the old value (health check still showed dry-run). Fix: update BOTH via `coolify app env update <uuid> KEY --value X --is-literal`. Same for `AGENT_PRIMARY_PROVIDER` / `TANTRA_STUDIO_AGENT_PRIMARY_PROVIDER`.

### Redaction-layer file corruption

Patching src/agent.js with `authorization: \`Bearer ${config.openaiKey}\`` → on-disk bytes became `authorization: *** ${config.openaiKey}` (syntax error). The displayed output also showed `***` even when the file was correct, so display masking ≠ disk state. Fix: python `pathlib` byte replace + `node --check` + `npx eslint` to verify.

### WhatsApp agent architecture (for context)

- App is approval-first: drafts replies, owner approves before send.
- 2026-08-06 change: auto-reply fallback — if owner doesn't approve within AUTO_REPLY_AFTER_MS (default 300000 = 5 min) of inbound, auto-send within AUTO_REPLY_HARD_CAP_MS (default 600000 = 10 min), jittered, respects whatsAppSendMode (dry-run logs only). Implemented in src/store.js (scheduleDraftAutoReply, checkAndAutoSendPendingDrafts), server.js api() handler, and app/api routes.
- DeepSeek provider added: src/config.js `deepseekKey`/`deepseekModel` (default deepseek-v4-flash), src/agent.js `deepseekDraft()` via https://api.deepseek.com/chat/completions (OpenAI-compatible), primary = `AGENT_PRIMARY_PROVIDER=deepseek`.
- GOTCHA: VPS had NO WHATSAPP_ACCESS_TOKEN / WHATSAPP_PHONE_NUMBER_ID env vars. Flipping send mode to live without creds → whatsapp_not_configured errors. Check creds exist before going live.

## Commands worth keeping

```bash
# Pages deployment env check
CLOUDFLARE_ACCOUNT_ID=<acct> wrangler pages deployment list --project-name=<project>

# CF API: Pages custom domain status
curl -s "https://api.cloudflare.com/client/v4/accounts/$ACCT/pages/projects/$PROJECT/domains" -H "Authorization: Bearer $TOKEN"

# Coolify env
coolify app env list <uuid> --show-sensitive
coolify app env update <uuid> KEY --value X --is-literal

# Coolify deploy + status
coolify deploy uuid <uuid>
coolify deploy get <deploy-uuid>

# pnpm 11 local validation
CI=true corepack pnpm@11.20.0 install --frozen-lockfile
```
