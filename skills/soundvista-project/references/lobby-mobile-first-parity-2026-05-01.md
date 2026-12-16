# SoundVista mobile-first lobby parity continuation — 2026-05-01

Use this as a compact reference when continuing `/lobby` mobile parity/design alignment.

## Situation

The mobile target (`/lobby`, state `mobile-default`, viewport `mobile`, Figma node `10793:18997`, `Lobby Consumer - Mobile`) was structurally different from the implementation. The app had an invented text hero/card-stack layout, while the target is a dark spatial lobby composition with subtle logo, topbar, bottom dock, Ask Vista pill, green orb/haze, and sparse floating cards.

## Changes made in the continuation

Files touched in this continuation:

- `src/pages/LobbyPage.js`
- `src/pages/LobbyPage.scss`
- `src/pages/LobbyPage.test.js`
- `src/components/Header/Header.js`
- `src/components/Header/Header.test.js`
- `src/components/Header/header.scss`

High-impact patches:

- Replaced mobile-only text hero/card-stack DOM with the deterministic Figma lobby layer used for desktop.
- Removed `MOBILE_STACK_IDS`, mobile copy, and unused creator/listener copy from `LobbyPage.js`.
- Added mobile-specific SCSS for:
  - dark green/black scene background;
  - central green haze/orb field;
  - blurred ambient cards;
  - small floating foreground cards for `DAN CURRY`, `ALEX DONOVAN`, `SV PODCAST`;
  - hidden desktop card text/badges/footnotes on mobile.
- Moved mobile lobby watermark lower/inside the composition.
- Tuned mobile lobby topbar size/position.
- Changed lobby header fixture display name from `Alex R` to `Nia` and updated the header test.
- Updated the mobile lobby test to assert the spatial lobby layer instead of the old text/card-stack layout.

## Verification

Commands run:

```bash
npm test -- --watchAll=false src/components/Header/Header.test.js src/components/Navbar/Navbar.test.js src/pages/LobbyPage.test.js
npm run build
npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile
```

Initial results:

- Targeted tests passed: `3 passed`, `32 passed` tests total.
- Build passed / compiled successfully.
- Mobile lobby parity still failed strict threshold:
  - New measured diff: `46.882%`
  - Threshold: `2%`

Initial artifacts:

```text
test-results/parity/2026-05-01T21-15-28-877Z/lobby-mobile-default-mobile/target.png
test-results/parity/2026-05-01T21-15-28-877Z/lobby-mobile-default-mobile/current.png
test-results/parity/2026-05-01T21-15-28-877Z/lobby-mobile-default-mobile/diff.png
test-results/parity/2026-05-01T21-15-28-877Z/lobby-mobile-default-mobile/report.json
```

Report details:

- DOM snapshot body text length dropped to `3`, confirming the text-heavy mobile hero was removed.
- Topbar measured `187x50`.
- Navbar measured `264x48`.
- Canvas was `null` on mobile, which is expected for the mobile deterministic composition.

Second continuation results:

- Added an explicit iPhone-frame-like mobile boundary/inset rounded screen around the lobby composition to match the target export crop.
- Moved the mobile green glow/haze upward, then narrowed and dimmed it; broad background/glow corrections produced the largest measurable improvement.
- Continued ambient-card opacity/filter tuning, especially lower-side floating cards that were too faint versus target.
- Measured diff improved across repeated parity captures:
  - `49.7015%` after earlier mobile card placement work.
  - `47.6457%` after device-frame/inset-screen patch.
  - `42.4678%` after moving glow upward.
  - `29.6142%` after narrowing/dimming glow.
  - `26.3629%` after further glow/background tuning.
- Latest measured artifact before tool cap:

```text
test-results/parity/2026-05-01T21-36-58-534Z/lobby-mobile-default-mobile/report.json
```

Caveat: the final two ambient-card opacity/filter tweaks were patched immediately before a tool-call cap and were not re-tested. On continuation, start with `git diff`, targeted tests, and a fresh mobile parity capture before trusting final numbers.

## Lessons / next moves

1. For mobile lobby parity, first match the mobile Figma structure, not the prior app behavior. Removing invented hero/card-stack chrome is a valid parity improvement even if the immediate pixel diff remains high.
2. After structural correction, strict diff is dominated by raster-level tuning: background hue/glow, exact topbar/dock/Ask Vista placement, and floating card opacity/blur/position.
3. Keep tests aligned with Figma intent: mobile should assert spatial lobby landmarks and absence of invented dock/hero chrome, not the old `Lobby card stack` region.
4. When a click immediately starts the lobby handoff on mobile, tests should assert navigation after timeline completion, not `CardDetail` visibility; the detail card is desktop preview behavior.
5. If strict `<2%` parity is the real goal, consider a more static/raster-like mobile composition instead of endlessly tuning live layered UI.
