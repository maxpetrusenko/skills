# Lobby verification continuation — 2026-05-02

Context: resumed after context compression/tool-limit while the active SoundVista task was verification for lobby/design parity work.

Verified commands:

```bash
CI=true npm test -- --watchAll=false src/pages/LobbyPage.test.js src/components/Header/Header.test.js
npm run build
npm run parity:capture:lobby -- --no-start
npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile --no-start
```

Results:
- Targeted tests passed: 2 suites, 17 tests.
- Production build compiled successfully. Warnings only: stale Browserslist data and Node `fs.F_OK` deprecation.
- Fresh desktop lobby parity failed strict 2% threshold: `38.1836%` at `test-results/parity/2026-05-02T01-38-18-960Z/lobby-default-desktop/report.json`.
- Fresh mobile lobby parity failed strict 2% threshold: `16.9646%` at `test-results/parity/2026-05-02T01-38-56-842Z/lobby-mobile-default-mobile/report.json`.

Important regression comparison:
- Best desktop run found in local history: `23.8194%` at `test-results/parity/2026-05-02T01-31-27-791Z/lobby-default-desktop`.
- Best mobile run found in local history: `14.8918%` at `test-results/parity/2026-05-02T01-10-29-957Z/lobby-mobile-default-mobile`.
- Fresh captures regressed versus those bests, so verification should not conclude "done" even when tests/build pass.

Runtime-check caveat:
- A Playwright route probe using `waitUntil: 'networkidle'` timed out on `/lobby`; Three/WebGL/canvas activity can prevent network-idle-style checks from settling.
- Retrying with `waitUntil: 'domcontentloaded'` plus explicit body/selectors is better, but a headless check returned zero-sized lobby metrics in one attempt while the project parity script still captured `/lobby` and browser live inspection showed lobby DOM text/topbar/nav. Treat this as a check-method limitation unless reproduced in the real browser.

Reusable verification lesson:
- On continuation, run a fresh parity capture, then compare fresh diff against the best known local run for the same case before summarizing. Passing tests/build only proves stability, not parity progress.
- If fresh parity is worse than a previous best, stop and isolate the regression before stacking more CSS changes.
