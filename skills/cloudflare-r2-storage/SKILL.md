---
name: cloudflare-r2-storage
description: "Use when uploading to or serving from Cloudflare R2."
---
# Cloudflare R2 object storage

R2 is S3-compatible. Use the AWS CLI + @aws-sdk for robust multipart upload and SigV4 presigning; `wrangler r2 object` subcommands are NOT suitable for large files.

## Always-on rules
- **Private bucket for anything you serve end-to-end.** A presigned URL is the only way in. Never make the bucket public, never expose R2 credentials to the client, and never let the client submit an arbitrary R2 key.
- **Resolve the object key server-side** from a client-supplied id (an id→key catalog, or a slug), not from a client-passed key.
- **Serve short-lived signed URLs (15–30 min).** The browser keeps the active transfer; a 1–2h TTL only widens the leech window.
- **For web MP4, ensure `-movflags +faststart`** (moov before mdat) so seeking/startup works from the signed URL; verify `moov` offset < `mdat` offset.
- **R2 S3 connection:** `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION=auto`, and `--endpoint-url https://<ACCOUNT_ID>.r2.cloudflarestorage.com` (account-level, no bucket suffix).
- **A field read off the app's config object can be `undefined` and never throw.** If the bucket is resolved elsewhere (a per-item catalog, a `bucketEnv` lookup) then `cfg.r2Bucket` simply does not exist, and every read routes into the fail-closed "not configured" branch — an outage that presents as a working safety feature. `grep -n '<field>' src/config.js` before writing code that reads it, and add the field with its env fallbacks in order (`R2_BUCKET`, then `CLOUDFLARE_R2_BUCKET`).
- **Namespace app-owned uploads under a prefix** (`<feature>-uploads/…`) when they share a bucket with other media, and derive the key from `<prefix>/<owner id>/<uuid>.<ext>`.
- **Validate the key by ALLOWLIST, never by sanitising the client string.** Rebuild it from parsed parts and return `null`/404 for anything that does not match exactly — a path segment containing `/`, `..`, a leading dot, a non-uuid filename, an extension outside the allowlist, or another feature's prefix all have to die at the parse step rather than reaching `GetObject`.
- **Prove a new storage path with a real round trip against the real bucket before shipping.** Unit tests with an injected client pass happily while the real path is dead, because the fake receives the fake config.
- **A DELETABLE OBJECT MUST NOT GO OUT WITH A YEAR-LONG IMMUTABLE CACHE.** `cache-control: public, max-age=31536000, immutable` on an upload the user can remove or replace means Cloudflare's edge keeps serving the deleted bytes after the object is gone from the bucket. Serve a short TTL for anything mutable (`public, max-age=300, must-revalidate`) and treat "stable URL + long TTL + user-deletable" as an incoherent combination: pick the URL-per-upload (uuid in the key) plus a short cache, not a permanent one.
- **VERIFY A DELETE WITH A CACHE-BUSTED FETCH, AND READ `cf-cache-status`.** A plain GET seconds after a successful DELETE can still answer `200` with a rising `age` while the cache-busted URL (`?cb=<random>`) correctly answers `404` — that 200 is the edge cache, not the object, and the un-busted GET alone proves neither state. A live round trip here ended with "object deleted, still fetchable": `DELETE → {deleted:true}`, clean URL `200 image/png cf-cache-status: HIT age: 7`, `?cb=1` `404 cf-cache-status: MISS`. Purge the edge (needs a zone-scoped token) only if minutes of staleness are unacceptable; otherwise shorten the TTL.

## Upload

### Never use `wrangler r2 object put` for large files
- It **defaults to the LOCAL miniflare store** — you must pass `--remote` for the real bucket; you will silently write nowhere otherwise.
- It **caps single objects (~200MB)**; larger files are rejected with `is N MiB in size` in the error.

### Use the AWS CLI (multipart handles any size)
```bash
AWS_ACCESS_KEY_ID=... AWS_SECRET_ACCESS_KEY=... AWS_DEFAULT_REGION=auto \
  aws s3 cp "<local file>" "s3://<bucket>/<key>" \
    --endpoint-url "https://<ACCOUNT_ID>.r2.cloudflarestorage.com" \
    --content-type video/mp4
```
List/verify: `aws s3 ls s3://<bucket> --recursive --endpoint-url ...`. Cross-check the object count against your manifest; do not trust the upload log alone.

### Match the convention of the objects already in the set

