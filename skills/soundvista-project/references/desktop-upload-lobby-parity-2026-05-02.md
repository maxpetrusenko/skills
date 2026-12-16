# Desktop upload + lobby parity continuation — 2026-05-02

Context: continuation after context compaction/tool-limit stop while working SoundVista Figma parity and Linear alignment.

## Verified evidence

- Desktop upload recapture: `test-results/parity/2026-05-02T03-33-27-228Z`, diff `11.8845%`.
- Desktop lobby run after deterministic-card/ambient tuning: `test-results/parity/2026-05-02T03-35-49-883Z`, diff `37.4455%`.
- Earlier desktop lobby run in same continuation was about `38.0321%`, so `37.4455%` was a small measured improvement.
- Prior/best-looking `23.8194%` lobby result is suspicious because associated report evidence had zero-sized DOM measurements. Treat it as anomalous until reproduced by a clean fresh capture.

## Linear state

- `MAX-104` was moved from Backlog to In Progress: SoundVista lobby parity desktop/mobile measured regression recovery.
- `MAX-102` and `MAX-103` were already In Progress.

## Code direction that survived

- Keep upload structure conservative when the metric is already near the local best.
- In `LobbyFigmaLayer.js`, keep the target text that matched previous better captures:
  - Dan footnote: `90+ IN THIS ROOM`.
  - Alex card type: `Performance`.
- In `LobbyFigmaLayer.scss`, measured safer desktop lobby direction was dimmer deterministic/ambient cards, not stronger background haze:
  - ambient card opacity around `0.08 !important`.
  - ambient card filter around `blur(5px) saturate(0.62) brightness(0.42) !important`.
  - featured-card darkening experiment ended at `saturate(0.6) brightness(0.58)` but still needed a fresh capture after the final patch before considering it verified.

## Failed experiment to avoid repeating blindly

A vision-guided desktop upload interpretation suggested adding visible Figma-like structure:

- `Upload Content` title.
- collectible checkbox.
- lorem/helper copy.
- removing thumbnail.
- `Alex Russo` preview name.

Actual metric worsened from `11.8845%` to `17.7084%`. The whole upload structural experiment was reverted. Lesson: for upload/lobby parity, treat vision descriptions as hypotheses only. The parity capture metric decides; revert immediately when the score rises.

## Useful scratch tooling pattern

Local scratch scripts under `.hermes/scripts/` used Playwright style injection plus project-local `pngjs`/`pixelmatch` sweeps:

- `lobby-desktop-sweep.mjs`
- `lobby-desktop-grid.mjs`
- `lobby-desktop-combo.mjs`
- `lobby-desktop-fine-sweep.mjs`

Use this for bounded CSS sweeps, but only keep changes verified by a clean project parity capture, not just scratch diff or visual contact sheets.

## Continuation checklist

1. Start with `git diff` because a tool-limit/context stop may have left a partial final SCSS patch.
2. Run `npm run parity:capture:lobby` before more tuning.
3. If the final featured-card filter worsens `37.4455%`, revert it to the last verified value.
4. Run `CI=true npm test -- --watchAll=false` and `npm run build` before status/client claims.
5. Add Linear comments with run roots and caveats, especially the anomalous `23.8194%` lobby result.
