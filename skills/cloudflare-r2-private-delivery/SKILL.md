---
name: cloudflare-r2-private-delivery
description: Use when serving private R2 media via minted signed URLs.
version: 1.0.0
metadata:
  hermes:
    tags: [cloudflare, r2, signed-url, video, cdn, auth-gate, aws-sdk]
---

# Cloudflare R2 private delivery (signed URLs)

Serve private object storage to an authenticated member by minting short-lived signed URLs. Bucket stays private; the app is the gate. Cheap and hotlink-safe for small/medium paid courses; Cloudflare Stream (adaptive HLS + signed tokens) is the upgrade when buffering/analytics/piracy matter — switch then, not for polish.

## Workflow

1. **Bucket: private, never public.** `wrangler r2 bucket create <bucket>`. Pin the account: if the OAuth token spans multiple Cloudflare accounts, it can target the wrong one — set `CLOUDFLARE_ACCOUNT_ID=<acct>` (and add `--remote`) on every R2 object op.

2. **Upload — use the AWS CLI, not wrangler, for anything large.** `wrangler r2 object put` caps single uploads (~200MB) and its `object` subcommands default to LOCAL storage unless you pass `--remote`. For 10s–100s of GB use
   `aws s3 cp <file> s3://<bucket>/<key> --endpoint-url https://<account_id>.r2.cloudflarestorage.com --region auto --content-type video/mp4`
   (`aws s3 cp` does multipart). `aws`, not wrangler, is the reliable bulk path. For hundreds of GB across thousands of files, use `rclone` against the same S3 endpoint instead (resume, parallelism, `--transfers`/`--s3-upload-concurrency` tuning, and `no_check_bucket = true` for a bucket-scoped token) — recipe: `cloudflare-r2-storage` → `references/r2-bulk-upload.md`.

3. **Presign with the AWS SDK** (`@aws-sdk/client-s3` + `@aws-sdk/s3-request-presigner`):
   `new S3Client({ region:'auto', endpoint: BASE_R2_ENDPOINT, credentials })`, then `getSignedUrl(client, new GetObjectCommand({ Bucket, Key }), { expiresIn: 900 })`. `BASE_R2_ENDPOINT = https://<account_id>.r2.cloudflarestorage.com` (no bucket suffix).
   Do NOT add `ResponseContentType`/`ResponseCacheControl` response-override params to the presign command — they cause the signed URL to return 403 on HEAD (they apply only to GET; the object already carries its content-type).

4. **Gate at the app, server-side.** Endpoint (e.g. `POST /api/course/video {videoId}`): verify auth session → verify entitlement/purchase → resolve `videoId` → R2 key from a SERVER-SIDE catalog (a stable id→key map; never accept a raw R2 key from the client) → mint the signed GET URL → return `{url}`. R2 credentials live only in the server env; never expose them to the browser.

5. **Store keys URL-safe & faststart.** Slug keys (`m<module>/<lesson-slug>.mp4`) are clean/servable; ensure `-movflags +faststart` (moov before mdat) so seeking/startup works.

