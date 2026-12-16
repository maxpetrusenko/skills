# Course video delivery on mobile — renditions, and the two credential traps

Verified 2026-09-15. Applies to the member course player on the Coolify app
(`app.tantrastudio.app`), `src/r2.js` + `src/course.js` + `app/members/members-client.tsx`.

## The failure: a progressive MP4 has no lower rung

"Members can't watch the course on mobile" is NOT a delivery fault. Measured live on the tantra
catalogue: 57 lessons / 12.4 GiB, **median 2.4 Mbps, peak 5.0 Mbps**, largest lesson 1.12 GB
(`m4/lesson-6-yoni-water-jet-therapy.mp4`, 1928x1080 @ 60fps, 3206 s). Delivery was healthy
throughout — `Range: bytes=0-1` → 206 with `Content-Range`/`Accept-Ranges`, `Content-Type:
video/mp4`, `moov` at byte 36 (`+faststart`), unsigned URL → 400 (bucket private), TTFB ~0.2 s and
30 MB/s sustained from Max's LAN. A phone that cannot hold 2.4–5 Mbps has nothing smaller to ask
for, so the lesson **stalls instead of degrading**, which the member reports as "the course doesn't
work on mobile".

Corollary for diagnosis: **do not test this on a desktop load.** Verify with a mobile-bandwidth
profile (CDP `Network.emulateNetworkConditions`, ~1.6 Mbps / 180 ms) or you will "pass" a lesson a
phone cannot play.

## The fix: a rendition beside the master, activated by upload alone

- A rendition for `<key>` lives at **`mobile/<key>`** in the **same bucket**. `src/r2.js`:
  `MOBILE_RENDITION_PREFIX`, `mobileRenditionKey()`, `hasMobileRendition()` (memoised per process —
  one `HEAD` per lesson, ever), `resolveVideoObject()`.
- `handleCourseVideo` takes `quality` (`'low'`/`'mobile'`) and echoes **`rendition`** (`'low'` |
  `'source'`) so the choice is observable in the response.
- **A missing rendition must never be an error.** Any probe failure returns the master. That
  fallback is the feature: get it wrong and every un-transcoded lesson breaks at once.
- **Omitting `quality` is exactly the old behaviour**, so old clients and runbooks are unaffected.
- Activation is the **upload**. No registry entry, no catalogue change, no deploy.
- The player has an `Auto | Data saver | Best` control defaulting from `navigator.connection`
  (`saveData`, 2g/3g, or `downlink` < 2 Mbps); switching re-signs the OPEN lesson at the same
  second so it doubles as a repair action while a video is stalling.

Ladder (measured): 480p (never upscaled), max 30 fps, `h264_videotoolbox -b:v 700k -maxrate 900k`,
AAC 64k mono, `+faststart`. Worst case went **1119 MB / 2.93 Mbps → 233 MB / 0.61 Mbps** in
**2 min 30 s** on an M2 Pro. That plays on a 1 Mbps connection.

Builder: `scripts/make-mobile-renditions.mjs` — idempotent, **dry-run by default**, `--apply` to
write, `--jobs`, `--only <videoId>`, `--force`. It verifies duration within 1.5 s, a real video
stream and surviving audio before uploading. Run it with `doppler run -p tantra-studio -c prd`.

**TRAP: `forcePathStyle: true` in `makeR2Client` is deliberate.** R2's S3 API is path-addressed;
the SDK's virtual-host default makes addressing depend on the SDK version and breaks any local
stub-R2 test.

**TRAP: re-uploading a master does not rebuild its rendition.** Re-run with `--force --only <key>`.

**TRAP: iOS Safari does NOT implement `navigator.connection`.** This is the single most important
device for this feature, so an "is the connection slow?" check that only reads that API answers "no"
on every iPhone and serves the 2.9 Mbps master there — with every desktop and Android test green.
The decision therefore lives in `components/members/quality-pref.js` and falls back to the DEVICE
when the API is absent: coarse pointer + viewport ≤ 820 px means a phone. A real reported `downlink`
is still trusted in both directions so a fast desktop in a narrow window is not downgraded, and
`downlink: 0` means unknown (not fast) so it falls through to the device signal.

**TRAP: a helper that pipes only stderr silently breaks `ffprobe`.** `spawn` with `stdio: ['ignore',
'ignore', 'pipe']` discards ffprobe's JSON (it writes to stdout), so every probe returned an empty
string and all 56 lessons "failed" instantly with `Unexpected end of JSON input`. Quiet must mean
"don't echo", never "don't capture".

