# Header profile menu popup fix — 2026-05-04

## Trigger

Max reported that clicking the top-right profile control opened `/profile` directly instead of opening the profile popup/menu. He also called out the Figma `Lobby Creator` frame (`10793:22853`) and noted `Help Center` should stay on one line.

## Root cause

`src/components/Header/Header.js` already had `menuOpen` state and menu DOM, but the visible profile trigger was wired to `navigate('/profile')`. That bypassed the popup entirely.

The Figma export confirmed the intended topbar menu exists inside local design handoff:

- Local node: `desings/figma-handoff/current-app-flow-beta/children/29-lobby-creator-10793-22853/node.json`
- `Master Top Bar` menu frame: 160x160
- Items: `Profile`, `Settings`, `Help Center`, `Log out`
- `Help Center`: 15px Neue Regrade, one text run, 82x18 in the Figma node
- Figma has `Show Profile Icon#770:0` set false in this frame; do not blindly add a duplicate visible profile icon unless Max explicitly asks for that layout pass.

## Fix pattern

In `Header.js`:

1. Add `handleProfileClick` that toggles `menuOpen` and closes `notifPanelOpen`.
2. In `handleNotificationClick`, close `menuOpen` before toggling notifications.
3. Change the profile trigger from `aria-label="Profile"` + `navigate('/profile')` to:
   - `aria-label="Profile menu"`
   - `aria-haspopup="menu"`
   - `aria-expanded={menuOpen}`
   - `onClick={handleProfileClick}`
4. Keep `/profile` navigation on the first menu item, not the outer trigger.
5. Add `role="menu"` and `role="menuitem"` to make tests and browser checks precise.

In `header.scss`:

- Keep menu item spans inheriting menu typography and one-line text:

```scss
.topbar__menu-item span {
  font: inherit;
  line-height: inherit;
  white-space: nowrap;
}
```

Optional active affordance may be applied to `.topbar__profile--active .topbar__avatar`, but avoid adding new chrome beyond the existing control.

## Verification

Targeted regression test:

```bash
CI=true npm test -- --runTestsByPath src/components/Header/Header.test.js --watchAll=false
```

Build:

```bash
npm run build
```

Browser runtime check with dev auth bypass:

```bash
REACT_APP_DEV_AUTH_BYPASS=1 PORT=3210 BROWSER=none ./node_modules/.bin/react-scripts start
```

Use `http://localhost:3210/lobby` (not `127.0.0.1`) because `devAuthBypass` only allowlists `localhost`.

Probe after clicking `Profile menu`:

```js
(() => {
  const item = [...document.querySelectorAll('.topbar__menu-item')]
    .find(el => el.textContent.trim() === 'Help Center');
  const span = item?.querySelector('span');
  const cs = span && getComputedStyle(span);
  return {
    fontSize: cs?.fontSize,
    lineHeight: cs?.lineHeight,
    whiteSpace: cs?.whiteSpace,
    wraps: span ? span.scrollHeight > span.clientHeight || span.getClientRects().length > 1 : null
  };
})()
```

Expected: `fontSize: 15px`, `lineHeight: 18px`, `whiteSpace: nowrap`, `wraps: false`.

## Pitfalls

- Do not add a second overlay/profile button as a visual workaround. The existing Header topbar has the real menu state; wire it correctly.
- If browser shows the sign-in screen while testing local dev, check hostname. `127.0.0.1` does not activate the bypass; `localhost` does.
- The project `npm start` script forces `PORT=3200`; use `./node_modules/.bin/react-scripts start` directly when needing another port.
