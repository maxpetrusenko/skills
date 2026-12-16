# Raw CDP form-driving fallback (typed-browser ref-stale loop)

Field-tested 2026-08-11 on Florida DOR / Revenue Premier (`portal.fl.revenuepremier.com`, WebSphere/WebContent-era UI). Same class of failure is likely on any legacy `.aspx`, WebSphere, or SharePoint-era portal.

## When to use

`cua_browser_click` / `cua_browser_type` keep returning `browser_ref_stale` even when you call `cua_browser_state` immediately before, on the same tab, with `fresh_state: true`. This can happen when the page's a11y/semantic tree is unstable (React inside legacy layout tables, dynamic buttons). Do NOT keep looping snapshots — each loop burns a full page snapshot.

## Precondition

The target page must be open in a Chrome that exposes DevTools. On Max's mini this is the LinkedIn-MCP Chrome, which always runs with:
- `--remote-debugging-port=9222`
- `--user-data-dir=/Users/maxsmacmini/.linkedin-mcp/chrome/default`

Verify with:
```bash
curl -s http://127.0.0.1:9222/json/version
```
If no port is listening, start any Chrome with `--remote-debugging-port=9222` and navigate it to the URL.

## Working pattern (Python + websockets)

Needs `websockets` (NOT `websocket-client`). System python3 on this Mac has `websockets`; `websocket-client` does not.

```python
import asyncio, json, urllib.request, itertools
import websockets

def get_target():
    arr = json.loads(urllib.request.urlopen('http://127.0.0.1:9222/json/list').read().decode())
    for t in arr:
        if t.get('type') == 'page' and 'portal.fl.revenuepremier.com' in t.get('url', ''):
            return t
    raise SystemExit('target not found')

async def cdp(wsurl):
    async with websockets.connect(wsurl, max_size=20_000_000) as ws:
        ids = itertools.count(1)
        async def send(method, params=None):
            i = next(ids)
            await ws.send(json.dumps({'id': i, 'method': method, 'params': params or {}}))
            while True:
                m = json.loads(await ws.recv())
                if m.get('id') == i:
                    return m
        await send('Runtime.enable')

        # Click a checkbox and read button state back
        r = await send('Runtime.evaluate', {'expression': r'''
(() => {
  const norm = s => (s||'').replace(/\s+/g,' ').trim();
  const cb = [...document.querySelectorAll('input[type="checkbox"]')][0];
  if (cb && !cb.checked) {
    cb.click();
    cb.dispatchEvent(new Event('input', {bubbles:true}));
    cb.dispatchEvent(new Event('change', {bubbles:true}));
  }
  const next = [...document.querySelectorAll('button')].find(b =>
    norm(b.innerText || b.textContent || b.getAttribute('aria-label')).toLowerCase() === 'next');
  return {afterChecked: cb && cb.checked, nextDisabled: next ? next.disabled : null,
          text: norm(document.body.innerText).slice(0, 1500)};
})()
''', 'returnByValue': True, 'awaitPromise': True})
        print(json.dumps(r['result']['result']['value'], indent=2))

asyncio.run(cdp(get_target()['webSocketDebuggerUrl']))
```

## Reusable JS idioms

- **Button by label**: find by normalized `innerText`/`aria-label`; click via `el.click()`; check `el.disabled` first (some portals render Next disabled until all fields + captcha are valid).
- **Input change that React/Angular listens to**: set value, then dispatch `input` + `change` events (same trick as the 2captcha injection in the main SKILL.md).
- **Form inventory**: return `[...document.querySelectorAll('input,select,textarea,button')].map(e => ({tag, type, id, name, placeholder, value, checked, disabled, label: labelFor(e)}))` to learn field IDs without guessing.
- **After navigation**: `Runtime.evaluate` for `location.href` — WebSphere portals rewrite URLs with `!ut/p/z1/...` state tokens; compare against the pre-click URL to detect step changes.

## Pitfalls

- Hidden helper buttons are present in the DOM but visually absent (e.g. session/CSR "Continue" buttons on Revenue Premier). Pick the button by its visible text (`Next`, `Cancel`), not by index.
- reCAPTCHA v2 fields appear as a hidden `textarea#g-recaptcha-response`; Next stays disabled until the token is solved — that is a real human/solver stop point, not a selector bug.
- `websockets` max_size must be raised (`20_000_000`) or large page payloads kill the connection.
- This drives the real logged-in/visible Chrome — don't use it to bypass logins; use it only for form mechanics the typed-browser layer can't reach.
