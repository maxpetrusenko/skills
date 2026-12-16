# SoundVista lobby parity pass — 2026-05-01

Use this as a compact reference for future `/lobby` design-alignment continuations.

## Changes made

Files touched during the pass:

- `src/pages/LobbyPage.js`
- `src/pages/LobbyPage.scss`
- `src/components/Navbar/Navbar.js`
- `src/components/Navbar/navbar.scss`
- `src/components/Header/header.scss`

High-impact patches:

- Swapped the lobby wordmark import from `soundvista-wordmark.svg` to `lobby-logo.svg`.
- Added deterministic desktop Figma-style lobby foreground cards:
  - `DAN CURRY`
  - `ALEX DONOVAN`
  - `SV PODCAST`
- Added blurred/ambient background card layer and stronger green haze above the Three canvas.
- Tuned lobby logo position/size/opacity toward the desktop Figma target.
- Tuned topbar right offset for lobby.
- Collapsed the bottom player/nav dock for real lobby rendering via the `isLobby` prop.
- Added lobby-specific dock CSS: narrower, centered, lower, darker treatment.

## Navbar test pitfall

Do not collapse the Navbar based only on `location.pathname === "/lobby"`.

`Navbar.test.js` defaults its mocked route to `/lobby` but does not pass `isLobby`. Pathname-only collapse caused multiple existing Navbar tests to fail because player controls were hidden. The fix was:

```js
const [isPlayerExpanded, setIsPlayerExpanded] = useState(
  () => !(location.pathname === "/upload" || isLobby)
);

useEffect(() => {
  if (location.pathname === "/upload" || isLobby) {
    setIsPlayerExpanded(false);
  }
}, [isLobby, location.pathname]);
```

## Verification results

Commands run:

```bash
CI=true npm test -- --watchAll=false
npm run build
npm run parity:capture:lobby
```

Results:

- Tests passed: `30 passed`, `4 skipped`; `205 passed`, `32 skipped`.
- Build passed / compiled successfully.
- Lobby parity still failed strict threshold:
  - Previous known diff: about `38.9104%`
  - New measured diff: `37.8229%`
  - Threshold: `2%`

Generated artifacts from that run:

```text
test-results/parity/2026-05-01T20-47-55-559Z/lobby-default-desktop/current.png
test-results/parity/2026-05-01T20-47-55-559Z/lobby-default-desktop/target.png
test-results/parity/2026-05-01T20-47-55-559Z/lobby-default-desktop/diff.png
test-results/parity/2026-05-01T20-47-55-559Z/lobby-default-desktop/report.json
test-results/parity/2026-05-01T20-47-55-559Z/lobby-default-desktop/contact-sheet.png
```

## Image-analysis workaround

Vision analysis returned Gemini 503s during this pass. Pillow was not available in the sandbox, but the repo has `pngjs` and `pixelmatch`. Use a Node script with `pngjs` to compute rough region stats or generate a contact sheet from target/current/diff images.

Useful region finding from the pass showed heavy mismatch in:

- top-left logo area;
- top-right header/topbar area;
- center cards/background area;
- bottom nav area.

## Next best moves

1. Treat generated `target.png` as ground truth when Figma node IDs drift.
2. Reduce/mask the live Three scene if strict measured parity matters; broad background mismatch dominates the diff.
3. Tune foreground card positions/sizes/rotations against the target screenshot, not only by eye in the app.
4. Tighten topbar and dock geometry after cards/background, because those regions still produce large changed-pixel percentages.
5. If the target is a composed raster-like Figma export, consider a more static desktop parity layer rather than chasing pixel-perfect parity through live components alone.
