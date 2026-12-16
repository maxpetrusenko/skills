---
name: cloudflare-r2-signed-media
description: "Use when serving gated media from Cloudflare R2."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cloudflare, r2, video, media, signed-url, gated-content, s3]
    related_skills: [self-hosted-deploy-ops, aws-operations, cloudflare-pages-static-launch]
---

# Cloudflare R2 Signed-Media Serving

## Overview

Serve member-gated media (course videos, premium content) from a **private** Cloudflare R2 bucket so only users who bought/logged in can play it. The app verifies the user's entitlement and mints a **short-lived signed URL**; the bucket stays private so an unsigned URL is dead. This is the cost-effective MVP; Cloudflare Stream (adaptive HLS + signed token) is the upgrade only when mobile buffering, playback analytics, or piracy become material.

## Architecture (the gate)

```
user auth / login  →  backend  →  entitlement check  →  server resolves videoId→R2 key  →  mint short-lived signed GET URL  →  <video src="...">
```

- **Bucket is private. Never public.**
- **Server-side key resolution**: the client sends a stable `videoId`; the server maps it to the R2 object key from a server-side catalog. NEVER accept a raw R2 key from the client, and NEVER expose R2 credentials to the browser.
- **Signed TTL must outlast the ASSET, not just the request.** A `<video src>` issues fresh **Range requests for the whole playback**, so once the signed URL expires every later range returns **403 and playback stalls mid-lesson** — with no error the UI can act on and no obvious cause (it looks like a flaky stream, not an auth expiry). Size the TTL against the longest video in your catalog (`max(duration_s)`), not against a generic short-is-safer instinct: 15–30 min is correct only when no single asset exceeds it, and is the WRONG default for long-form (a 100-minute lesson needs hours). If you want a short TTL for security, pair it with a player that **re-signs on `error`/`stalled`** and retries — a short TTL plus long assets plus no re-sign path is the failure shape. A multi-hour TTL is not a meaningful leak risk here, because the URL is still minted per-user behind the entitlement check.
- **R2 vs Stream**: R2 ≈ $0.03/mo storage, zero egress, presigned URLs; Stream ≈ $5/1k min stored + $1/1k min watched, adaptive HLS + built-in player + stronger token gating. Start with R2.

## R2: product decision context

| | R2 + MP4 | Cloudflare Stream |
|---|---|---|
| Storage | Extremely cheap | Pricier |
| Member access | Presigned URLs | Signed playback tokens |
| Adaptive quality | No | 360p–1080p auto |
| Mobile/slow | OK-ish | Much better |
| Egress | Free | Billed by watched minutes |
| Encoding | You manage | Automatic |
| Player | Browser <video> | Built-in / HLS-DASH |
| Analytics | Build yourself | Included |

R2 + signed MP4 is the correct default at small scale; it is NOT the streaming "standard" — authenticated adaptive HLS is. Move to Stream when you see mobile buffering, multi-bandwidth users, heavy seeking, or material piracy. The R2 → Stream path (signed token → adaptive HLS) is a gentle evolution.

## Uploading the media (multipart via AWS CLI)

Use the AWS CLI against R2's S3 endpoint — NOT `wrangler r2 object put`.

```bash
# R2 is S3-compatible; region must be 'auto'; endpoint is the ACCOUNT endpoint (no bucket suffix)
export AWS_ACCESS_KEY_ID=<r2_access_key_id> AWS_SECRET_ACCESS_KEY=<r2_secret> AWS_DEFAULT_REGION=auto
aws s3 cp "local.mp4" "s3://<bucket>/<key>.mp4" \
  --endpoint-url "https://<ACCOUNT_ID>.r2.cloudflarestorage.com" \
  --content-type video/mp4
```

**Do NOT `wrangler r2 object put`** for real uploads:
- It caps single uploads (~200 MB) and rejects larger files.
- Its `object` subcommands default to a **local** store — you must pass `--remote`.
- An OAuth token linked to multiple Cloudflare accounts prompts an account picker; set `CLOUDFLARE_ACCOUNT_ID=<account_id>` to pin it.

Bulk-loop with bounded parallelism (e.g. 4) and write per-file OK/FAIL lines to a log; then verify the object count matches expected with `aws s3 ls s3://<bucket> --recursive | grep -c '\\.mp4$'`.

## Presigning a GET URL

Use `@aws-sdk/client-s3` + `@aws-sdk/s3-request-presigner`:

```js
const client = new S3Client({ region: 'auto', endpoint: cfg.r2Endpoint,
  credentials: { accessKeyId, secretAccessKey } });
const cmd = new GetObjectCommand({ Bucket: cfg.r2Bucket, Key: key });
const url = await getSignedUrl(client, cmd, { expiresIn: 900 });
```

- **Do NOT set `ResponseContentType`/`ResponseCacheControl` on the command.** Those response-override params only apply to GET, so a HEAD pre-fetch on that signed URL returns 403. The object already carries the right `Content-Type` from upload — omit the overrides.
- **Verify before shipping**: signed GET with `Range: bytes=0-1048575` must return **206** + the byte count (seeking works); an UNSIGNED direct URL must be denied (R2 returns 400, proving the bucket is private).

## File keys + faststart

