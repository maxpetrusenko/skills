# SoundVista lobby mobile measured tuning continuation — 2026-05-01

Use this as a replay note for future `/lobby` mobile Figma parity passes.

## Context

Continuation resumed after context compression with the dev server already compiled on port 3200:

```bash
REACT_APP_DEV_AUTH_BYPASS=1 PORT=3200 npm start
```

The working tree already contained the larger mobile lobby deterministic/Figma-layer pass. The task was not to invent a new structure, but to continue measured parity improvements without stacking regressions.

## Baseline / target metric

Command:

```bash
npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile
```

Relevant run sequence:

- `2026-05-01T22-57-52-669Z`: fresh continuation baseline around `20.9344%` diff after earlier mobile-first restructuring.
- A dock/player structural experiment had already proven worse in prior notes; preserve the mobile nav unless fresh evidence contradicts it.
- `2026-05-01T23-16-53-860Z`: after background/watermark/dock tuning, `18.8058%` diff.
- `2026-05-01T23-18-16-596Z`: adding mobile layer green wash + glow blur improved to `18.0883%` diff.
- `2026-05-01T23-20-36-848Z`: topbar geometry/background tuning improved to `17.9931%` diff.
- `2026-05-01T23-38-59-767Z`: prior continuation baseline was `16.8506%` diff.
- `2026-05-02T00-09-26-473Z`: transparent mobile topbar chrome, subtle icon tile, wash/glow/dock tuning improved to `16.4145%` diff.
- `2026-05-02T00-28-22-582Z`: iPhone frame/notch tuning improved to `15.6531%` diff.
- `2026-05-02T00-33-00-519Z`: watermark tone tuning improved to `15.6454%` diff.
- `2026-05-02T01-06-01-419Z`: scene top gradient + frame thickness/inset tuning improved to `14.9908%` diff.
- `2026-05-02T01-08-57-565Z`: notch moved to `top: 30px`, height `34px`, improving to `14.8931%` diff.
- `2026-05-02T01-10-29-957Z`: mobile lobby topbar moved to `top: 82px`, improving to `14.8918%` diff.

Latest artifact for this pass:

```text
/Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista/test-results/parity/2026-05-01T23-20-36-848Z/lobby-mobile-default-mobile/current.png
/Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista/test-results/parity/2026-05-01T23-20-36-848Z/lobby-mobile-default-mobile/diff.png
/Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista/test-results/parity/2026-05-01T23-20-36-848Z/summary.json
```

## Effective measured changes

Mobile `LobbyPage.scss`:

- Add a subtle static green wash above the mobile figma layer:

```scss
.lobby-page__figma-layer--mobile::after {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: rgba(140, 180, 120, 0.06);
}
```

- Increase the mobile scene glow blur:

```scss
.lobby-page__scene::after {
  filter: blur(44px);
  opacity: 0.62;
}
```

Mobile lobby topbar in `Header/header.scss`:

```scss
.topbar--lobby {
  top: 86px;
  right: 64px;
  width: 200px;
  min-height: 48px;
  background: linear-gradient(180deg, rgba(134, 144, 116, 0.12) 0%, rgba(18, 22, 14, 0.12) 100%);

  .topbar__icon-btn {
    width: 40px;
    height: 40px;
    background: rgba(144, 154, 124, 0.1);
  }
}
```

Mobile `LobbyPage.scss` latest continuation wins:

```scss
.lobby-page::before {
  border-radius: 40px;
  border: 8px solid rgba(190, 215, 232, 0.3);
  box-shadow:
    inset 0 0 0 2px rgba(40, 40, 41, 0.94),
    inset 0 -34px 36px rgba(0, 0, 0, 0.72);
}

.lobby-page::after {
  top: 30px;
  width: 119px;
  height: 34px;
}

.lobby-page__scene::before {
  background:
    linear-gradient(180deg, rgba(76, 94, 56, 0.9) 0%, rgba(22, 26, 16, 0.06) 30%, rgba(13, 15, 9, 0.42) 100%),
    radial-gradient(circle at 50% 8%, rgba(230, 255, 231, 0.34), rgba(166, 246, 174, 0.14) 23%, rgba(20, 21, 13, 0) 46%),
    radial-gradient(circle at 50% 24%, rgba(190, 255, 196, 0.04), rgba(126, 214, 135, 0.015) 19%, rgba(20, 21, 13, 0) 38%),
    #14150d;
}

.lobby-page__watermark {
  opacity: 1;
  filter: brightness(1) contrast(1.02);
}
```

