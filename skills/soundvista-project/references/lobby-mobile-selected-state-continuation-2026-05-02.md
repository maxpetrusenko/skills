# Lobby mobile selected-state continuation — 2026-05-02

Context: resumed `SoundVista Design Alignment` with active task `fix-mobile-lobby-selected-post` after the desktop forced-overlay-card task was completed.

## Useful local target evidence

Canonical selected mobile lobby target is available locally:

- Figma render: `/Users/maxpetrusenko/Desktop/Projects/SoundVista/desings/figma-handoff/current-app-flow-beta/children/28-lobby-mobile-10793-23429/render.png`
- Figma node JSON: `/Users/maxpetrusenko/Desktop/Projects/SoundVista/desings/figma-handoff/current-app-flow-beta/children/28-lobby-mobile-10793-23429/node.json`
- Node id: `10793:23429`
- Root size: `448 x 922.8`

If vision analysis fails or is quota/503 unavailable, inspect the Figma JSON directly. Extract relative coordinates by subtracting the root `absoluteBoundingBox.x/y` from each node's bounds.

Key geometry observed from `10793:23429`:

- Whole composition includes an iPhone/device frame, not just an app screenshot.
- Inner screen `Screen (CHANGE HERE)`: roughly `x 18.2, y 15.3, w 411.6, h 892.2`.
- Inner lobby frame begins around `x 11.6, y -6.4, w 427.9, h 930.2` relative to root.
- Dynamic island: `x 164.7, y 30.1, w 118.7, h 34.5`.
- Topbar: `x 174, y 84, w 204, h 52.2`; user label text `Alex` at `x 286, y 101.6`.
- Bottom nav: `x 67, y 810, w 300, h 48`.
- Bottom nav selected content text: `No Matter What` at `x 162, y 820`; `Jax Dope` at `x 162, y 838`.
- Selected badge: text `Collectible` around `x 200, y 518`.
- Visible target text is sparse; there is no invented mobile hero headline/card stack in this selected state.

## Implementation direction

- Keep desktop `/lobby` scene-first. Forced desktop deterministic foreground overlay cards were removed so the real 3D catalog scroll is the default visible layer.
- For mobile selected-post state, model the Figma phone-framed selected composition explicitly rather than reusing the old mobile hero/card-stack UI.
- Mobile unselected should keep slow spatial/3D movement behind the UI; selected should align to the static `10793:23429` selected-state composition.
- Do not depend on Gemini/browser vision for this pass; local Figma JSON geometry is sufficient and more reliable.

## Pitfalls

- The mobile selected target is easy to misread as a generic app viewport; it includes device chrome and frame geometry. If parity is judged against this render, omitting the phone frame can dominate the diff.
- If the session is interrupted by tool-call limits, the active state may be partially edited. Resume with `git diff --stat`, then inspect `LobbyPage.js`, `LobbyFigmaLayer.*`, and the Figma node JSON before touching styles.
- Tests/build are not enough for this class of change. Browser verification is required for z-index/hitbox layering and parity capture is required for design alignment.
