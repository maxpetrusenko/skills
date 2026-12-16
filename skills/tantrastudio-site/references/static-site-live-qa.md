# Static site live QA (Cloudflare Pages + `functions/` bridge)

The `site/` pages deploy to Cloudflare Pages and may be intercepted by a
`functions/` bridge (e.g. `functions/team/[[path]].js`). The CI "mobile hamburger
nav" test serves the raw `site/` files, so it does NOT catch a bug in the
bridge-routed / live response. Always confirm against the LIVE origin with a real
browser on BOTH the desktop (1280x800) and mobile (390x844) viewport, and
measure rather than grep.

## Verify, don't trust
- `grep`/`curl` prove a file is served; they do NOT prove it renders or that a
  route is not proxied to an upstream that drops the shared shell.
- A subagent's "verified" is a self-report — re-run the check yourself.
- A page can serve the right asset yet break layout (flush-left column, a band
  hugging the edge). Measure computed padding and offsets, not just presence.

## Playwright probe (repo already ships @playwright/test + chromium)
```js
import { chromium } from '@playwright/test';  // '@playwright/test' exports chromium

async function flushScan(url, w, h) {
  const b = await chromium.launch();
  const c = await b.newContext({ viewport: { width: w, height: h } });
  const p = await c.newPage();
  // Use 'domcontentloaded' + a wait — 'networkidle' never settles on a looping
  // full-bleed video hero and will time out.
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
  await p.waitForTimeout(1200);
  const r = await p.evaluate(() => {
    const W = document.documentElement.clientWidth;
    let fL = 0, fR = 0;
    for (const el of document.querySelectorAll('h1,h2,h3,p,li,a')) {
      const x = el.getBoundingClientRect(), cs = getComputedStyle(el);
      if (cs.display === 'none' || x.width < 10) continue;
      if (x.left < 3) fL++;          // flush-left content
      if (x.right > W - 3) fR++;     // flush-right content
    }
    return { fL, fR };              // want fL === 0 && fR === 0
  });
  console.log(url, JSON.stringify(r));
  await b.close();
}
```
To debug a layout failure, `page.screenshot()` a PNG and inspect it with vision
(the model cannot see the browser). Report both the computed padding and the
actual left/right offset of the reading column.

## The two traps that bit a live deploy
- **`functions/` catch-all proxying the INDEX to an upstream.** A
  `team/[[path]].js`-style catch-all with an empty slug falls through to
the upstream (e.g. `app.tantrastudio.app/team`), which mirrors the content but
drops the static concierge chat widget and the site mobile hamburger nav — a
full regression on every viewport, invisible to the CI static nav test. Fix:
send the static index (ASSETS `/team.html`) for the bare route and proxy only
member slugs. Regression-test that the index is served from ASSETS and never
proxied upstream.
- **`max-width` without `margin:0 auto` on a page that does not load
`site.css` renders flush-left.** The `.wrap`/container CSS is unstyled on such a
page, so the block hugs the left edge (x=0) while the rest of the content is
centered. Fix: give it the same container as the content it aligns to
(`max-width` + `margin:0 auto` + matching side padding), then measure the left
offset. This bit the `related-guides` section on the dark article/session pages.
