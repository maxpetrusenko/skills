# Reference: Tantra Studio Analytics Layer — 2026-08-11

## What was built

Two-layer analytics on `tantrastudio.app` (static Cloudflare Pages site, 45 HTML pages):

1. **CF Web Analytics beacon** in `<head>` of every page — cookieless, GDPR-compliant, no consent banner needed. Token placeholder `REPLACE_WITH_CF_SITE_TOKEN` substituted by CI or manually via CF dashboard.

2. **`site/assets/analytics.js`** — vanilla JS event layer (zero deps, `defer`):
   - `window.__track(eventName, props)` — appends to `window.__events[]` session bus + fires CF pixel
   - `window.__events[]` — plain array other scripts can inspect
   - UTM capture (first-touch, `sessionStorage` key `__ts_utm`), attached to every event
   - A/B variant read from cookie or `localStorage` key `ts_ab_variant`, attached to every event
   - Auto-capture clicks on `[data-track]` elements
   - Delegated WhatsApp/inquiry/referral CTA click tracking
   - Chat widget custom DOM events: `ts:chat-open`, `ts:chat-message-sent`, `ts:chat-whatsapp-handoff`
   - `site/assets/chat.js` gets 3 minimal `CustomEvent` dispatches (openPanel, handleQuestion, WhatsApp button click)

## Key findings

### CF Web Analytics API token permissions

```bash
# This returned Authentication Error (code 10000):
curl -X POST "https://api.cloudflare.com/client/v4/accounts/{account_id}/analytics_engine/sites" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"zone_tag": "f4c035d91b36f6cade94e8c407e030d2"}'
# → The Doppler token (CLOUDFLARE_API_TOKEN) lacks Analytics Engine write permission
```

**Fix:** Use the CF dashboard: `dash.cloudflare.com → Analytics & Stats → Web Analytics → tantrastudio.app → Settings → Reporting Script → copy token`. Replace `REPLACE_WITH_CF_SITE_TOKEN` in all 45 HTML files. CI step to automate this:

```yaml
- name: Replace CF Analytics token
  run: |
    TOKEN=$(echo ${{ secrets.CF_WEB_ANALYTICS_TOKEN }})
    find site -name "*.html" -exec sed -i "s/REPLACE_WITH_CF_SITE_TOKEN/$TOKEN/g" {} \;
```

The event layer (`window.__track`, `window.__events`) is fully standalone — works even when the CF beacon token is unconfigured or blocked by an ad blocker.

### HTML patching edge case: same-line `</body></html>`

When `</body>` and `</html>` are on the same line, naive Python string replacement fails silently:

```python
# This FAILS when the file ends with:  </body>\n</html>
content = content.replace('</body>', f'{ANALYTICS_TAG}\n</body>', 1)
# → match not found, content unchanged

# Correct approach — match both forms:
content = content.replace('</body></html>', f'{ANALYTICS_TAG}\n</body></html>', 1)
```

Two files in the Tantra Studio site had this pattern: `site/sessions.html` and `site/sessions/90-minute-reset.html` (both had `ab-test.js` script inserted between `chat.js` and `</body>`, pushing `</body>` and `</html>` to the same line).

**Rule:** always check the actual last-3-lines of every HTML file after bulk patching, or use regex that handles both whitespace variants.

### Playwright analytics smoke test

Full async pattern used (python, `playwright.async_api`):

```python
import asyncio
from playwright.async_api import async_playwright

async def smoke():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto('http://localhost:8099/inquiry.html', wait_until='networkidle')
        await page.wait_for_timeout(800)

        track = await page.evaluate('typeof window.__track')
        events_ok = await page.evaluate('Array.isArray(window.__events)')
        pv = await page.evaluate('window.__events.some(e => e.event === "pageview")')

        wa = await page.query_selector('a[href*="wa.me"]')
        before = await page.evaluate('window.__events.length')
        await wa.click()
        await page.wait_for_timeout(400)
        after = await page.evaluate('window.__events.length')
        cta = await page.evaluate('window.__events.some(e => e.event === "cta_clicked")')

        await browser.close()
```

Browser-use-env Python: `/Users/maxpetrusenko/.browser-use-env/bin/python`  
Note: `browser_use` CLI daemon was broken on this Mac; `playwright.async_api` via direct Python invocation worked fine.

## Files modified

- `site/assets/analytics.js` — new
- `site/assets/chat.js` — 3 CustomEvent dispatches added
- `docs/analytics-tracking-plan.md` — new
- 45 × `site/**/*.html` — CF beacon in `<head>`, analytics.js before `</body>`

## Commit

```
feat(site): privacy-first analytics layer + event tracking
commit 874ce21, branch main
CI: Publish Marketing Site → success (35s)
```

## One manual step remaining

Max must replace `REPLACE_WITH_CF_SITE_TOKEN` in all 45 HTML files with the real CF Web Analytics token via CI (`secrets.CF_WEB_ANALYTICS_TOKEN`) or the CF dashboard.