- Keys are predictable slugs: `modules/<n>/lesson-<slug>.mp4` or `m<n>/<lesson-slug>.mp4`. Keep them URL-safe (no spaces/colons) or the CLI arg parsing breaks.
- Ensure MP4s are **faststart** (moov before mdat) so seeking/startup is fine: after any re-encode add `-movflags +faststart`; verify with a byte search for `moov` offset < `mdat` offset.

## Cutting a brand intro + warning: SAR

If you prepend a brand card and cut the source's own logo intro (per-video), you must fully re-encode (GOP ~6s means stream-copy can't trim). **Never pass the source pixel-aspect as `240:241` (colon) to ffmpeg `setsar`** — ffmpeg drops the denominator and emits a broken SAR (`240:1`) that renders as horizontal scanlines even though frames decode. Use `setsar=1/1` (slash) and verify with `ffprobe -select_streams v:0 -show_entries stream=sample_aspect_ratio -of json` (parse the JSON; `csv=p=0` field order is unreliable).

## Server catalog (videoId → key)

Ship a server-side JSON catalog mapping each `videoId` to its R2 key + title/duration. The route reads it at startup. **Place it in a directory the container actually ships** (see self-hosted-deploy-ops: Dockerfile only COPYs specific dirs; `lib/` and `src/` are safe, `data/` often is not).

## Poster frames + thumbnails: do NOT presign them

Lesson thumbnails are not sensitive, so they do not belong behind the gate. Presigning one URL per
lesson per page load is dozens of signatures for data anyone may see, and every image 403s the moment
the URL lapses. Extract one poster frame per video and ship it as a **static** asset:

- Grab the frame from roughly **20-25% into** the source, never `-ss 0` — the opening seconds are
  usually a title card or fade, so every thumbnail comes out looking identical.
- Encode to webp at **640x360 (16:9), q~72, under ~40KB each**. 57 posters came to ~620KB total, small
  enough to commit. Letterbox/pad a non-16:9 source rather than distorting it.
- Write to a dir the app already ships statically (`public/<name>/<videoId>.webp`) and key each file by
  the SAME `videoId` slug the catalog uses, so the UI builds the URL with no lookup table.
- Render with an `onError` that hides the image: a missing poster must degrade to the text row, not a
  broken-image icon.
- **For a separate static marketing site, COPY the posters into that site's own assets dir — do not
  hotlink the app host.** An app outage must not strip images from the sales page, and it avoids a
  cross-origin dependency nobody will re-verify.

**Formatting catalog durations:** compute from TOTAL seconds, rounded once, then `divmod` into h/m/s.
Deriving minutes and seconds independently renders `3:60` and `50:60`, and a minutes-only format turns a
100-minute asset into `104:43`. Switch to `H:MM:SS` once a duration passes an hour.

## Member-area sign-in state: never leave the 'sent' view blank

After the user submits their email for a magic link, the members page enters a 'sent' state BEFORE the course data (and thus the video list) has loaded. If that state only renders when the data is present, it looks **blank/stuck** while the user is really waiting on their email link — and a flow that mints signed URLs only after auth is easy to mistake for broken. Always render an explicit **"Check your email"** panel for the sent-until-data-arrives state (with a resend/try-again), and only render the course list once the enroll data has loaded. Diagnose a "verifying… nothing" report as this states/async gap before touching the signed-URL route.

## Verifying the member area end-to-end (without waiting on an email)

The gate makes this surface hard to check: the page renders nothing useful until an authenticated, entitled user loads it, so `curl` of the route only proves the shell exists. Mint a real session for an account that already holds an entitlement and drive a browser:

```bash
curl -sS -X POST "$SUPABASE_URL/auth/v1/admin/generate_link" \
  -H "apikey: $SERVICE_ROLE_KEY" -H "Authorization: Bearer $SERVICE_ROLE_KEY" \
  -H "Content-Type: application/json" \
  -d '{"type":"magiclink","email":"<test-user>","redirect_to":"https://<app>/auth/callback?redirect_to=/members"}'
```

`action_link` is the same link the email would have carried, so navigating to it sets the session cookie AND exercises the auth callback plus the `redirect_to` path for free.

Then assert on real DOM state, not on HTTP status:
- **Image elements lie; loaded images don't.** Count `img.complete && img.naturalWidth > 0`, not `document.querySelectorAll('img').length` — a 404'd thumbnail is still a rendered element, so element counts "pass" while the page shows broken images.
- **Order/identity checks**: read the first N row titles and confirm the module intro precedes the numbered lessons, rather than trusting the generator.
- **Player check**: open one lesson and assert a `<video>` exists with a non-empty `src`.

Treat the minted link as a credential: never print it, never paste it into a report, and prefer a short-lived test session.

## Verification checklist

- Object count in bucket == number of media files (dedupe any repeat keys).
- `Content-Type` is `video/mp4` on the objects.
- Signed GET = 206 + Range; unsigned direct = denied.
- Longest asset `duration_s` < signed TTL (or the player re-signs on error/stall) — otherwise the tail of every long lesson 403s and stalls mid-playback, which reads as a broken video rather than an expired URL.
- The route returns 401 unauthenticated, 403 no-entitlement, 404 unknown videoId, 200 + `{ url }` for a paying member.
- R2 creds exist only server-side / in the app env; never in a client bundle.
