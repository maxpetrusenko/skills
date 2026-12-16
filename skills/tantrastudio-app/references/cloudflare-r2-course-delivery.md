# Cloudflare R2 course-video delivery (member-gated)

Serving paid course videos behind an auth+entitlement gate. Applies to the Tantra Studio
course (and any R2-backed video). R2 is the cost-effective default like-for-like; Cloudflare
Stream (adaptive HLS + signed token) is the upgrade only once mobile buffering / playback
analytics / piracy become material.

## Upload the source set
- Use the **aws CLI** (multipart, handles multi-GB): `aws s3 cp <file> s3://<bucket>/<key> --endpoint-url https://<ACCOUNT_ID>.r2.cloudflarestorage.com --region auto --content-type video/mp4`. Run parallel (4 workers) for large sets.
- R2 S3 endpoint = account level: `https://<ACCOUNT_ID>.r2.cloudflarestorage.com` (no bucket suffix). Bucket is separate in the `s3://` path.
- `aws s3` needs **static R2 credentials** (access key id + secret from an R2 API token). Store them in Doppler under `R2_ACCESS_KEY_ID` / `R2_SECRET_ACCESS_KEY` / `ACC_ID_CLOUDFLARE` / `CLOUDFLARE_ENDPOINT`.

## Pitfalls
- Do NOT use `wrangler r2 object put` for a bulk/big upload. It (a) **defaults to LOCAL storage** unless you pass `--remote`, and (b) **caps single object uploads at ~200 MB** and rejects larger files in `--remote` mode. Force remote with `--remote`; pin the account with `CLOUDFLARE_ACCOUNT_ID` because an OAuth token linked to multiple Cloudflare accounts needs the account id or it prompts/picks wrong.
- pnpm store-layout mismatch (pnpm 10 vs a 9-era `node_modules`): `pnpm add` fails with `ERR_PNPM_UNEXPECTED_STORE`. The app Dockerfile uses `pnpm install --frozen-lockfile`, so adding a dep means updating BOTH `package.json` and `pnpm-lock.yaml`. Regenerate the lockfile in a clean dir (fresh store) if the local pnpm store is mismatched rather than forcing a full reinstall.

## Signed-URL gating (private bucket, never public)
- Bucket stays **private**; unsigned URL access is denied (R2 returns 400 for missing auth).
- Server route: require authenticated user -> verify purchase/entitlement -> resolve `videoId` -> R2 object key **server-side** -> mint a short-lived presigned GET URL -> return it. Never accept an R2 key from the client and never expose credentials to the browser.
- Sign with `@aws-sdk/client-s3` + `@aws-sdk/s3-request-presigner`: `S3Client({ region:'auto', endpoint, credentials })`, `GetObjectCommand({ Bucket, Key })`, `getSignedUrl(client, cmd, { expiresIn })`.
- **TTL 15-30 min**, not hours — the browser keeps an active transfer, so a long-lived reusable URL is needless and leaks longer.
- **Do NOT add `ResponseContentType` / `ResponseCacheControl` to the presigned command.** Those override params are honored only for GET, so a HEAD prefetch on the signed URL returns 403. The object already carries `video/mp4`; omit the overrides.
- Verified behavior: signed GET returns bytes with range/seeking (`206`); unsigned direct URL is denied. Signed-URL protection is possession-based (anyone holding the URL can fetch until it expires) — acceptable for a small paid course; Stream's signed token is stronger.

## Server-side catalog
Keep a `data/course-catalog.json` (`videoId` -> `{ key, module, lesson, duration_s, size_mb }`) that the server reads at boot (`readFileSync(new URL('./data/...', import.meta.url))`) and uses to map client `videoId` -> key. Never let the client supply the key directly.

## Frontend call
```js
const { url } = await fetch('/api/public/course/video', {
  method: 'POST', credentials: 'include',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ videoId: 'm3-lesson-2-lingam-activation' }),
}).then(r => r.json());
video.src = url; // 15-min signed R2 URL
```