**TRAP: never clean `$TMPDIR/rendition-*` while the batch is running.** Removing those directories
mid-flight deletes the file being downloaded and the lesson fails with `No such file or directory`
from `ffprobe` — a self-inflicted failure that looks exactly like a download bug.

**TRAP: the batch belongs on the mini, not the control-plane Mac.** `/Volumes/4TB` there has the
space; this Mac does not (the mini's `/` was at 3.5 GB free). The mini's toolchain lives in
`/opt/homebrew/bin` and is NOT on the non-interactive ssh PATH — export it, and set `TMPDIR` to
the 4TB volume (each lesson needs ~1.2 GB of scratch). Doppler is LOCKED on the mini (keychain is
local-only), so pass the R2 keys over stdin into a `0600` env file — maxiclaw is an allowed host
for Max credentials — and delete it when the job ends.

## Trap 1: the builder's GHCR credential silently loses PUSH scope

`docker buildx build --push` on the dedicated builder died with
`failed to fetch anonymous token: ... 403 Forbidden` **after** a fully successful build and tag —
the image existed and could not be pushed, so every app deploy failed while the site deploys kept
working. The stored credential could still **pull** (`docker pull ghcr.io/.../tantrastudio:latest`
succeeds on the host), which is what made it look healthy.

**The earlier note in this skill — "the host is already authenticated to GHCR, so no PAT and no
new registry secret is needed" — is stale. Do not trust a long-lived machine credential for the
push.** The fix (shipped) is a `Log in to GHCR` step before buildx using the job's own token:

```yaml
      - name: Log in to GHCR
        run: |
          set -euo pipefail
          printf '%s' "${{ secrets.GITHUB_TOKEN }}" | docker login "${REGISTRY}" -u "${{ github.actor }}" --password-stdin
```

The job already declares `permissions: packages: write`, so this authorises itself and cannot go
stale on the host. Diagnose this class by reading the FAILING STEP of `build-push-image.yml`
(`Exporting to image` / push), never the run conclusion — an `Application Release` job reporting
`skipped` next to a successful build is the shape.

## Trap 2: `/auth/v1/otp` ignores `redirect_to` in the BODY, so the course magic link never lands on /members

The course sign-in email should open `/auth/callback?redirect_to=/members`, which matters because
`/auth/callback` is the ONLY route that honours that param: from a bare-origin landing, `roleRedirect`
sends an **admin to `/dashboard`** and the member never reaches their course. `src/course.js`
computes that `redirect_to` correctly — but it POSTs it in the JSON **body**, and the emitted link
carries `redirect_to=https://app.tantrastudio.app` (bare SITE_URL).

Measured against live GoTrue v2.186.0, all via `POST /auth/v1/otp`:

| `redirect_to` sent | emitted in the email |
|---|---|
| `.../auth/callback?redirect_to=/members` | bare origin |
| `.../members` | bare origin |
| `https://social.maxpetrusenko.com/auth/callback` (an exact `GOTRUE_URI_ALLOW_LIST` entry for another app) | bare origin |

So it is neither the allow list nor the glob syntax — the public `otp` endpoint simply does not read
`redirect_to` from the body. Contrast: `POST /auth/v1/admin/generate_link` **preserves all three**
(it does not send mail, so it is a safe probe). And passing it as a **query parameter** works:

```bash
curl -X POST "$SUPABASE_URL/auth/v1/otp?redirect_to=https%3A%2F%2Fapp.tantrastudio.app%2Fmembers" \
  -H "apikey: $SERVICE_ROLE" -H "Authorization: Bearer $SERVICE_ROLE" \
  -H 'content-type: application/json' \
  -d '{"email":"<buyer>","create_user":true}'     # emits redirect_to=.../members
```

Probe route for this whole class: request a link, read the message, and print only the PARAMETER
NAMES and the emitted `redirect_to` — never the token. Note the plain-text part wraps the URL in
square brackets, so a naive `https?://[^\s"'<>)]+` regex captures a trailing `]` and sends the
browser to `/members]`.

## Verifying live

The honest end-to-end proof is a real session driving the real player at mobile bandwidth:
open the lesson that HAS a rendition, flip the real Quality control, and assert the response:

```json
{"quality_sent": "low", "status": 200, "rendition": "low",
 "object": "/tantra-course-videos/mobile/m4/lesson-6-yoni-water-jet-therapy.mp4", "expiresIn": 21600}
```

Target lesson cards by `button[aria-label*="<lesson title>"]`, not by text — matching on a
humanised title silently falls through to the first card and you verify the wrong lesson. Use
Playwright's `select_option` to drive a React `<select>`; setting `.value` + dispatching `change`
leaves React state untouched.
