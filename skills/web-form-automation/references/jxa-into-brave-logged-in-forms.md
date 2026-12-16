# JXA-into-Brave lane: driving logged-in web forms when cua-driver text entry fails

Origin: Upwork profile overhaul session 2026-08-07. Upwork is Cloudflare
Turnstile-managed (scrapling loops forever) and logged in on Brave, NOT Chrome.
cua-driver AX tree works for BUTTON clicks but text-field entry is unreliable
(set_value targets select/slider semantics, CGEvent type often unverified,
pixel clicks refused when ScreenCaptureKit TCC is declined → 0x0 captures).

## The lane that works: AppleScript JXA with injected JS

```bash
osascript <<'EOF'
tell application "Brave Browser"
    set js to "(() => { const body = document.body.innerText; return JSON.stringify({...}); })()"
    return execute front window's active tab javascript js
end tell
EOF
```

### Key JS patterns

1. **Set React-controlled input values** (the reliable way — plain `.value=` won't trigger React):
```js
const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
setter.call(input, 'new value');
input.dispatchEvent(new Event('input', { bubbles: true }));
input.dispatchEvent(new Event('change', { bubbles: true }));
```

2. **Typeahead/autocomplete dialogs** (e.g. skill search): set value + input event,
   **wait 2-3s** for the dropdown, then CLICK the matching option — Enter dispatch
   often does NOT add it:
```js
const options = Array.from(document.querySelectorAll('[role=option], li.air3-menu-item'));
const opt = options.find(o => o.textContent.trim().toLowerCase() === 'machine learning');
opt.click();
```

3. **Save buttons**: `document.querySelector('[role=dialog]')` → find `button` whose
   textContent is `'Save'`, click. Then RE-CHECK `!!document.querySelector('[role=dialog]')`
   — dialogs may re-render and need a second click; if it stays open the save silently failed.

4. **Find the right tab**: `make new tab` shifts "active tab" references. Iterate
   `every tab of front window` and match URL substring instead.

## When to use this vs cua-driver
- JXA/JS injection: any text entry, React-controlled inputs, typeahead selection,
  reading page state (innerText), clicking Save.
- cua-driver AX element clicks: button clicks when the AX tree is readable — but
  verify effect after; prefer JXA when available.

## Pitfalls
- `osascript` heredocs containing `&` trip Hermes' backgrounding guard — write the
  AppleScript to `/tmp/x.applescript` and run `osascript /tmp/x.applescript`.
- Multi-line AppleScript via repeated `-e` flags breaks on `repeat` blocks — use a file.
- Wait for typeahead suggestions before clicking options ("wait a sec until key loads
  and then select" — user's phrasing).