The scene/frame combination was found after regional scoring showed top/frame/bottom still dominant. The best measured combo was: top gradient alpha `0.9`, frame border `8px rgba(..., 0.3)`, inner inset `2px`, bottom inner shadow blur `36px`. This dropped global parity from `15.6454%` to `14.9908%`. The notch follow-up (`top: 30px`, `height: 34px`) dropped it to `14.8931%`.

`Header/header.scss` latest mobile lobby topbar:

```scss
.topbar--lobby {
  top: 82px;
  right: 64px;
  width: 200px;
}
```

This topbar move is a tiny measured win (`14.8931%` -> `14.8918%`); do not spend much more time there unless another region is exhausted.

`Navbar/navbar.scss` measured bottom dock continuation:

```scss
.navbar-dock--lobby {
  left: 68px;
  top: calc(100dvh - 112px);
  width: 296px;
}

.vista-pill--lobby {
  top: calc(100dvh - 112px);
}
```

Mobile lobby topbar in `Header/header.scss` latest measured tone:

```scss
.topbar--lobby {
  background: linear-gradient(180deg, rgba(134, 144, 116, 0) 0%, rgba(18, 22, 14, 0) 100%);
  border-color: rgba($sv-green-primary, 0);
  box-shadow: none;

  .topbar__icon-btn {
    border-color: rgba($sv-green-primary, 0);
    background: rgba(144, 154, 124, 0.3);
  }
}
```

These were found by running Playwright screenshots against the generated target with `pngjs` + `pixelmatch` in quick CSS-injection sweeps, then committing only changes that lowered the real parity score.

## Useful regional scoring probe

When the global score is opaque, compute regional diffs from target/current in a parity output dir:

```bash
BASE=/path/to/test-results/parity/<run>/lobby-mobile-default-mobile python3 - <<'PY'
from PIL import Image, ImageChops, ImageStat
import os
base=os.environ['BASE']
t=Image.open(os.path.join(base,'target.png')).convert('RGB')
c=Image.open(os.path.join(base,'current.png')).convert('RGB')
W,H=t.size
regions={
  'top_0_360':(0,0,W,360),
  'mid_360_1180':(0,360,W,1180),
  'bottom_1180_end':(0,1180,W,H),
  'topbar':(420,120,850,290),
  'logo':(60,110,300,270),
  'dock':(60,1560,830,1740),
  'full':(0,0,W,H),
}
for n,b in regions.items():
    d=ImageChops.difference(t.crop(b),c.crop(b))
    pix=list(d.getdata())
    print(n, 'mae', round(sum(ImageStat.Stat(d).mean)/(3*255)*100,2), 'px>20', round(sum(1 for p in pix if max(p)>20)/len(pix)*100,2))
PY
```

In this pass, top/topbar remained the largest structural mismatch after broad tuning:

```text
top_0_360 mae 13.73 px>20 50.71
topbar mae 14.37 px>20 58.44
dock mae 10.39 px>20 24.08
full mae 7.90 px>20 24.69
```

## Verification from the continuation

```bash
CI=true npm test -- --watchAll=false --runTestsByPath src/pages/LobbyPage.test.js src/components/Header/Header.test.js src/components/Navbar/Navbar.test.js
npm run build
git diff --check
```

Results:

- Targeted tests: `3 passed`, `32 tests passed`.
- Build: compiled successfully.
- `git diff --check`: clean.
- Build warnings only: stale Browserslist data and Node `fs.F_OK` deprecation.

## Pitfalls

- Do not trust plausible visual changes without the parity capture. Several plausible dock/player and background changes worsened the global diff.
- If using browser/vision for contact sheets, treat it as triage only. The real arbiter is `npm run parity:capture ...` plus `report.json`/`summary.json`.
- The generated summary file is `summary.json`, not `report.json` at the run root; per-case report is inside `lobby-mobile-default-mobile/report.json`.
- Keep the continuation bounded: improve one high-impact region, run parity/tests/build, then report. This avoids hiding regressions inside a giant CSS sweep.
