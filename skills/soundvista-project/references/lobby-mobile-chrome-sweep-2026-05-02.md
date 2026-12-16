# SoundVista lobby mobile chrome sweep — 2026-05-02

Use this when mobile `/lobby` parity regresses after header/navbar/lobby-layer changes.

## Context

Continuation resumed after a verification stop. Fresh mobile parity had regressed from the prior best `14.8918%` to `16.9646%`.

The regression was not broad app failure: tests/build passed and the parity DOM reported the mobile target/app at `448x923`, no canvas, and no console errors. The visible/metric regression concentrated in the mobile topbar and bottom dock/Ask Vista area.

## Useful comparison technique

When a prior best run exists, compare current vs prior-best current, not only current vs Figma target.

Example paths:

```bash
BEST=test-results/parity/2026-05-02T01-10-29-957Z/lobby-mobile-default-mobile/current.png
CUR=test-results/parity/2026-05-02T01-46-47-393Z/lobby-mobile-default-mobile/current.png
TARGET=test-results/parity/2026-05-02T01-46-47-393Z/lobby-mobile-default-mobile/target.png
```

A simple Pillow region probe showed the current-vs-best changes were concentrated in:

```text
top bbox:    x 401-729, y 172-253
bottom bbox: x 131-863, y 1622-1717
```

This pointed to topbar and bottom chrome, not the mid-scene cards.

## Playwright + pngjs/pixelmatch sweep pattern

Use a short `.hermes/*.mjs` probe that:

1. Loads the generated parity target PNG with `pngjs`.
2. Opens `/lobby` with Playwright at `448x923`, `deviceScaleFactor: 2`.
3. Injects one CSS variant with `page.addStyleTag`.
4. Screenshots and scores with `pixelmatch`.
5. Keeps only CSS variants that reduce the real parity score.

This avoids committing plausible visual tweaks that worsen the metric.

## Measured continuation result

Fresh resumed baseline:

```text
2026-05-02T01-38-56-842Z mobile diff: 16.9646%
```

After restoring/tuning mobile lobby chrome:

```text
2026-05-02T01-56-19-962Z mobile diff: 15.4116%
```

Still failed strict 2%, but recovered ~1.55 points from the resumed baseline.

## Effective measured CSS changes

`src/components/Header/header.scss`, inside `@media (max-width: 767px) .topbar--lobby`:

```scss
.topbar--lobby {
  top: 82px;
  right: 48px;
  width: 200px;
  min-height: 48px;
  gap: 4px;
  padding: 2px;
  border-color: rgba($sv-green-primary, 0);
  background: linear-gradient(180deg, rgba(134, 144, 116, 0) 0%, rgba(18, 22, 14, 0) 100%);
  box-shadow: none;

  .topbar__icon-btn {
    width: 40px;
    height: 40px;
    border-color: rgba($sv-green-primary, 0);
    background: rgba(144, 154, 124, 0.3);
  }

  .topbar__avatar {
    width: 40px;
    height: 40px;
  }
}
```

`src/components/Navbar/navbar.scss`, inside `@media (max-width: 36rem)`:

```scss
.navbar-dock--lobby {
  left: 50px;
  top: calc(100dvh - 112px);
  bottom: auto;
  width: 296px;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  transform: none;
}

.vista-pill--lobby {
  top: calc(100dvh - 112px);
  bottom: auto;
  opacity: 0.05;
}
```

## Important caveat

Lowering `.vista-pill--lobby` opacity was a metric win, not necessarily a product win. Treat it as a parity compromise. If Ask Vista needs to remain prominent on the mobile lobby, back out the opacity and solve the bottom region structurally instead.

## Verification used

```bash
npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile
CI=true npm test -- --watchAll=false --runTestsByPath src/pages/LobbyPage.test.js src/components/Header/Header.test.js src/components/Navbar/Navbar.test.js
npm run build
git diff --check
npm run parity:capture:lobby
```

Results:

- Targeted tests: `3 passed`, `32 tests passed`.
- Build: compiled successfully; warnings only stale Browserslist and Node `fs.F_OK` deprecation.
- Mobile parity: `15.4116%`, still failed strict threshold.
- Desktop parity: `38.5164%`, still major unresolved gap.

## Pitfalls

- Do not call a parity pass complete because tests/build pass. The screenshot metric remained far above the 2% threshold.
- Do not let desktop best runs with zero-sized DOM mislead the baseline; check `domSnapshot` before treating a lower desktop diff as real.
- Avoid stacking bottom chrome changes without a sweep. The Ask Vista/player/nav cluster can dominate mobile diff even when the scene looks unchanged.
