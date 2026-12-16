# Vault view toggle Figma asset pass — 2026-05-02

## Trigger

Max provided `/Users/maxpetrusenko/Desktop/Projects/SoundVista/desings/_extracted/vault-grid.svg` and asked for the same toggle icon in Vault: full view should show the left/full option active, grid view should show the right/grid option active.

## Root-cause pattern

Do not rebuild the Figma toggle with CSS glyphs or overlay an extra decorative toggle. Use the exported two-state asset as the visual source of truth, then keep transparent functional buttons over the two segments for accessibility/click handling.

Implementation shape that worked:

- Existing grid asset: `src/assets/figma/vault/vault-grid-toggle.svg`.
- Added full-state paired asset: `src/assets/figma/vault/vault-full-toggle.svg` by mirroring the Figma state:
  - left 40x40 segment highlighted at `x=23`, grid/full outline stroked white;
  - right grid icon inactive with `#B7B7B7` strokes;
  - same outer 126x86 viewBox/blur/filter/chrome as grid asset.
- `VaultPage.js` imports both assets and selects with `activeView === 'grid' ? vaultGridToggle : vaultFullToggle`.
- `VIEW_TABS` should contain semantic ids/labels only; no CSS glyph descriptors.
- Render one decorative `<img className="vault-page__view-art ..." alt="" aria-hidden="true" />` behind two real buttons.
- The buttons remain aria-labelled and `aria-pressed`; the image is decorative.
- Remove old `.vault-page__view-glyph` CSS-generated icons. They were duplicate/hardcoded visual chrome.
- Align click targets to the Figma segments with the cluster dimensions `126x86`, padding `23px`, gap `0`, and buttons sized `40x40`.

## Verification used

```bash
CI=true npm test -- --runTestsByPath src/pages/VaultPage.test.js --watchAll=false
npm run build
git diff --check -- src/pages/VaultPage.js src/pages/VaultPage.scss src/pages/VaultPage.test.js src/assets/figma/vault/vault-full-toggle.svg
```

The test should assert:

- full state uses `vault-full-toggle.svg`;
- grid state uses `vault-grid-toggle.svg`;
- old `.vault-page__view-glyph` nodes are absent;
- `aria-pressed` and query-string state still work.

## Pitfalls

- Vision analysis may fail directly on SVG MIME type. Inspect/read the SVG XML instead; compare path strokes and highlighted rect positions.
- `npm run build` can create a large `build/` folder. On Max's machine disk was critically low (~100-350Mi free), so remove generated build artifacts after a successful verification if space is tight.
- Avoid making one active state by CSS filters/coloring. The Figma export already encodes subtle fills/strokes/blur; use paired assets for the paired state.
