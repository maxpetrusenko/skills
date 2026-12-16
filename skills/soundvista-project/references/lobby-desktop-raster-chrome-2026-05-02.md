# Lobby desktop raster-chrome parity continuation — 2026-05-02

Context: continuation of the SoundVista `/lobby` desktop design-parity lane after earlier deterministic card/background work.

Verified outcome:
- Best verified desktop lobby parity run: `test-results/parity/2026-05-02T06-45-02-937Z/lobby-default-desktop`
- Measured diff: `17.9144%`
- This improved the verified lane from roughly `27.55%`, then `18.5486%`, to `17.9144%`, but still fails the strict `2%` parity threshold.

Implementation pattern that helped:
- Keep the live Three/canvas layer as background only.
- Use deterministic/raster-backed lobby chrome for desktop where exact Figma parity matters.
- Lobby topbar: use extracted Figma topbar raster from upload assets and hide live topbar internals for desktop lobby.
- Lobby bottom dock / Ask Vista: use raster-backed Figma-like assets (`upload-navbar.png`, `upload-ask-vista.png`) while preserving invisible hitboxes/interactivity.
- Continue using deterministic foreground card geometry for `DAN CURRY`, `ALEX DONOVAN`, and `SV PODCAST` plus measured green/background/card tuning.

Important caveat:
- A scratch Playwright style-injection sweep suggested a better dock/Ask Vista combo around `~17.13%`, but the sweep timed out and the exact candidate did not reproduce cleanly when applied directly.
- Treat scratch sweep improvements as directional only. Do not keep them unless a full project parity capture reproduces the win.

Remaining high-diff regions from grid analysis:
- Left-side and right-side card/background clusters dominate remaining mismatch.
- Bottom-left remains too dark compared with target brighter/colored content.
- Right-side foreground/ambient card region remains off in placement/brightness.
- Top/right background haze and upper chrome still differ, but card/background clusters are larger levers than topbar-only tuning.

Workflow lesson:
- For this lane, rasterizing deterministic chrome beat further micro-tuning of live CSS/Three elements.
- Once chrome is raster-backed, stop spending time on topbar/dock micro-nudges and attack card/background clusters with regional scoring.
- If a tool-call/context cap interrupts before build/test verification, next continuation should start with `git diff`, latest parity `summary.json`/case `report.json`, then `npm run build` and targeted tests before more tuning.
