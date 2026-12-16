# SoundVista mobile dashboard/upload parity pass — 2026-05-02

## Context

Continuation from the SoundVista design-alignment/parity work. The active lane was measured mobile/desktop parity fixes after three user-provided mobile reference screenshots:

- mobile dashboard detail: `/dashboard?item=shadow-portrait`
- mobile dashboard overview: `/dashboard`
- mobile upload form: `/upload`

Existing Linear phase tickets were already present:

- `MAX-102` mobile dashboard parity overview/detail
- `MAX-103` mobile upload parity responsive form
- `MAX-104` lobby desktop/mobile measured regression recovery

## Implementation changes that verified cleanly

Dashboard:

- Mobile overview should not render with the overflow/card menu already open. Changing the default `openMenuId` from `"session-24"` to empty removed that unintended first-render state.
- Mobile detail should retain the selected media as the dominant hero and overlay the selected item category/title on the image. This matched the reference detail structure better than leaving the hero visually anonymous.

Upload:

- Remove dummy placeholder copy/noise from runtime captures (`Lorem ipsum`, `000x000` style artifacts). The mobile screenshot references showed real form content, not scaffold placeholders.
- Make the upload action tray fixed on mobile, above the bottom nav, rather than sticky inside the form panel. A sticky tray inside a blurred/backdrop-filtered ancestor rendered misleading geometry in browser probes.
- Important CSS quirk: `position: fixed` descendants inside a `backdrop-filter` ancestor can be positioned relative to that ancestor/containing block in Chromium. Removing mobile `backdrop-filter` from `.upload-page__form-panel` restored expected viewport-fixed placement.

## Verification commands/results

Targeted tests:

```bash
CI=true npm test -- --watchAll=false --runTestsByPath src/pages/DashboardPage.test.js src/components/Header/Header.test.js src/pages/LobbyPage.test.js
```

Result: 3 suites passed, 22 tests passed.

Build:

```bash
npm run build
```

Result: compiled successfully. Browserslist stale warnings only.

GStack captures were written under:

```text
.hermes/mobile-evidence-20260502-after/dashboard.png
.hermes/mobile-evidence-20260502-after/detail.png
.hermes/mobile-evidence-20260502-after/upload.png
.hermes/mobile-evidence-20260502-after/contact-sheet.png
```

Runtime upload geometry at 400x881 after the fixed/backdrop-filter correction:

```json
{
  "uploadActions": { "x": 15, "y": 731, "w": 370, "h": 72, "position": "fixed" },
  "navbar": { "x": 68, "y": 825, "w": 264, "h": 48 }
}
```

This confirms Cancel/Continue sit above the nav.

## Strict parity status

Mobile dashboard/upload did not have canonical mobile entries in `targets.json`; use user screenshots plus runtime captures as evidence, but do not claim strict parity for these mobile states until canonical targets exist.

Desktop upload strict parity still failed:

```bash
npm run parity:capture -- --route /upload --state default --viewport desktop --no-start
```

Result:

```text
upload-default-desktop: failed diff=11.8845%
test-results/parity/2026-05-02T02-55-01-075Z
```

Desktop dashboard strict parity capture was blocked by Figma export drift:

```text
Figma did not return an image URL for 9997:21473.
```

## Linear updates made

Credentials were available via Doppler. Queried and updated Linear:

- `MAX-102`: moved to In Progress; commented with dashboard changes and evidence paths.
- `MAX-103`: moved to In Progress; commented with upload changes, runtime geometry, and desktop upload parity score.
- `MAX-104`: queried but left unchanged in this pass.

## Durable lesson

For SoundVista mobile parity where canonical mobile Figma nodes are absent from the parity target config, treat user-provided screenshots + GStack runtime probes as implementation evidence, not strict parity proof. Keep strict parity claims limited to routes/states that `scripts/parity-capture.mjs` can score. When updating Linear, include evidence paths, measured geometry, and explicit blockers instead of claiming pixel-perfect completion.

## Pitfalls

- Do not trust CSS `position: fixed` inside a `backdrop-filter` panel until browser geometry proves it. Chromium can effectively anchor fixed descendants to the filtered ancestor.
- Vision tools can fail or return empty content under load; fall back to contact sheets, OCR, DOM probes, and parity artifacts rather than looping.
- `gbrain report` may write a local repo `reports/...` markdown file without indexing it into the default brain source. Verify with `gbrain get`; if missing, sync/import explicitly or treat it as a local artifact only.
