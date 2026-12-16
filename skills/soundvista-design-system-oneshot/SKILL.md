---
name: soundvista-design-system-oneshot
description: Use when doing SoundVista UI/design work after Max has been improving designs. Poll current diffs first, infer reusable component/system direction, then implement one-shot using shared shell variables, tokens, real components, asset-backed controls, and verification instead of one-off visual hacks.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [soundvista, design-system, figma-parity, react, scss, reuse]
    related_skills: [soundvista-project, gstack-design-review, systematic-debugging]
---

# SoundVista Design System One-Shot

## Overview

SoundVista design work is no longer a screen-by-screen CSS patch game. Max is actively improving the design system, so each continuation must first poll the live repo changes and learn the component direction before touching UI.

The goal is to one-shot design fixes by reusing the system that is already emerging:

- shared shell anchor variables in `AppShell.scss`
- shared glass tokens consumed by Header/Nav/Vista controls
- route variants that set CSS variables instead of duplicating chrome
- component-backed behavior with semantic hitboxes, not decorative overlays
- Figma assets used as art only when they are the real visual source, with accessible buttons over them
- tests that lock anchors/interactions so future visual passes do not drift
- self-contained HTML design docs for dense review artifacts instead of long markdown when Max asks to review, plan, compare, or hand off design direction

If the fix feels like adding a new floating thing, duplicate topbar, hidden raster hitbox, or one-off pixel band-aid, stop. Poll the existing route/component first and reuse or extend it.

## When to Use

Use this skill when Max asks to:

- fix or review SoundVista designs
- apply new Figma/design improvements
- make UI coherent across sign-in, lobby, vault, profile, player, dashboard, upload, notifications, or Vista AI
- “learn” the current SoundVista design direction from git diffs
- make a change in one shot without breaking component reuse
- create/patch skills after a SoundVista design workflow correction
- use SoundVista as the visual language for a non-SoundVista prototype, wireframe, mission-control surface, or client-style artifact

Do not use this as a substitute for strict parity capture when Max specifically asks for measured Figma parity. Load `soundvista-project` and run the parity workflow for that.

When SoundVista is used as a design reference outside the SoundVista repo, still inspect the live SoundVista tokens/assets first. Reuse the vocabulary — dark green shell, glass panels, green glow, Neue Regrade, route-level shell variables, real controls over decorative art — instead of inventing a generic dashboard skin.

## Mandatory First Move: Poll the Current Changes

