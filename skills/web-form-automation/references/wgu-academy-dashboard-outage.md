# WGU Academy Dashboard Outage — 2026-08-06 (diagnosis + ticket)

## Symptom
`https://goacademy.wgu.edu/dashboard` hangs after successful login ("waiting for the page"), blank page, in EVERY browser. Login itself works (SSO at `access.wgu.edu/pingfed`), redirect to `/dashboard/` works, then the Angular SPA never boots.

## Diagnosis path (reusable)
1. Login with Playwright (Chrome channel, headless ok) — succeeds, lands on `/dashboard/`, title "WGU".
2. Page stays blank: `page.evaluate`/`inner_text` HANG; `page.url`/`goto` still work; screenshots eventually time out → renderer main thread is pegged.
3. Read raw HTML via a FRESH page's navigation response (`r = fresh.goto(url); html = r.text()`) — response layer works even when renderer is stuck. 48KB shell served with `base href="/"`.
4. Extract `type="module"` script srcs from the shell:
   - `https://app.wgu.edu/env.js` → `text/javascript` ✓
   - `https://app.wgu.edu/runtime.js` → **`text/html`** ✗ (42,260 bytes = the SPA's own index.html)
   - `https://app.wgu.edu/polyfills.js` → `text/javascript` ✓
   - `https://app.wgu.edu/main.js` → `text/javascript` ✓
   - `https://app.wgu.edu/genesys.js` → `text/javascript` ✓
5. Console shows: `Failed to load module script: Expected a JavaScript-or-Wasm module script but the server responded with a MIME type of "text/html"`. Browser refuses to execute HTML as an ES module → SPA never boots.
6. Headers on the broken URL: `Server: AmazonS3`, `x-cache: Error from cloudfront`, `Last-Modified: Tue, 04 Aug 2026 20:15:12 GMT` → S3 origin + CloudFront, deploy landed ~Aug 4.
7. SPA-fallback mask: ANY missing path on that bucket returns the same 42KB index.html with HTTP 200 (tested with a random filename) — so monitoring sees 200s and the outage is invisible. Even `?v=2` cache-bust returns the same HTML → persistent, not transient.

## Bug catalog
- **Primary**: `app.wgu.edu/runtime.js` missing from S3 origin; SPA-fallback serves index.html → module MIME mismatch → app never boots.
- **Secondary**: S3/CloudFront SPA-fallback should 404 on missing `.js`, not return 200 + HTML.
- **Amplifier**: `goacademy.wgu.edu/help-center/support` is auth-gated (redirects to login) → students can't file tickets through the portal while the dashboard is down.

## Verified clean (don't report these)
- Login shell at `access.wgu.edu/pingfed/` + its `assets/prod-academy/runtime-es2015.*.js` hashed bundles resolve as real JS.
- `env.js`, `polyfills.js`, `main.js`, `genesys.js`, `styles.css` all correct MIME.

## Ticket sent
- To: `PACASupport@academy.wgu.edu` (WGU Academy student support; found via `browse.sh search "academy@wgu.edu support email WGU Academy"` — a coaches site indexed it)
- Cc: `servicedesk@wgu.edu`
- Subject: `WGU Academy Dashboard Down Since Aug 4 - app.wgu.edu/runtime.js Serving HTML Instead of JS`
- Body: symptom + browsers tried → root cause with broken URL + headers → expected fix (restore runtime.js / fix S3 fallback to 404) → affects all students → account email `max.petrusenko@gmail.com`
- Sent 2026-08-06 15:01:45 -0500, thread `19fd8aae4515afe8`, confirmed SENT via gws metadata get.

## WGU contact facts
- WGU Academy support phone: (385) 428-3112 (text or call), (888) 320-0540; hours MT 8-5 weekdays, 8-2:30 weekends.
- WGU general: `servicedesk@wgu.edu`; other public boxes: alumni/careers/commencement/graduation/records@wgu.edu.
