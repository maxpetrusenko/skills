# Lobby desktop geometry continuation — 2026-05-02

Context: continuation after desktop lobby best verified run `17.9152%` in `test-results/parity/2026-05-02T06-46-12-233Z/lobby-default-desktop`.

Measured change kept:
- `src/components/LobbyFigmaLayer/LobbyFigmaLayer.scss`
  - DAN CURRY card: `left: 110px`, `top: 190px`, `width: 190px`.
  - SV PODCAST card: `right: 120px`, `top: 255px`, `width: 175px`, `rotate(11deg)`.

Verified result:
- `npm run parity:capture:lobby`
- latest good run: `test-results/parity/2026-05-02T07-13-56-490Z/lobby-default-desktop`
- desktop lobby diff: `17.666%`.
- This improves over the immediately prior stable `17.9152%` run by about `0.2492pp`, but still fails strict `2%` threshold.

Verification:
- `CI=true npm test -- --watchAll=false`: 30 passed, 4 skipped; 205 passed, 32 skipped.
- `npm run build`: compiled successfully. Warnings only: stale Browserslist/caniuse-lite and Node `fs.F_OK` deprecation.

Rejected experiments:
- SV PODCAST `width: 185px` + `rotate(12deg)` looked better in scratch style-injection but worsened real parity to `17.8044%`; reverted.
- Moving/brightening ambient-1 to bottom-left looked better in scratch style-injection but worsened real parity to `17.6909%`; reverted.
- One `23.8194%` run at `2026-05-02T07-13-38-129Z` was the known zero-sized DOM anomaly (`bodyTextLength: 0`, all measured boxes 0x0). It was immediately rerun and should not be treated as a regression.

Lesson: scratch Playwright sweeps are useful for direction, but final acceptance must be a clean `npm run parity:capture:lobby` with nonzero DOM dimensions. Keep only changes that reproduce in the real parity script.