6. **Verify.** Signed GET returns the bytes and honours `Range` (206 => seeking works); a direct unsigned URL fails (bucket private). Unauthenticated hit of the gate route returns `401`; enrolled-but-unpaid `403`; unknown id `404`.
   **A `401` proves only that the identity gate runs — it is returned before the catalog is read, so it is NOT evidence the catalog exists or that the build carrying the feature is deployed.** Before reporting a course lane as live, check the deployed image tag against the commit that added the feature (`git cat-file -e <image-tag>:<catalog path>`) and read the running container's env var NAMES (`docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' <container> | grep -oE '^[A-Z0-9_]+'`).

## Pitfalls (always-on)

- **A catalog file that exists locally but is not in the deployed commit serves nothing.** Check `git cat-file -e <running-image-sha>:<path>` for the catalog and the course route before promising a course is live: an app can run an image that predates the feature entirely, and an auth-gated route answering `401 auth_required` only proves the auth gate, not that the catalog parsed. Ground live state on the running container's image tag (e.g. `docker inspect` on the host) plus the env names it actually has — a missing `R2_<COURSE>_BUCKET` / `STRIPE_<COURSE>_PRICE_ID` in the container env is proof the lane is not deployed, and the code's fallback defaults will silently mask it once it is.
- **wrangler R2 defaults** are local and size-capped; always `--remote` and use `aws s3` for large/many files. (Mechanism: wrangler's object put isn't multipart and defaults to miniflare local.)
- **Multi-account OAuth token** → pin `CLOUDFLARE_ACCOUNT_ID`; otherwise R2 ops may target the wrong account or prompt to pick.
- **Presigned URL + response overrides** → HEAD 403. Keep the presign command minimal (Bucket/Key only).
- **Secrets**: never echo R2 access key/secret; store in the app env/Doppler with prefixed-or-plain naming the config actually reads.
- **Runtime-only JSON must reach the container**: if a Dockerfile COPYs only certain dirs (e.g. `src/`, `lib/`) and not `data/`, keep the id→key catalog in an always-COPY'd dir (lib/ or src/), or add a COPY line — a missing file makes the server fail to boot (404/500 on every route).
- **A second product gets its OWN bucket env var — never a repurposed `R2_BUCKET`.** `presignR2Get(cfg, key)` signs against whatever bucket the config carries, so a new course needs its own name in the config (e.g. `R2_SHIBARI_BUCKET`, defaulted in code) or its keys resolve against the wrong bucket and 404. Before minting new credentials, test whether the app's EXISTING R2 keys already reach the new bucket (`rclone lsf r2:<new-bucket>`); scoped tokens are often wider than the one bucket they were created for, and reusing working keys keeps one credential story instead of two.
- **A stored `R2_ENDPOINT`/`CLOUDFLARE_ENDPOINT` may carry a bucket PATH suffix** (`https://<acct>.r2.cloudflarestorage.com/social-agent`). The app strips it with an endpoint-host normaliser, so it works there, but `aws s3 ls --endpoint-url <that>` answers `NoSuchKey` / `ListObjectsV2 ... key does not exist` and looks like a permissions failure. Build the host-only URL yourself (`urlparse` → `scheme://netloc`) and the same creds list every bucket the token can see. Also useful: a successful `ListBuckets` is NOT required — `AccessDenied` on ListBuckets while `ListObjectsV2` on a named bucket succeeds is normal for bucket-scoped tokens.
- **Never bulk-upload a tree another process is still writing.** A trim/re-encode sweep rewriting files mid-upload makes rclone fail objects with `corrupted on transfer: sizes differ src(...) vs dst(...)` — the reader measured a length that changed under it — and the bucket is left holding a wrong-size object under a name that looks copied. Sequence the upload BEHIND the writer's stop or handshake, then re-run the same copy: size+mtime differ, so it re-uploads that object and self-corrects. Never report the first pass's object count as "uploaded".
- **A fast link can look slow when the tool serialises per file.** With the default few streams a 90+ Mbps uplink crawled at ~0.5 MiB/s; `--transfers 8 --s3-upload-concurrency 8` (chunk size 32-64M) took the same job to ~26 MiB/s. Measure before concluding the network is the limit — and check the source disk's read rate too, since one spinning volume shared with an encoder caps the transfer regardless of bandwidth.
- **Get URL-safe keys from a symlink farm, not a second copy.** To slugify a tree of names containing spaces, `&` and apostrophes, mirror it into a scratch dir of relative `ln -s` links whose names are already slugs, then `rclone copy --copy-links` from there: the keys become clean paths with no data duplicated, and no rename-capable client is needed. Keep the farm OUTSIDE any tree the generators walk, and pair the keys with a server-side id→key catalog.
- **A bucket path inside the endpoint env breaks hand-rolled listings while the app works fine.** An `R2_ENDPOINT` of `https://<acct>.r2.cloudflarestorage.com/<bucket>` (bucket-scoped for another project) makes `aws s3 ls --endpoint-url <full value>` answer `NoSuchKey ... ListObjectsV2`, which reads as "the bucket is empty or absent". The app normalizes the same value to scheme+host (its own `r2EndpointHost`) and is unaffected, so only your manual probe is broken — strip to `scheme://host` before any aws/rclone call against these credentials.
- **The gate can serve only what the catalog names — reconcile counts, never report the finished upload as the library.** Count the objects (`aws s3 ls --recursive --summarize s3://<bucket> --endpoint-url https://<acct>.r2.cloudflarestorage.com`) and diff them against the entries in the SHIPPED catalog file: a completed 1000-file upload with a 38-entry catalog serves 38 lessons and answers `404 video_not_found` for the rest. Confirm the catalog is tracked and inside the deployed image (`git cat-file -e <image-tag>:<catalog path>`) — an untracked or local-only catalog looks complete on disk while the running build has none.

## Deploy, version-pinning & CI-gate notes
See `references/deploy-and-tool-pitfalls.md` for the Coolify deploy API recipe, the pnpm store-major lockfile regen, ESM import order, and how to handle a pre-existing red CI gate.
