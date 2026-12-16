# Course video Cloud delivery (private R2 + signed URLs) + Coolify deploy

Serve purchased course/session videos to members without making the bucket public.
Storage = Cloudflare **R2** (cheap, zero egress). Gating = app-minted **short-lived signed URLs**.
R2 creds live in Doppler `tantra-studio/prd` (`R2_BUCKET`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `CLOUDFLARE_ENDPOINT`).

## Upload finished MP4s to a private R2 bucket
- Use **AWS CLI multipart**, not wrangler: `wrangler r2 object put` rejects files >~200MB ("is N MiB in size").
  `aws s3 cp <file> s3://<bucket>/<key> --endpoint-url https://<ACCT_ID>.r2.cloudflarestorage.com --region auto --content-type video/mp4`
  handles multi-GB files. 4 parallel workers over N files is fine.
- wrangler `object` commands default to **local** store. To hit real R2 add `--remote` AND pin the account, because an OAuth token may span several accounts:
  `export CLOUDFLARE_ACCOUNT_ID=<ACCT_ID>` then `wrangler r2 object put <bucket>/<key> --file <p> --remote`. `wrangler r2 bucket list` defaults to remote.
- R2 S3 endpoint is **account-level** `https://<account_id>.r2.cloudflarestorage.com` (no bucket suffix). The bucket is separate: `s3://<bucket>/<key>`.
- Keep the bucket **PRIVATE**. Verify before wiring a player: signed GET returns `206` with bytes (Range/seeking works); an unsigned direct URL is denied (bucket private).
- **faststart** is required for web seek/startup: moov atom must precede mdat. Confirm with a moov/mdat offset check or `-movflags +faststart` at encode time.
- Build a **server-side catalog** mapping a stable `videoId` → R2 `key`. The client must never pass a raw R2 key.

## Serve member-gated: private R2 + short-lived signed URLs
- `@aws-sdk/client-s3` + `@aws-sdk/s3-request-presigner` (region `auto`, endpoint, access key/secret).
  `getSignedUrl(client, new GetObjectCommand({Bucket, Key}), { expiresIn: 900 })` (15 min).
- **Do NOT add `ResponseContentType`/`ResponseCacheControl` overrides** to the presigned `GetObjectCommand` — override params apply only to GET, and the object already carries `video/mp4`; the override makes HEAD return `403` (some players HEAD first).
- Gate server-side: auth session + active `paid` entitlement → resolve `videoId` → key from the catalog → mint the short-lived GET URL. Never expose R2 creds to the browser.

## Deploy to Coolify via API (trigger even when a CI gate is red)
- Config at `~/.config/coolify/config.json` lists instances (fqdn + token); use the default instance. App is under `/api/v1/applications/{uuid}`.
- **Set app env vars**: `POST /api/v1/applications/{uuid}/envs` body MUST be exactly `{key, value, is_preview, is_literal, comment}`. Adding `type`, `is_build_time`, `is_required` returns `422 "This field is not allowed."`.
- **List** env vars: `GET /api/v1/applications/{uuid}/envs` (PLURAL `envs`). App details: `GET /api/v1/applications/{uuid}`.
- **Trigger** deploy: `POST /api/v1/deploy` with `{uuid}` → returns `deployments[].deployment_uuid`. **Monitor** `GET /api/v1/deployments/{deployment_uuid}` until `finished`/`failed`.
- The app reads env via `process.env['TANTRA_STUDIO_'+key] || process.env[key]` (see `src/config.js` `env()`), so set either prefixed or plain; plain works.
- The Dockerfile runs `pnpm install --frozen-lockfile` in the container, so only `package.json` + `pnpm-lock.yaml` matter — local `node_modules` is irrelevant.

## Pitfalls
- **pnpm store mismatch** (`ERR_PNPM_UNEXPECTED_STORE`): local `node_modules` was linked from a different store version than the current pnpm. Do not fight it in place — copy `package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml` to a temp dir, run `pnpm add <dep>` there, copy the updated `package.json` + `pnpm-lock.yaml` back. Validate with `pnpm install --frozen-lockfile` in a fresh dir (mirrors the container).
- **ESM import/first**: a `const` before later `import` statements passes `node --check` (ESM hoists imports) but trips `import/first` lint — group ALL imports at the top of the file.
- **Hand-rolled DOM mocks**: when a frontend script gains a `document.querySelector`/`querySelectorAll` call, the unit test's fake document must implement them or tests throw `document.querySelector is not a function`. Implement `querySelector`/`querySelectorAll` on the fake document, delegating to the body subtree. Code that calls `querySelector` usually guards `null`; code that calls `querySelectorAll(...).forEach` needs an array back.
- **Deploy hygiene**: when shipping a feature, stage ONLY your files. The working tree often holds unrelated uncommitted edits (static site HTML, env notes) that must not be swept into the deploy commit; a `git stash -u` before rebase keeps them safe.
- **Self-hosted VPS flapping under load**: a heavy `pnpm install` + `next build` on a small VPS can make it unresponsive to Tailscale heartbeats (shows offline/flapping). The build runs on the VPS itself and continues; don't restart anything — keep polling the deployment API when the host returns. The host may also drop offline for a minute after a triggered deploy; that is not a crash.