Read a sibling back before writing: `aws s3api head-object` shows the stored
`ContentType` and `Metadata`. An rclone-written set carries `Metadata: {mtime:
"<epoch seconds>"}` (that is how rclone round-trips mtime so its own re-sync can
skip unchanged files), and R2 adds `md5chksum`. A hand `aws s3 cp` that omits
them leaves the new object looking different to anything comparing metadata, and
omitting `--content-type` silently stores `application/octet-stream` instead of
`video/mp4`:

```bash
aws s3api head-object --bucket <b> --key "<an existing sibling>" \
  --endpoint-url "$CLOUDFLARE_ENDPOINT" \
  --query "{CT:ContentType,MD:Metadata}" --output json
aws s3 cp <file> "s3://<b>/<key>" --endpoint-url "$CLOUDFLARE_ENDPOINT" \
  --content-type video/mp4 --metadata "mtime=$(stat -f %m <file>)"
```

### Prove a production write by round trip, not by exit code

`aws s3 cp` returning 0 means the request was accepted, not that the bytes are
right. Download the object back and compare a hash, then check the bucket total:

```bash
aws s3 cp "s3://<b>/<key>" /tmp/verify --endpoint-url "$CLOUDFLARE_ENDPOINT" --quiet
shasum -a 256 <file> /tmp/verify
aws s3 ls "s3://<b>" --recursive --endpoint-url "$CLOUDFLARE_ENDPOINT" --summarize | tail -2
```

The `Total Size` delta must equal the file exactly and the two hashes must match.
An object appearing in the listing is not the same claim as its bytes being
correct - report the hash, not the presence.

### Handing the user a URL (public prefix) instead of a local path
A bucket that is public by design (`pub-<hash>.r2.dev`) is the right home for artifacts meant to be
read by anyone: a prompt file, a reference plate, a doc you are handing over. The private-bucket rule
above governs GATED media; it is not a rule against ever using a public prefix. Never put paid or
private media there.

Resolve the account's own key names rather than assuming AWS-standard ones - the Doppler `api_keys`
project stores R2 credentials as `R2_ACCESS_KEY_ID` / `R2_SECRET_ACCESS_KEY`, which the AWS CLI does
NOT read, so a `doppler run -- aws s3 cp` fails with "Unable to locate credentials" until they are
mapped:

```bash
doppler run -p api_keys -c dev -- bash -c '
  export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY"
  aws s3 cp <local file> "s3://$R2_BUCKET/<prefix>/<name>" \
    --endpoint-url "https://${ACC_ID_CLOUDFLARE}.r2.cloudflarestorage.com" \
    --region auto --content-type "text/plain; charset=utf-8"
'
```

- `R2_ENDPOINT` may be absent or carry a bucket suffix; build the endpoint from the account id
  (`https://${ACC_ID_CLOUDFLARE}.r2.cloudflarestorage.com`, no bucket path) since the AWS CLI wants a host.
- **Verify the URL serves the WHOLE file, not merely `200`.** Compare fetched bytes to the local file -
  `curl -s <url> | wc -c` against `wc -c <file>` for text, and magic bytes plus total size for an image
  (`curl -s <url> | head -c 8 | xxd`). A 200 with a truncated body is how a prompt loses its last block
  with nobody noticing, and a HEAD often reports no `content-length` at all here.
- Give the local path as well (`pbcopy < <file>`): the user may be working in a browser UI where a path
  in the transcript is useless to him.

### Keep metadata sidecars OUT of the synced tree

Writing per-program `metadata.json` (or a `_meta/` ledger) next to the media is
useful, but any recursive upload of that tree pushes them into the bucket as
objects and inflates the object count that your verification compares against.
Either keep the ledger outside the media tree, or exclude them on every upload
path:

```bash
aws s3 sync ./media "s3://<bucket>" \
  --exclude "metadata.json" --exclude "_meta/*" --exclude ".*"
```

rclone needs the same via `--exclude`/`--filter`. Decide this BEFORE writing
sidecars into the tree: one already sitting in the tree will ride along on the
next `sync` unless every caller remembers the flags.

### Multi-account pitfall
The OAuth/wrangler token can be linked to multiple Cloudflare accounts. Pin the target with `CLOUDFLARE_ACCOUNT_ID=<id>` (and pass `--remote` for wrangler) or R2 ops hit the wrong account / the account picker.

