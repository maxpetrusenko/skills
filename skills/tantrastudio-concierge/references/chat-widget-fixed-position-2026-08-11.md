# Chat Widget Floating-Position Fix — 2026-08-11

## Symptom (Max's report)

"The widget still goes to the end of the page" — the chat PANEL rendered in document
flow at the very bottom of the page instead of floating fixed bottom-right. The
toggle pill floated fine; only the panel was wrong. On mobile the panel appeared
~2000px down the page.

## Root cause — class vs id selector mismatch (CRITICAL, high recurrence risk)

In `site/assets/chat.js`, the panel element was created with:

```js
var panel = document.createElement('div');
panel.id = 'chat-panel';
panel.setAttribute('hidden', '');   // ... but NO panel.className = 'chat-panel'
```

The CSS in `chat.css` targets the **class** selector:

```css
.chat-panel { position: fixed; bottom: 84px; right: 24px; z-index: 900; ... }
```

Because `panel.className` was never set, **every `.chat-panel` rule silently never
matched** — including `position: fixed`. The browser fell back to `position: static`
and the panel laid out inline at the end of the document. The toggle worked because
its JS DID set `className = 'chat-toggle'`.

This bug shipped in the ORIGINAL `914ffe9` widget and survived the 08-11 restore —
so it is not a regression introduced by the restore agent; it was broken since the
widget's first connected version. Any future edit to this widget MUST re-verify the
panel's computed `position` after a change.

Fix (commit `1a29ea6`):
```js
panel.className = 'chat-panel';   // add this line
```

## Secondary defects fixed in the same commit

1. **Stray `</script>` before the chat.js include** in all 45 HTML files. The
   removal commit (`5039e50`) had replaced the chat.js script line with a stray
   `</script>`, and the restore agent re-added the script tag without removing it.
   Cleaned with a regex pass:
   ```python
   re.sub(r'</footer>\s*</script>\s*\n\s*<script src="/assets/chat\.js" defer></script>',
          '</footer>\n\n<script src="/assets/chat.js" defer></script>', html, flags=re.S)
   ```
2. **Duplicate chat.css link** — `chat.js` also injected a `<link rel="stylesheet"
   href="/assets/chat.css">` at runtime (lines ~457-461), duplicating the static
   `<link>` already present in every HTML head. Removed the JS injection; keep the
   static `<link>` in the HTML.

## How to verify (headless Chromium — works when browser-use CLI daemon won't start)

The `browser-use` CLI daemon failed to launch on this machine ("Browser did not
start within 30 seconds"). Working alternative: use the Playwright Python package
that ships inside the browser-use venv:

```bash
/Users/maxpetrusenko/.browser-use-env/bin/python /tmp/check.py
```

with `check.py` using the async API:

```python
import asyncio, json
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 800})
        await page.goto("https://tantrastudio.app/", wait_until="networkidle", timeout=45000)
        state = await page.evaluate("""(() => {
          const panel = document.querySelector('.chat-panel');
          const cs = getComputedStyle(panel);
          const r = panel.getBoundingClientRect();
          return { position: cs.position, display: cs.display,
                   rect: { top: Math.round(r.top), bottom: Math.round(r.bottom),
                           left: Math.round(r.left), right: Math.round(r.right) } };
        })()""")
        print("PANEL:", json.dumps(state))
        await browser.close()

asyncio.run(main())
```

Expected after fix (desktop 1280x800): `position: fixed`, panel ~380px wide in the
bottom-right (left ≈ 876, right = 1256, bottom ≈ 716). Before the fix it read
`position: static` and the panel rect was at the end of the page. Also check mobile
(`page.set_viewport_size({"width": 390, "height": 844})`) → full-width bottom sheet,
`position: fixed`, `left: 0; right: 390; bottom: 844`.

Also verify no stray `</script>`: `grep -l '^</script>' site/*.html` will match
legit JSON-LD closers — check the specific pattern `</footer>` followed by stray
`</script>` instead.

## End-to-end agent-reply check (CORS caveat)

- The pages.dev DIRECT deployment URL (`https://<id>.tantra-studio.pages.dev`) is NOT
  in `CHAT_ALLOWED_ORIGINS` → the widget falls back to the local KB there. That is
  expected; test on the real domain `https://tantrastudio.app` (allowlisted).
- Real-domain test: open page → click `.chat-toggle` → fill `.chat-input-row input`
  with a Spanish booking-intent message → expect a real DeepSeek reply in Spanish
  offering the practitioner network, no "not taking bookings", no stuck typing
  indicator.

## Related: icon swap that "changed back" — uncommitted assets never deploy

Max reported "why icon changed again? that should be cached." Root cause: the
2026-08-09 approved logo swap (black line-art zen circle) existed ONLY as
uncommitted working-tree changes. The last icon commit was `72c9d99`, so the live
site kept serving the old flesh-tone icon from the committed deployment. CF edge
cache was working correctly — it was serving the (old) committed file.

Lesson: an asset swap is not shipped until it is COMMITTED. Before assuming a
branding change is live, check `git status` + `git show HEAD:site/assets/logo.png | shasum`
vs the working tree. After committing, CF may serve the old asset until cache
expiry — verify the live shasum and purge via
`POST https://api.cloudflare.com/client/v4/zones/<zone>/purge_cache` if stale.
Zone `f4c035d91b36f6cade94e8c407e030d2`, token from Doppler
`tantra-studio/dev:CLOUDFLARE_API_TOKEN`.

## Commits

- `5df84b4` — restore agent-reply chat widget, mobile-friendly (was written before
  the position fix; widget floated only after `1a29ea6`).
- `1a29ea6` — fix(site): chat panel now floats fixed bottom-right (missing class) +
  remove stray script tag. 46 files, 1 insertion, 51 deletions.
