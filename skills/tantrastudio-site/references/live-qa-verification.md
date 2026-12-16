# Live QA verification & widget-color pitfalls (deployed static site)

## Verify the RENDER, not the file
Never declare a page "fixed" because `curl`/grep shows a stylesheet contains a rule. This site serves pages through multiple pipelines, so a file-level check passes while the rendered page is wrong in ways that vary by route.

- `/team` and `/team/*` are served by the Pages Functions bridge (`functions/team/[[path]].js`), which either proxies to the app or serves static assets. It can DROP the static concierge (`site/assets/chat.js`) and the site `nav-toggle`. If the bridge routes the index to the app, `/team` shows cards but no concierge and no mobile hamburger. Fixed by serving the static `site/team.html` for the empty-slug index and adding a regression test.
- Several pages carry page-specific inline CSS that overrides the shared stylesheet. E.g. the `Related guides` block was flush-left at `x=0` because `.related-guides{max-width:720px;padding:0 0 80px}` had no `margin:auto` and these pages do not load `site.css`. It is invisible to any shared-stylesheet check.

## How to verify a static page actually renders
Use Playwright (`@playwright/test` is the installed package; import `{ chromium }` from `@playwright/test` — `playwright` alone is NOT importable) against the LIVE or served route, at BOTH desktop (1280×800) and mobile (390×844):

1. `page.goto(route, { waitUntil: 'domcontentloaded' })` — use `domcontentloaded`, NOT `networkidle`; looping background videos never let the network settle and `networkidle` times out.
2. Measure computed styles: body padding, the content container's left/right, a heading's left offset.
3. Count elements flush to the viewport edges: iterate `h1,h2,h3,p,li,a`, skip `display:none` / width<10, and count `el.left<3` and `el.right>docW-3`. Zero flush = padding/inset is right.
4. Screenshot (viewport + full-page) and vision-inspect — numbers miss the visual; the eye catches a misaligned band or invisible text. For the concierge, open it (click `.chat-toggle`) before screenshotting.

## Reusable widget vs. host-page theme
A widget styled with the HOST page's CSS variables breaks on pages whose variables resolve differently. The concierge pane, message bubbles, chips, and input used the host page's `--ink`/`--bg-2`; on the dark full-bleed pages those resolve to near-white (`--bg-2` undefined), so the panel text rendered cream-on-white and was invisible. If the widget's surface (panel) is a fixed color, PIN the widget's own text colors in its own stylesheet, independent of host theme (the chat surface is always light, so its text is a fixed dark palette in `site/assets/chat.css`). Before reusing any widget across themed pages, render it on the darkest page and confirm text/background contrast.

## Regression safety for shared components
The shared shell assets (`site.css`, `chat.js`, `chat.css`, `dark-article.css`) and the `functions/team` bridge are enforced by `site-tools/validate-site.py` (`TEAM_MEMBERS`, `chat_presence_check`) and `tests/team-bridge.test.js`. Anything added to a page must be committed (CI deploys a clean git checkout) and covered by one of these — never ship shared-component changes as one-off inline page edits.