### Bulk upload recipe
`references/r2-bulk-upload.md` — slug-key + manifest + parallel multipart script for a media set, plus the rclone path for hundreds of GB (scoped-token config, throughput tuning, symlink-farm keys, post-writer re-sync). Also carries the exact slug rule (the naive `[^a-z0-9]+ → '-'` one is wrong on ampersands, apostrophes and Unicode decomposition), the id-derivation trap, and how to reconcile a media tree against the bucket for missing objects and stale cuts.

### rclone beats per-file `aws s3 cp` for a large SET of large files
Threaded `aws s3 cp` is fine for tens of files. For hundreds-to-thousands of files (hundreds of GB) drive the same S3 API with rclone: it resumes, parallelises properly, reports progress (`rclone size r2:<bucket>`), and skips unchanged objects by size/mtime on a re-run.
- **Set `no_check_bucket = true` in the remote config.** rclone probes (and may try to create) the bucket before its first operation, and a bucket-scoped R2 API token carries object rights only — every op then dies with `CreateBucket … AccessDenied` while the token is perfectly good. For the same reason `rclone lsd r2:` (ListBuckets) is denied for a scoped token: that alone is NOT evidence the credentials are wrong. Test reachability with `rclone lsf r2:<bucket>` instead.
- **Tune the transfer flags before accepting a slow ETA.** Stock defaults crawled at ~0.5 MiB/s on a 92 Mbps uplink; `--transfers 8 --checkers 8 --s3-chunk-size 32M --s3-upload-concurrency 8` reached 26–32 MiB/s. A rate that low usually means serialised per-file overhead, not a saturated link.
- **Do not bulk-upload a tree another job is still writing.** Expect `corrupted on transfer: sizes differ src … vs dst …` (the chunk-aligned destination against a mid-rewrite source) and plan a final re-sync once the writer stops; the size/mtime comparison re-uploads the changed files, including the corrupt one.

## Signed-URL serving (SigV4 presign)
```js
import { S3Client, GetObjectCommand } from '@aws-sdk/client-s3';
import { getSignedUrl } from '@aws-sdk/s3-request-presigner';
const c = new S3Client({ region:'auto', endpoint: cfg.r2Endpoint,
  credentials:{ accessKeyId: cfg.r2AccessKeyId, secretAccessKey: cfg.r2SecretAccessKey } });
const url = await getSignedUrl(c, new GetObjectCommand({ Bucket: cfg.r2Bucket, Key: key }), { expiresIn: 900 });
```
Server route pattern:
```
POST /api/.../video { videoId }
  → require authenticated session
  → verify purchase/entitlement (membership status === 'paid')
  → resolve videoId → R2 key from a server-side catalog
  → presign GET (900s) → return { url }
```

### Presign verification (prove it before claiming success)
- Signed **GET** returns the object with Range/seek (HTTP **206**).
- Unsigned direct object URL is **denied** (400/403) → confirms the bucket is private.
- **Do NOT add `ResponseContentType`/`ResponseCacheControl` to the GetObjectCommand.** R2 rejects a HEAD when response-override params are present (403), and players often HEAD before GET. The object already carries its stored content-type.
- A bare `HEAD` on a presigned GET URL returning 403 (while GET 206s) is the override-param artifact, not a broken URL.

## Serving behind an app's auth
Set the R2 env vars on the hosting platform BEFORE/with the redeploy: `R2_BUCKET`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `CLOUDFLARE_ENDPOINT` (or whatever the app's `env()` helper resolves). If the helper reads a `TANTRA_STUDIO_`-prefixed key first, either name works but plain is clearer. For the Coolify env-var API field restrictions and the Dockerfile COPY-dir / CI-unrelated-red rules, see `self-hosted-deploy-ops`.

**App-served uploads** (private bucket, the app's own route streams the bytes, no presigned URL): the two-route shape, the key-validation contract, the owner-scoped delete, and the round-trip script that actually proves it — `references/app-served-uploads.md`.

## Serving options
- **R2 + signed URLs** is the cost-effective MVP: ~$0.015/GB-mo, zero egress, hotlink-protected via short-TTL presigned URLs. Possession of the URL is the access control (anyone holding it can fetch until expiry) — acceptable for a small paid course.
- **Cloudflare Stream** (adaptive HLS + signed tokens, better protection, built-in player) is the upgrade when mobile buffering / playback analytics / piracy become material: ~$5/1k min stored + $1/1k min watched. Not the default for direct MP4 delivery.
