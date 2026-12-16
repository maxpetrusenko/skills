# Verifying an auth-gated page (magic-link session + headless browser)

For any change to a page that only renders after sign-in (members area, dashboard, billing, account
settings) you usually have no password. Screenshotting the signed-out shell proves nothing about the
layout or content the user is actually complaining about — and a Next.js static route serves only its
initial render, so the rich state is absent from the HTML too.

## 1. Mint a session without a password

A self-hosted Supabase exposes the admin generate-link endpoint, which returns the action link WITHOUT
sending any email:

```bash
SUPA=https://supabase.<host>
SRK=<service_role_key>            # from the secrets store; never echo it into output
curl -sS -X POST "$SUPA/auth/v1/admin/generate_link" \
  -H "apikey: $SRK" -H "Authorization: Bearer $SRK" -H "Content-Type: application/json" \
  -d '{"type":"magiclink","email":"<account@example.com>",
       "redirect_to":"https://<app>/auth/callback?redirect_to=/members"}'
```

Read `action_link` out of the JSON response and navigate the browser to it. Supabase verifies it, then
redirects into the app's own callback, which stores the session cookie — you land signed in.

Gotchas:

- Pick an account that actually holds the entitlement. An admin/owner account may be routed to a
  different landing page by role-based routing, so the `redirect_to` you want can be overridden.
- The `redirect_to` host must be allowlisted by GoTrue, or it silently falls back to `SITE_URL` and
  bounces you to the wrong domain. See `gotrue-auth-domain-redirect.md`.
- Never print the service-role key or the minted action link. Write the link to a temp file and have the
  browser script read it from there.
- You are signing in as a real account. Prefer the user's own account and say so in the report.

## 2. Drive it

Run the script from INSIDE the repo directory so the browser package resolves from `node_modules`. A
script placed in `/tmp` fails with `ERR_MODULE_NOT_FOUND` because module resolution starts at the
script's own location.

```js
import { chromium } from '@playwright/test';
import fs from 'node:fs';
const link = fs.readFileSync('/tmp/actionlink.txt','utf8').trim();
const b = await chromium.launch();
const p = await b.newPage({ viewport:{ width:1280, height:2200 } });
await p.goto(link, { waitUntil:'networkidle', timeout:60000 }).catch(()=>{});   // follow the magic link
await p.goto('https://<app>/<path>', { waitUntil:'networkidle' }).catch(()=>{}); // land on the real page
await p.waitForTimeout(4000);                                                   // let client fetches settle
await p.screenshot({ path:'/tmp/page.png', fullPage:true });
```

## 3. Verify twice: DOM assertions AND look at the image

DOM checks are cheap and exact — use them for regression:\n
```js
await p.evaluate(() => ({
  mainBg: getComputedStyle(document.querySelector('main')).backgroundColor,
  h1: document.querySelector('h1').innerText,
  h2: [...document.querySelectorAll('h2')].map(x => x.innerText),
}));
await p.$$eval('.lesson', els => els.length);   // counts, not vibes
```

Then pass the PNG to the vision tool. DOM queries cannot see a light strip clashing with a dark theme,
overlap, or a half-failed design; a look at the screenshot can.

**Accordions and collapsed UI:** the initial state legitimately renders zero children. Click the toggle
inside `evaluate`, then re-count — "0 rows before expand, N after" is what proves the interaction, not
the `<h2>` being present.

```js
await p.evaluate(() => {
  const t = [...document.querySelectorAll('button')].find(x => (x.innerText||'').includes('lessons'));
  if (t) t.click();
});
await p.waitForTimeout(800);
const after = await p.$$eval('.lesson', els => els.length);
```

## 4. Deploy check vs render check

Grepping the served HTML for a distinctive new marker (a palette hex, a section heading) confirms the
new build is deployed — but only the initial render is in there. Use grep to prove DEPLOYMENT, and the
browser to prove BEHAVIOUR. Do not conclude a feature is broken because its client-rendered text is
missing from the static HTML.

## 5. Cheaper variant: verify the token hash IN the page, and set the app's own session key

`generate_link` also returns a single-use `hashed_token`. Instead of navigating the `action_link`, verify it
from inside the page and store the session the way the app's own client does — no OTP click, no dependence
on the GoTrue `redirect_to` allowlist, and the access token never crosses into the transcript:

```js
// SUPA/ANON/HASH are read from a 0600 file inside the script; never printed
fetch(`${SUPA}/auth/v1/verify`, {method:'POST',
  headers:{apikey: ANON, 'content-type':'application/json'},
  body: JSON.stringify({type:'magiclink', token_hash: HASH})})
  .then(r => r.json())
  .then(d => localStorage.setItem(APP_TOKEN_KEY, d.access_token));
```

- **Get `APP_TOKEN_KEY` from the client source, never by guessing** — grep the component that calls the
gated API for `localStorage.getItem(` and use that exact string. It is what the client sends as
`Authorization: Bearer`.
- A page whose authed shell is SERVER-rendered also needs the auth COOKIE: with only localStorage set,
expect the signed-out shell on the first paint and the real content after hydration. Reload once after
setting the key before judging the render.
- Keep the service-role key, anon key and token hash in a temp file that the script reads; pass only
variable NAMES through the shell so no secret reaches the command text or the output.
- Assert the strings the feature EXISTS for (the second course's title, the module count, the filter
controls) and separately COUNT the interactive elements (`document.querySelectorAll('select, input, [role=tab]')`)
— a switcher that renders with no controls behind it is a common half-fix.

## 6. Two mechanics that each cost a retry

- **A browser CLI's `eval` does not await promises.** `eval "fetch(...).then(d => localStorage.setItem(...))"`
returns at once (the promise serialises to `{}`), so the session is never set and the page you then
inspect looks broken. Set a page variable instead and poll it in a SECOND call:
`window.__r='pending'; fetch(...).then(r=>r.text().then(t=>{window.__r=r.status+' '+t.slice(0,300)}))`, sleep a
second, then `eval "window.__r"`.
- **Re-run an authed check after the rollout settles.** A probe taken while containers are swapping reads a
mix of two builds and can return a generic "something went wrong" that is not the code. Wait until the host
shows exactly one container for the app, then retry before reporting the page as broken.

**Verify the surface the report is about.** The URL in the user's screenshot decides it: an admin route and
the buyer/customer route can render the same data through different code paths, so a complaint about
"missing items / no filters" stays unverified until you have loaded the exact route they were on.
