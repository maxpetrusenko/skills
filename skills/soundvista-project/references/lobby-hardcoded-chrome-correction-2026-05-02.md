# Lobby hardcoded chrome correction — 2026-05-02

## Trigger

Max flagged these issues during SoundVista lobby work:

- `lobby-page__rotation-controls` appeared somewhere unexpected and should be removed.
- `navbar__sep` looked clipped/weird.
- Two `topbar topbar--lobby` overlays appeared, including one hardcoded overlay he does not want.
- LCM/lobby content manager did not appear to work.
- Explicit preference: no hardcoded UI band-aids, no duplicate overlays; fix root causes and make the real functionality work.

## Correct workflow next time

1. Start with repo state and search before editing:
   - `git status --short --branch`
   - search for `lobby-page__rotation-controls`, `rotation-controls`, `topbar--lobby`, `navbar__sep`, `LCM`, `Lobby Content`, `Content Manager`, `content-manager`.
2. Remove invented lobby controls if present. Do not replace them with another visible control unless Figma/product source requires it.
3. For duplicated topbars, trace real component ownership:
   - `AppShell` renders global `Header` once.
   - `Header.js` previously used `const useCompactShell = isLobby || isPlayer`, which applies `topbar--lobby` to player too. Split route-specific classes instead of reusing lobby styles generically.
   - Look for CSS hardcoded overlays, especially `AppShell.scss` route rules that set `background: url(...upload-topbar...)` and hide `.topbar > * { opacity: 0; }`.
4. For clipped navbar separators, inspect `src/components/Navbar/navbar.scss` and route overrides before changing markup. Prefer functional sizing (`align-self: stretch` with vertical margins, or separator hidden when no player section exists) over fixed pixel hacks.
5. For LCM complaints, verify the implementation is actually wired:
   - `App.js` routes
   - dashboard/creator menu/nav
   - component names under `src`
   - role gating (`hasCreatorAccess`)
   If no real LCM exists under searched names, say so and wire the real manager surface rather than adding a fake lobby overlay.
6. Verify with targeted Jest plus build, and use browser inspection for z-index/clickability because Jest can pass while overlays are visually duplicated.

## Session result / verified fix pattern

The 2026-05-02 correction pass fixed this class of issue with root-cause component/CSS changes, not overlays:

- `src/layouts/AppShell.scss`: removed the hardcoded `upload-topbar.png` lobby treatment and restored visible functional topbar children.
- `src/components/Navbar/navbar.scss`: made `navbar__sep` a real `1px` flex item with `min-inline-size: 1px`, `flex: 0 0 1px`, `align-self: stretch`, and sane vertical margins so it does not clip.
- `src/utils/devAuthBypass.js`: treated local creator mode as one concept with aliases: `REACT_APP_DEV_AUTH_BYPASS`, `REACT_APP_LOCAL_CREATOR_MODE`, or `REACT_APP_LCM`; accepted `creator` as a truthy value.
- `.env.local`: local-only, gitignored place to enable creator bypass for dev. Do not commit secrets/env state.
- Tests added/updated: `AuthContext.test.js` for `REACT_APP_LCM=creator`; `LobbyPage.test.js` for absence of `.lobby-page__rotation-controls`.

Quick browser DOM verification used after build:

```js
(() => {
  const q = (s) => [...document.querySelectorAll(s)].map((el) => {
    const r = el.getBoundingClientRect();
    return { class: el.className, text: el.innerText, rect: { x: r.x, y: r.y, w: r.width, h: r.height }, display: getComputedStyle(el).display };
  });
  return {
    topbars: q('.topbar,.topbar--lobby'),
    rotationControls: q('.lobby-page__rotation-controls,[class*=rotation-controls]'),
    seps: q('.navbar__sep'),
  };
})()
```

Expected for `/lobby`: exactly one topbar, zero rotation controls, visible `navbar__sep` around `1px x 39px`.

## Pitfall

A prior SoundVista skill note said to add visible Slow/Normal/Fast/Pause rotation controls. Max later rejected that UI. Keep rotation behavior internal unless product/design explicitly asks for controls.
