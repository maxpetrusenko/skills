# Lobby design alignment interaction continuation — 2026-05-02

Context: continuation from `SoundVista Design Alignment` after context compression. Active work was lobby parity/design usability, not pure pixel tuning.

## Durable implementation pattern

When the deterministic Figma-style lobby layer exists for parity, do not leave it as decorative-only DOM. Wire it to real catalog content while preserving the parity layer:

- Keep the Three.js sphere/canvas as ambient depth.
- Feed `LobbyFigmaLayer` from `LOBBY_PRIMARY_CONTENT` + `LOBBY_BOTTOM_CONTENT` instead of hardcoded card literals.
- Pick deterministic featured IDs for foreground positions, then repeat catalog items for ambient/background card positions.
- Make desktop deterministic cards real `button` elements with `aria-label="Open <title> by <artist>"` and `event.stopPropagation()`.
- Keep mobile deterministic layer visual-only if the mobile parity target depends on a static composition.
- Selecting a deterministic card should reuse the normal `CardDetail` preview and existing Step Inside handoff, not invent a second route/path.

## Rotation controls pattern

For the lobby, expose bounded rotation controls instead of relying on hidden/default Three controls:

- Maintain `rotationSpeed` in `LobbyPage` with named presets, e.g. Slow/Normal/Fast.
- Feed speed into both `OrbitControls.autoRotateSpeed` and `TrackballControls.rotateSpeed` so interaction feels coherent.
- A Pause/Resume control can reuse existing `autoRotate` state if the code treats that state as “rotation paused”. If semantics are inverted, name carefully in labels/tests.
- In `Rotatingsphere`, avoid an effect that disables auto-rotation on initial render just because `scroll.offset` appears in dependencies. Store the previous scroll offset in a ref and only pause/disable after an actual offset delta.

## Verification outcome from this continuation

Targeted checks after the interaction wiring:

```bash
npm test -- --watchAll=false LobbyPage.test.js Header.test.js --runInBand
npm run build
```

Both targeted tests and production build passed. Build only emitted stale Browserslist/caniuse-lite warnings.

## Pitfalls

- Context compression can leave partial code already edited. Start with `git status --short --branch`, `git diff --stat`, and targeted tests before assuming which task is complete.
- The deterministic lobby layer may have been introduced for parity, but product usability still requires selectable content. Treat decorative-only parity layers as a smell unless the target is explicitly non-interactive.
- Do not conclude `/lobby` and `/vault` are complete from tests/build alone. Browser verification is still required for overlay stacking, real click hitboxes, and vault view controls.
- If the user asks to continue a preserved task list, immediately restore/update todos and continue; do not re-plan from scratch.
