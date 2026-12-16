# SoundVista current design diff poll — 2026-05-04

Purpose: compact record of the repo state Max asked Hermes to learn from before future SoundVista design work.

Repo: `/Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista`

Commands run:

```bash
git status --short --branch
git diff --name-status
git diff --stat
```

Observed state:

- Branch: `main...origin/main`
- Large uncommitted redesign/design-system pass: 44 tracked files changed, 3109 insertions, 1426 deletions.
- New untracked coverage/assets include:
  - `e2e/shell-anchors.spec.js`
  - `e2e/vista-ai.spec.js`
  - `public/fonts.css`
  - `public/fonts/`
  - `src/assets/figma/profile/*`
  - `src/assets/figma/vault/vault-full-toggle.svg`
  - `src/components/VistaAI/VistaAI.test.js`
  - `src/layouts/AppShell.test.js`

High-signal changes:

1. Shell/chrome is being centralized.

   `AppShell.scss` now owns shell geometry and shared glass variables. Header/Nav/Vista consume these through CSS custom properties. Future route-specific chrome fixes should set/adjust variables at route/shell level, not duplicate chrome inside pages.

2. Header/Nav glass is systemized.

   `.topbar` and `.navbar` now consume `--sv-shared-glass-*` variables for radius, fill, stroke, shadow, and blur. Do not paste new glass treatments unless adding a token.

3. Typography direction is strict Neue Regrade.

   `_tokens.scss` moved body/display toward the same Neue Regrade font path. Global/default element leakage is still a risk, especially nested `span` and `button` text. Runtime computed-style checks are required for auth/footer fixes.

4. Vista AI moved from static FAQ cards toward product-linked behavior.

   `VistaAI.js` now uses role helpers and `CONTENT_CATALOG`, with collectible suggestions, mock replies, chat state classes, creator balance, and no page backdrop. The design direction is panel-as-real-product, not decorative overlay.

5. Vault controls are asset-backed but semantic.

   Vault now imports Figma toggle assets and uses `VaultViewToggle`/`VaultFilters`. Pattern: decorative art plus transparent accessible buttons. Avoid CSS replacement glyphs or duplicate controls.

6. Profile work is much richer and fixture/theme driven.

   Profile now has consumer/creator presets, profile theme vars, profile images, mobile creator orbit, and mobile/desktop route variants. Future fixes should identify the selected profile mode before patching styles.

7. Verification is increasingly design-system aware.

   New Playwright tests assert shared shell bounding boxes across routes and Vista AI scroll/backdrop behavior. For component reuse fixes, add tests that lock owner behavior rather than only snapshotting appearance.

Operational rule extracted:

Before any future SoundVista design patch, load `soundvista-design-system-oneshot`, poll the live diff, identify the owner component, reuse tokens/CSS variables/assets/catalog data, and verify with targeted tests plus browser computed-style/bounding-box probes.
