# Lobby measured recovery — 2026-05-02 late pass

Context: continued SoundVista Design Alignment after context compression. Active lane was `/lobby` desktop/mobile parity with verified captures and tests.

Verified final commands:

```bash
npm run parity:capture:lobby
npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile
CI=true npm test -- --watchAll=false
npm run build
```

Final verified results:

- Desktop lobby default: `29.5528%` diff at `test-results/parity/2026-05-02T04-28-13-496Z/lobby-default-desktop/report.json`.
- Mobile lobby default: `15.4726%` diff at `test-results/parity/2026-05-02T04-27-59-400Z/lobby-mobile-default-mobile/report.json`.
- Full tests passed: 30 suites, 205 tests, 4 skipped suites.
- Production build compiled successfully; only existing Browserslist and Node `fs.F_OK` warnings.

Comparison to fresh continuation baseline:

- Desktop improved from `37.9191%` (`test-results/parity/2026-05-02T02-32-32-744Z`) to `29.5528%`, absolute `8.3663` percentage points / `22.06%` relative reduction.
- Mobile improved from `15.5055%` (`test-results/parity/2026-05-02T02-32-44-205Z`) to `15.4726%`, a small `0.0329` percentage-point reduction.
- Strict 2% parity still fails; report as measured progress, not completion.

Code changes that measured well:

- Desktop: reduce Three canvas to faint depth (`.lobby-page__canvas { opacity: 0.08 !important; }`) and let deterministic Figma-layer foreground carry the composition.
- Desktop: dim generic ambient cards to `opacity: 0.12 !important` with blurred/dim filters. This nudged desktop from about `29.64%` to `29.55%` in fresh captures.
- Mobile: darker phone-screen scene base (`#101208`), top radial reduced to `rgba(230, 255, 231, 0.24)` / `rgba(166, 246, 174, 0.10)`, and deterministic mobile wash increased to `rgba(140, 180, 120, 0.11)`. This improved mobile from `15.5104%` to `15.4726%` in the local sweep/capture.

Pitfalls found:

- Large desktop Playwright screenshot sweeps can hang with `/lobby` WebGL/Three content. Keep sweeps small or use offline `pngjs`/`pixelmatch` region scripts.
- Desktop parity captures vary slightly run-to-run because of dynamic scene/canvas timing. Rerun a suspicious regression once before reverting CSS that should not affect the viewport.
- Mobile background sweeps gave tiny gains only; more meaningful next progress likely requires exact topbar/device-frame/nav raster alignment or target extraction, not more random hue nudges.

Brain write:

- Durable report stored at `reports/soundvista-lobby-parity-2026-05-02` in gbrain.
