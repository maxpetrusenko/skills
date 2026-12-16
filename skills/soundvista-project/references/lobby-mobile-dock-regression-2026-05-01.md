# SoundVista lobby mobile dock regression note — 2026-05-01

## Context

During the mobile-first `/lobby` parity continuation, an experiment attempted to replace the existing mobile lobby bottom navigation with a compact player-style dock.

Changed areas included:

- `src/components/Navbar/Navbar.js`
- `src/components/Navbar/navbar.scss`

The intent was to better match the visible lower overlay in the Figma mobile target. It was the wrong move.

## Measured result

Baseline mobile capture before the experiment:

- `npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile`
- Diff: about `21.4473%`

After the mobile-player dock experiment:

- Same parity command
- Diff: about `21.97%`

Regional comparison showed the bottom/dock area worsened:

- Dock threshold mismatch increased from about `25.19%` to about `30.33%`.
- Bottom threshold mismatch increased from about `26.20%` to about `28.38%`.

## Lesson

Do not replace the mobile lobby nav structure with the player dock unless a fresh target proves that the target is actually a player dock. The existing mobile nav baseline was closer by measurement.

For SoundVista lobby mobile parity, prefer this order:

1. Preserve the better measured bottom nav baseline.
2. Tune the broader high-impact raster differences first: topbar/header proportions, background hue/glow, deterministic cards, watermark/Ask Vista position, and any explicit device-frame composition.
3. Use regional diff metrics before/after risky UI-structure changes.
4. If a structural experiment worsens the regional or total diff, revert it immediately before continuing.
5. After any context compression/tool-limit stop, inspect `git diff` first because partial rollback can leave mixed Navbar JS/SCSS state.

## Continuation checklist

```bash
cd /Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista
git diff -- src/components/Navbar/Navbar.js src/components/Navbar/navbar.scss
npm test -- --watchAll=false src/components/Navbar/Navbar.test.js src/pages/LobbyPage.test.js
npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile
```

If the failed experiment is still present, revert the mobile-player dock logic/classes/styles before doing more parity tuning.