Before editing UI, run:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista
git status --short --branch
git diff --name-status
git diff --stat
```

Then inspect the relevant changed files before assuming old behavior. At minimum, check:

```bash
git diff -- src/layouts/AppShell.scss src/components/Header/header.scss src/components/Navbar/navbar.scss
git diff -- src/assets/styles/_tokens.scss src/assets/styles/variable.scss
```

For the active screen, inspect both React and SCSS plus tests:

```bash
git diff -- src/pages/<Page>.js src/pages/<Page>.scss src/pages/<Page>.test.js
git diff -- src/components/<Component>/<Component>.js src/components/<Component>/<component>.scss src/components/<Component>/<Component>.test.js
```

If there are many uncommitted changes, treat them as Max's current design work. Do not overwrite or revert them unless the user explicitly asks. Make a small, targeted patch on top.

## Current Design Direction Learned From the May 2026 Diff

The active SoundVista design direction favors shared primitives and route-level configuration:

Session reference for using SoundVista language in Mission Control/Hermes harness wireframes: `references/mission-control-harness-wireframe-2026-05-05.md`.

1. Shared shell geometry lives in CSS custom properties.

   `AppShell.scss` sets variables like:

   - `--sv-shell-edge-offset`
   - `--sv-shell-top-offset`
   - `--sv-shell-topbar-width`
   - `--sv-shell-topbar-height`
   - `--sv-shell-navbar-height`
   - `--sv-shell-dock-top`
   - `--sv-shell-dock-bottom`
   - `--sv-shell-vista-top`
   - `--sv-shell-vista-bottom`
   - `--sv-shell-vista-right`

   Header, Navbar, and Vista pill consume these variables. Do not hardcode separate fixed positions inside each component unless the route itself sets a variable override.

2. Shared glass styling is tokenized.

   `AppShell.scss` defines:

   - `--sv-shared-glass-radius`
   - `--sv-shared-glass-fill`
   - `--sv-shared-glass-stroke`
   - `--sv-shared-glass-shadow`
   - `--sv-shared-glass-blur`

   Header/Nav should consume these. Avoid copy/pasting new glass gradients into every component.

3. Typography is strict Neue Regrade.

   `_tokens.scss` points both display and body at Neue Regrade. Component-level `Inter`, `Avenir`, `Helvetica`, `system-ui`, or browser-default button/span leakage is suspect. Fix inheritance locally where global rules override nested spans/buttons.

4. Route variants configure shared chrome.

   Routes like player/mobile/profile/vault should set shell variables or route classes (`app-shell--profile`, `player-page`) rather than drawing duplicate topbars/navbars/pills.

5. Figma assets can be decorative art, not fake controls.

   Vault view toggle is the pattern: SVG art represents the visual state, transparent semantic buttons/hitboxes own behavior and accessibility. Do not draw replacement glyphs with CSS when a Figma asset exists.

6. Data-backed UI beats decorative UI.

   Vista AI and lobby/profile cards should reuse `contentCatalog`, profile presets, auth role helpers, and existing navigation/player handoffs. Do not create decorative-only cards that look clickable but are disconnected from product state.

7. Tests should lock design anchors and behavior.

   New Playwright examples (`e2e/shell-anchors.spec.js`, `e2e/vista-ai.spec.js`) assert bounding boxes, absence of unwanted backdrop, scroll containment, and shared shell positions across routes. Use tests like this for reuse-critical design changes.

Detailed poll snapshot: `references/current-diff-poll-2026-05-04.md`.

## HTML Design Doc Default

When Max asks to review SoundVista design direction, produce a self-contained `.html` artifact by default, not another long `.md` file. Use the `html-effectiveness` pattern: a sticky-nav design system sheet with token swatches, route/component contact sheets, priority matrices, inline mockups, risk tables, and copyable source references. Keep markdown only as a pointer when repo discoverability needs it.

Recommended SoundVista doc shape:

- `docs/soundvista-design-system-operating-manual.html` for current-state design docs. Prefer this over the older `docs/soundvista-design-system-current.html` shape when rebuilding or updating.
- Above-the-fold verdict: what is working, what is brittle, and the next design system move.
- Evidence strip: docs/source files read, current git diff, screenshots used, parity numbers and caveats.
- Tokens: green/dark palette, Neue Regrade type scale, radius/glass/shadow values, shell variables.
- Components: Header/topbar, Navbar/Vista pill, Lobby, Player, Content cards, Notifications, Vault/Profile/Dashboard/Upload.
- Route matrix: route, current source files, Figma/parity state, design-system owner, next exact fix.
- Screenshot/contact sheet from `docs/handout/screenshots/` or fresh captures when available.
- At least two meaningful inline SVGs: one ownership/system map and one workflow/state/verification diagram. SVG is required for dense design docs unless there is truly no flow to show.
- Interaction/export: tabs, filters, sliders, route picker, or copyable prompt/task output so Max can turn review choices into the next agent instruction.
- Non-negotiables: no duplicate chrome, no decorative-only cards, no fake overlays, no markdown wall when visual density matters.
- Verification strip: HTML parse result, browser console check, responsive desktop/tablet/mobile checks, and at least one representative interaction test.

## One-Shot Design Workflow

1. Poll the diff.

   Know what Max changed before editing. The local diff is source context.

2. Classify the requested change.

   - Shell/chrome: AppShell variables, Header, Navbar, Vista pill
   - Typography: tokens + component inheritance
   - Asset-backed control: use Figma asset art + semantic hitboxes
   - Route content: page React + page SCSS + existing data/catalog
   - Interaction: existing state/route/menu first, new state only if missing

3. Find the owner component.

   Search for route wiring and component ownership:

   ```bash
   rg "<route|class|label|copy>" src/App.js src/layouts src/pages src/components
   ```

   If a menu/control already exists but the trigger bypasses it, wire the trigger to existing state. Do not add a second visual surface.

4. Reuse the shared primitive.

   - For topbar/nav/Vista position: set route-level CSS variables.
   - For glass: consume `--sv-shared-glass-*`.
   - For font: use `$neue` / `$sv-font-*`, then force child spans/buttons to inherit if needed.
   - For icons/art: use existing icons/assets; keep hitboxes semantic.
   - For cards/content: use `contentCatalog`, profile presets, or existing fixtures.

5. Patch the smallest owner.

   Avoid broad global changes unless the bug is truly token-level. If you touch global styles, run a runtime computed-style check on representative routes.

6. Add or update tests that encode the system rule.

   Examples:

   - shell anchors match across routes
   - no duplicate backdrop/overlay exists
   - profile menu opens from the actual topbar trigger
   - asset-backed view toggle has correct `aria-pressed`
   - footer spans/buttons inherit the local auth typography scale

7. Verify visually and mechanically.

   Run targeted tests, build, and browser probes. For visual fixes, inspect DOM computed styles/bounding boxes rather than eyeballing only.

## Reuse Rules By Area

### Shared Shell / Chrome

Do:

- set shell variables on `AppShell` or route root
- let `.topbar`, `.navbar`, `.vista-pill`, and `.header-back` consume them
- keep one functional instance of each chrome element
- add Playwright bounding-box coverage when anchor parity matters

Do not:

- add another topbar/navbar/pill overlay
- hide the real control under a raster duplicate
- put route-specific fixed coordinates inside Header/Nav unless they are variable-driven

### Typography

Do:

- normalize token layer first
- keep visible UI in Neue Regrade
- set child spans/buttons to inherit when global bare-element rules leak through
- verify computed `fontFamily`, `fontSize`, and `lineHeight` in browser

Do not:

- trust parent visual inspection only
- leave browser default button fonts
- introduce fallback stacks if Max asked for strict Neue Regrade

### Figma Assets and Controls

Do:

- use Figma exports as decorative visual art when needed
- put accessible transparent buttons over the correct segments
- test active state and `aria-pressed`

Do not:

- recreate asset icons with CSS glyphs
- stack duplicate functional and decorative controls
- use an asset to bypass broken real state

### Route Pages

Do:

- preserve route-level classes and variants
- reuse existing content fixtures/catalogs
- make visible cards/actions actually clickable if they look interactive
- check mobile and desktop separately; player/mobile may set different shell anchors

Do not:

- create decorative-only profile/lobby/vault cards
- hardcode creator/consumer assumptions without checking `authRoles`
- make mobile fixes by shrinking desktop layouts blindly

## Verification Commands

For most small design-system patches:

```bash
CI=true npm test -- --runTestsByPath <target-test-files> --watchAll=false
CI=false npm run build
```

For shared shell/chrome changes:

```bash
npx playwright test e2e/shell-anchors.spec.js --project="Desktop Chrome"
npx playwright test e2e/shell-anchors.spec.js --project="Mobile"
```

For Vista AI / overlay work:

```bash
npx playwright test e2e/vista-ai.spec.js --project="Desktop Chrome"
```

For auth typography or inherited font fixes, use a Playwright probe to compare computed styles on `/signin` and `/signup`:

- prompt span
- adjacent CTA button
- privacy copy
- social buttons

For strict Figma parity, defer to the parity capture workflow in `soundvista-project`.

## Common Pitfalls

1. Solving a design issue by adding new chrome instead of finding the owner component. This creates duplicate UI and Max hates it for good reason.

2. Treating Figma parity as pure pixel pushing. First match structure and component ownership, then tune geometry.

3. Editing Header/Nav directly for a route-specific anchor. Prefer route-level CSS variables.

4. Creating visual cards that are not product-real. If it looks interactive, it should use existing catalog/player/navigation behavior.

5. Forgetting tests after a visual cleanup. The design will drift again unless anchor/behavior expectations are encoded.

6. Reverting Max's in-progress design diff while trying to “clean up”. Poll changes and patch only the requested surface.

7. Overgeneralizing from one viewport. SoundVista often has deliberate desktop and mobile anchors; verify both when shell/chrome changes.

## Verification Checklist

- [ ] Current git diff/status inspected before editing.
- [ ] Owner component/route identified.
- [ ] Existing component/state reused before adding new UI.
- [ ] Shared tokens/CSS variables used where applicable.
- [ ] No duplicate overlay/chrome introduced.
- [ ] Visible interactive UI is wired to real behavior.
- [ ] Tests updated or added for reuse-critical behavior.
- [ ] Targeted tests passed.
- [ ] Build passed for code changes.
- [ ] Browser/computed-style/bounding-box probe run for visual claims.
