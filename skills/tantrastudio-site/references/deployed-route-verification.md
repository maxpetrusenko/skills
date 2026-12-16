# Verifying a feature actually renders on a deployed route

For the static marketing site (`tantrastudio.app`), a feature referenced in a `site/**/*.html` source file is NOT proof it renders, because Cloudflare Pages `functions/**` can intercept a route and serve something else.

## Why source-file checks lie
`functions/team/[[path]].js` proxies the bare `/team` catch-all to `app.tantrastudio.app`. `site/team.html` ships the concierge (`chat.js`) and the site mobile hamburger, but the intercepted `/team` renders the app's page, which has neither. A grep/curl for `assets/chat.js` across the tree reported "on every page"; the real `/team` had no `.chat-toggle` and no `.nav-toggle`. The source check gave a false positive.

## Acceptance rule
To claim a feature is on a page, load the LIVE URL in a real browser and assert the element exists and is visible, at **both** viewports:
- desktop 1280x800
- mobile 390x844 with `isMobile:true, hasTouch:true` (the mobile hamburger and the desktop nav are different DOM/behavior, so one viewport can pass while the other is broken — the user expects both verified).

For a "feature on every page" claim, iterate the candidate routes at both viewports; do not infer from the file tree.

## Content checks with curl — follow the redirect and send a browser UA

Before the browser step, the cheap check is curl: fetch the LIVE url and grep the body for the literal
phrases the change was supposed to publish. Two ways this lies, both of which read as "the content is
missing":

- **Always `curl -sL`.** `/blog` answers **308** to `/blog/`, and an un-followed request returns an
  empty body — the check then reports zero hits for cards that are live. Re-run with `-L` before
  concluding anything (a 308 is routing, not a defect).
- **Send a browser UA.** A stdlib fetcher (python `urllib`) can be handed a Cloudflare challenge body
  on this host while curl with `-A "Mozilla/5.0 ..."` gets the real page. Use curl for live HTML
  assertions; keep a stdlib client for parsing the bytes curl already fetched.
- **An empty or blocked body is a check FAILURE, not a "content missing" verdict.** Re-fetch the way a
  browser does, then assert on the response body text (not the status code alone). Assert the literal
  phrase the user would search for, on the live URL, and quote the count back in the report.
- The same applies to hero images and downloads: `-o /dev/null -w '%{http_code}'` the CDN url before
  claiming an asset is published.

## Playwright mechanics (this repo)
- Import `{ chromium } from '@playwright/test'` — the repo ships `@playwright/test`, NOT the bare `playwright` package; importing `'playwright'` fails module resolution.
- Put the scratch `.mjs` in the repo root (copy it there) so the package resolves; run with `node <file>.mjs`.
- On pages that loop a full-bleed background video, `waitUntil:'networkidle'` never settles and times out — use `'domcontentloaded'` plus a fixed ~1s wait.
- Pre-deploy, serve `site/` locally (`python3 -m http.server <port> --directory site`) for a fast check, but always test the LIVE URL too to catch route-interception and deploy drift.

Related: `functions/team/[[path]].js` must serve the static marketing index for `/team` (never the empty-slug proxy to the app) or it drops the concierge and site nav — see `tests/team-bridge.test.js` for the regression test.

## Verifying a member page the bridge is supposed to rewrite

For `/team/<slug>` and their session/specialty pages the bridge in `functions/team/[[path]].js`
proxies from `app.tantrastudio.app` and rewrites three things into the response: the upstream's
`<header class="header">` is replaced with the canonical `<header class="site-header">`,
`src="https://app.tantrastudio.app/assets/..."` is rewritten to a site-relative `/assets/...`,
and `/assets/chat.js` is injected (the script that owns the `.nav-toggle` click handler). A
headless curl pipeline distinguishes the four states without a browser:

| State | `class="site-header"` | `class="header"` | `app-origin imgs` | `chat.js refs` |
| --- | --- | --- | --- | --- |
| Bridge swap OK | yes | no | 0 | ≥1 |
| Bridge fell back | no | yes | 0 or N | 0 or N |
| Bridge image rewrite only | no | yes | 0 | 0 |
| Bridge header swap only | yes | no | N | 0 |

Passing = site-header, zero app-origin imgs, ≥1 chat.js ref. The byte-distinct check that catches
"different menu" silently: with the self link neutralised on each side
(`<a … aria-current="page">` → `<a href="#">`), the link list under `<header class="site-header">`
on `/team/<slug>` is identical to `/about`'s (`<header class="site-header">…</header>`); same
length and same href set. A diff of those two lists, by URL set, is the precise regression check —
fewer links, or a swapped href, is a swap that drifted. Three traps: (a) the `/es` and `/ru`
variants on member URLs 301 to the canonical `/team/<slug>` and the 301 body is empty, so a
verifier that does not `curl -sL` reports them as zero-byte pages rather than as redirects;
(b) the bridge fallback is intentional — when no checked-in header can be read it returns the
app's unmodified page, which beats serving a half-swapped header; do not change this to "always
swap"; (c) the menu's current-language entry is an `<a>` inside `.nav-drop.lang-switch`, so a
spec that counts `.nav-drop` items without excluding `.lang-switch` will count the current
language as a duplicate on routes a dropdown also links to (e.g. `/team`, `/practitioners`,
localized sessions).