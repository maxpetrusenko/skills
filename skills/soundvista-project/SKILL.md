---
name: soundvista-project
description: "SoundVista client project runbook: inspect repo, Figma parity docs, WhatsApp context, Linear, and draft grounded Adrian/status replies."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [soundvista, client-project, figma-parity, whatsapp, linear, react]
    related_skills: [soundvista-design-system-oneshot, whatsapp-customer-drafts, gstack-design-review, github-code-review]
---

# SoundVista Project Runbook

## Trigger

Use when Max asks about SoundVista, Adrian Romero, SV design parity, Milestone 1, Figma/front-end sync, or client-facing WhatsApp replies about SoundVista progress.

For hands-on UI/design work after Max's current redesign improvements, also load `soundvista-design-system-oneshot` before editing. That workflow starts by polling the local git diff and learning reusable component direction, then patches shared tokens/components/routes instead of adding one-off visual chrome.

## Key paths

- App repo: `/Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista`
- Design/export root: `/Users/maxpetrusenko/Desktop/Projects/SoundVista/desings`
- SOW: `docs/SOW_v4_scope_freeze.md`
- Parity docs: `docs/parity/LEDGER.md`, `docs/parity/FIGMA_SOURCES.md`, `docs/parity/DECISIONS.md`
- Historical handoff: `thoughts/shared/handoffs/general/2026-04-13_23-46-43_figma-parity-frontend-pass.md`
- Handout proof: `docs/handout/screenshot-index.md`, `docs/handout/walkthrough-notes.md`

## Linear

- Linear project: SoundVista
- Project ID: `f01bc775-ec89-493a-a9c4-14ff22ac147c`
- Team: `MAX` / `d69e4877-6b4c-4c59-a00b-4c1accdacaaf`
- Known issues:
  - `MAX-98`: SoundVista search page visual alignment
  - `MAX-99`: SoundVista bottom nav player spacing
  - `MAX-101`: SoundVista Milestone 1 Figma parity cleanup + client response

Read/query with Max's Linear key from Doppler `api_keys/dev`. Do not expose the key.

## WhatsApp safety

Use `whatsapp-customer-drafts` first. Draft only. Never send with `wacli send`.

Useful read-only commands:

```bash
wacli chats list --query "Adrian Romero" --limit 20 --json
wacli messages list --chat "<jid>" --limit 50 --json
wacli messages search "SoundVista" --chat "<jid>" --limit 50 --json
```

Known chat from prior inspection:

- Group: `Adrian Romero`, JID `120363407420566600@g.us`
- Adrian DM also exists, but project accountability usually happens in the group.

## Milestone 1 / pilot scope facts

Important correction from Max: do not equate `Milestone 1` with `Month 1` unless the client explicitly does. SoundVista has a broader 6-month / August-oriented V1/MVP delivery path. The current 35-40 hour work is best described as the `pilot/front-end pass` or `current pilot pass`, not the entire Milestone 1.

From `docs/SOW_v4_scope_freeze.md`:

- Payment structure: $12,000 over 6 months; if started in March, a March-August V1/MVP timeline is plausible.
- Pilot/current pass framing: around 35 hours already spent against a roughly 40-hour initial front-end/core-platform pass.
- Current pass goal: stabilize existing 3D lobby and complete the UI foundation with navigation, content cards, and playback using mock data.
- Includes: React cleanup/optimization, responsive pass for lobby/cards/player, content cards + playback UI, basic navigation/routing for 3D lobby + 2-3 rooms/placeholders.
- Acceptance/proof for the current pass: staging URL, 3D lobby + navigation between 3+ routes/rooms, mock-data content cards, reliable player, desktop/tablet/mobile screenshots, short walkthrough demo.
- Excludes from this current pass: auth/accounts, database/real data, creator uploads/content management, search/AI, notifications, analytics, Web3, comments/followers/likes beyond basic UI states.

Client-facing shorthand:
- `Milestone 1`: the first major delivery checkpoint for the V1/MVP frontend experience/design system alignment, not necessarily one calendar month.
- `Pilot`: the initial bounded 35-40h working pass used to prove pace, workflow, scope, and front-end foundation before the remaining months of V1/MVP work.

## Current parity facts to verify/update each time

Do not claim full parity without fresh evidence. Current prior baseline:

- Upload was the closest measured route: ~95 score / 4.7786% diff, still above strict 2% threshold.
- Lobby had a measured 38.9104% diff and was the biggest Month 1 visual gap.
- Player needed target node/fixture confirmation and right-rail/bottom-overlay polish.
- Search/settings lacked canonical route-complete Figma nodes in parity docs.
- Notifications target IDs drifted.
- Vault/profile captures previously had Figma/API/auth blockers.

May 2026 continuation facts:
- Fresh recapture after context recovery:
  - Desktop lobby `/lobby` default: `test-results/parity/2026-05-02T02-32-32-744Z`, diff `37.9191%`, failed 2% threshold.
  - Mobile lobby `/lobby` mobile-default: `test-results/parity/2026-05-02T02-32-44-205Z`, diff `15.5055%`, failed 2% threshold and regressed from best-known `14.8918%`.
- The three user-provided mobile screenshots from 2026-05-01 6:03-6:04 PM were not all lobby targets:
  - `6.03.52 PM`: `/dashboard?item=shadow-portrait`, mobile dashboard detail.
  - `6.04.04 PM`: `/dashboard`, mobile dashboard overview.
  - `6.04.08 PM`: `/upload`, mobile upload form.
- Real Linear phase tickets created:
  - `MAX-102` mobile dashboard parity overview/detail.
  - `MAX-103` mobile upload parity responsive form.
  - `MAX-104` lobby desktop/mobile measured regression recovery.
- 2026-05-02 dashboard/upload continuation:
  - `MAX-102` and `MAX-103` were moved to In Progress and commented with implementation evidence.
  - Mobile dashboard overview should not default-open the overflow menu.
  - Mobile dashboard detail should overlay category/title on the hero image.
  - Mobile upload action tray should be viewport-fixed above bottom nav; if fixed placement is wrong, check for a `backdrop-filter` ancestor first.
  - Desktop upload still failed strict parity at `11.8845%` diff in `test-results/parity/2026-05-02T02-55-01-075Z`; desktop dashboard Figma export for node `9997:21473` failed.
- Later desktop upload recapture stayed at `11.8845%` in `test-results/parity/2026-05-02T03-33-27-228Z` after reverting a worse vision-guided structural experiment.
- Desktop lobby measured `37.4455%` in `test-results/parity/2026-05-02T03-35-49-883Z` after deterministic-card/ambient dimming, a small improvement over the immediate `38.0321%` run but still far above strict parity. Treat the earlier `23.8194%` lobby result as anomalous until reproduced cleanly because related report evidence had zero-sized DOM measurements.
- Later desktop lobby geometry/chrome work reached verified `17.666%` in `test-results/parity/2026-05-02T07-13-56-490Z/lobby-default-desktop` after moving/shrinking the DAN CURRY card and shifting SV PODCAST inward. A zero-sized-DOM rerun again produced anomalous `23.8194%`; ignore those unless a nonzero DOM report reproduces them.
- Later desktop lobby recovery improved the verified lane to `17.9144%` in `test-results/parity/2026-05-02T06-45-02-937Z/lobby-default-desktop` after deterministic scene/card tuning plus raster-backed topbar/navbar/Ask Vista chrome. Still fails strict 2%; remaining work should focus on left/right card-background clusters rather than only topbar/dock micro-tuning.

Re-check these before client-facing claims.

## Lobby parity implementation lesson

When `/lobby` default desktop is the active parity lane, do not try to chase Figma parity by tuning the rotating Three.js sphere alone. The canonical target behaves like a composed desktop screenshot with deterministic foreground cards, not a natural output of the live Three scene. The effective sequence is:

1. Keep the Three canvas as ambient/depth background.
2. Add a deterministic Figma lobby layer above it. Desktop can keep the Three canvas behind it; mobile may need to replace the live scene entirely with the deterministic layer.
3. Place the three target foreground cards first: `DAN CURRY`, `ALEX DONOVAN`, `SV PODCAST` with target copy/badges/CTAs on desktop and mostly visual/silent cards on mobile if the target has no readable text.
4. Then tune background haze/blurred cards, header fixture identity, dock order/state, and Ask Vista pill.
5. For Navbar lobby behavior, prefer the explicit `isLobby` prop from `AppShell` over pathname-only checks. Unit tests mock `/lobby` as the default route without passing `isLobby`; pathname-only lobby collapse breaks existing Navbar expectations.
6. Verify compile immediately after partial patches; an unfinished import such as a lobby avatar fixture can break build if not wired or removed.
7. Run `npm run parity:capture:lobby` for desktop or `npm run parity:capture -- --route /lobby --state mobile-default --viewport mobile` for mobile after visual patches and inspect the generated `target.png`, `current.png`, `diff.png`, and per-case `report.json`. The run root has `summary.json`, not `report.json`. If vision tools are flaky, use `pngjs`/`pixelmatch` from the repo or ImageMagick contact sheets; do not assume Pillow is installed. Prefer project-local `pngjs`/`pixelmatch` scratch scripts for regional before/after diffs.
8. For desktop lobby header/nav parity, first lock deterministic chrome before card micro-tuning: lobby topbar around `top: 75px`, `right: 104px`, `width: 216px`, `height: 52px`; fixture identity `Alex R`; standard `soundVistaWordmark` around `top: 75px`, `left: 104px`, `width: 100px`; and force lobby navbar to consumer role even when the dev-auth user has creator access, otherwise the extra creator/upload item expands the dock.
9. For small CSS tuning, use quick Playwright style-injection sweeps against the generated target, but only keep candidates that reduce the real `pixelmatch`/parity score. This worked well for mobile topbar geometry, green wash opacity, glow blur, and desktop lobby foreground-card geometry. Treat scratch/style-injection results as directional only; confirm with `npm run parity:capture ...` before keeping changes because scratch sweeps have produced anomalous unreproducible `23.8194%` desktop lobby readings.
10. If a long-lived CRA dev-server background process reports mixed `Compiled successfully` / `Failed to compile` notifications, treat the watch output as a historical stream until proven current. Poll/log the process, verify with `npm run build` and an HTTP probe, then kill/restart the noisy process without a broad success watch pattern if notifications keep spamming. If the process is live and says `Compiled successfully` but `curl -I --max-time 10 http://127.0.0.1:<port>/lobby` hangs, treat it as a wedged dev server: kill the Hermes background process, restart cleanly, and verify both `lsof` listener and HTTP `200`. See `references/dev-server-watch-noise-2026-05-02.md` and `references/dev-server-watch-alerts-2026-05-02.md`.
11. For desktop lobby chrome, deterministic/raster-backed Figma assets can beat endless live CSS/Three tuning. A verified continuation improved desktop lobby to `17.9144%` by using Figma-like raster topbar/navbar/Ask Vista chrome while preserving invisible hitboxes. Keep scratch Playwright style-injection sweeps as directional only; a `~17.13%` dock candidate did not reproduce cleanly in the real capture. See `references/lobby-desktop-raster-chrome-2026-05-02.md`.
12. Once a deterministic Figma lobby layer exists, make it product-real instead of decorative-only: feed it from `contentCatalog`, use deterministic featured IDs plus repeated ambient catalog items, make desktop cards accessible clickable buttons, and reuse the normal `CardDetail` + Step Inside handoff. Do **not** add invented lobby control chrome such as `lobby-page__rotation-controls` unless it exists in the product/design source; Max explicitly called this out as unwanted. If rotation needs behavior tuning, keep it internal/functional by feeding shared state into OrbitControls/TrackballControls rather than adding visible controls. In `Rotatingsphere`, guard scroll-driven auto-rotation pausing with a previous-offset ref so initial render does not immediately disable rotation. See `references/lobby-design-alignment-interactions-2026-05-02.md` and `references/lobby-hardcoded-chrome-correction-2026-05-02.md`.

Mobile-first parity sequence:

1. Compare the mobile target structure before tuning styles. If the app has invented hero text, stacked cards, or extra chrome that is absent from Figma, remove/restructure it first even if the immediate pixel diff remains high.
2. Reuse deterministic Figma-layer DOM where possible, then layer mobile-specific SCSS for background hue/glow, ambient-card opacity/blur, foreground-card position, watermark, topbar, dock, and Ask Vista.
3. If the Figma target export includes an iPhone/device-frame crop, model that frame explicitly before micro-tuning inner cards; adding an inset rounded phone-screen composition can move the diff more than dozens of card tweaks.
4. Update tests to encode Figma intent, not stale app behavior. For this lobby pass, mobile tests should assert the spatial lobby landmarks and absence of the old `Lobby card stack`/hero copy.
5. If mobile card clicks start the intro/handoff directly, assert navigation after timeline completion; `CardDetail` is desktop preview behavior and should not be required on mobile.

Pitfalls:
- A context/tool-limit stop can leave partial code in place. On continuation, start with `git diff` and targeted `npm test`/`npm run build` before assuming the prior pass was complete.
- Small CSS nudges may barely move the diff if broad background/topbar/dock/Ask Vista raster still differs. If strict `<2%` parity is required, consider intentionally static/raster-like composition rather than endlessly tuning live scene layers.
- Treat parity as an A/B metric, not visual vibes. Browser/vision can correctly describe a target but still suggest a structurally worse implementation; always run `npm run parity:capture ...` after an experiment and immediately revert if the diff rises. In the May 2026 mobile lobby pass, replacing the mobile nav/Ask Vista cluster with an improvised player looked plausible from the crop but worsened diff from 20.9344% to 21.2174%+. In the May 2026 desktop upload pass, adding plausible `Upload Content`/checkbox/helper-copy/preview-name structure worsened desktop upload from `11.8845%` to `17.7084%` and was reverted.
- The parity report may cite a node ID that is not directly present in the local Figma JSON export; use the generated target image as the ground truth when IDs drift.
- When vision tools fail during Figma parity work, parse the local Figma `node.json` directly and subtract the root `absoluteBoundingBox` from child bounds to recover target-relative geometry. For mobile lobby selected state, node `10793:23429` is phone-framed, with inner screen around `18.2/15.3/411.6/892.2`, topbar around `174/84/204/52.2`, bottom nav around `67/810/300/48`, and sparse selected text (`Alex`, `Collectible`, `No Matter What`, `Jax Dope`).
- Do not replace the mobile lobby bottom nav with a player-style dock just because the lower overlay looks close by eye. In the 2026-05-01 continuation, that structural experiment worsened total mobile diff from about `21.45%` to about `21.97%` and made the dock region worse. Preserve the better measured mobile-nav baseline unless fresh target evidence says otherwise.
- For the 2026-05-01 mobile lobby target, darker/softer deterministic cards measured better than visually brighter cards. A successful pass reduced diff from `17.9931%` to `16.8533%` by setting mobile ambient cards to `opacity: 0.16`, `blur(1.6px)`, `saturate(0.62)`, `brightness(0.42)`, and featured cards to `opacity: 0.20`, `brightness(0.40)`. Topbar shrink/move and brighter overlay experiments worsened the metric and were reverted.
- For risky structural UI experiments, compute before/after regional diffs. If the total or target region worsens, revert immediately before moving on; do not stack more CSS tuning on top of a worse structure.
- For desktop lobby parity, broad background/green-spotlight changes are high-risk: a stronger top-center haze looked closer by eye on 2026-05-02 but worsened total diff from about `37.93%` to `38.05%` and was reverted. Prefer foreground card-bound tuning or exact Figma-bound extraction before more random haze work.
- For desktop lobby foreground-card tuning, left/right card geometry is a proven lever: moving/shrinking DAN CURRY and SV PODCAST reduced real parity from `29.5531%` to `27.623%` in `test-results/parity/2026-05-02T05-26-35-840Z`. Keep the last verified geometry around DAN `top: 210px; width: 225px` and PODCAST `top: 245px; width: 185px` unless a fresh real parity run proves better. A later DAN `205px/215px` scratch candidate was not final-verified before tool cutoff.
- For desktop lobby after raster chrome, the largest remaining mismatch may be broad card/background clusters rather than chrome. In the verified `17.9144%` run, grid diff highlighted left-bottom and right-card regions as dominant; prioritize regional scoring on those areas before more topbar/dock tweaks.
- Adding missing desktop ambient-card positions can improve perceived scene completeness but may be metric-flat; do not mistake extra visible cards for proven parity progress without checking `report.json`.
- For SoundVista typography parity, explicitly set `$neue, sans-serif` on page-specific interactive wrappers and visible text spans, especially buttons/dropzones. Browser button defaults can leak through even when the page root sets `$neue`. Global bare-element rules such as `p, span` can also override component typography inside nested spans; when a local wrapper declares a smaller size, make child spans/buttons inherit it explicitly before changing global styles. On `/signin` and `/signup`, always check the last footer line as a pair: the plain prompt span (`Don't have an account?` / `Already have an account?`) and the adjacent CTA button (`Sign up` / `Log in`) should both inherit the auth body/support-copy scale, not a fixed or global span size. In the current implementation that means desktop computes to `14px / 17.5px`, while mobile follows the same clamp as privacy copy (about `13.268px / 16.585px` at 390px wide). Do not trust visual inspection of the parent alone. For icon-only fixed header buttons, include both `align-items: center` and `justify-content: center`, use `box-sizing: border-box`, and verify with DOM rect centers instead of eyeballing. For strict Neue Regrade requirement audits, normalize the token layer first (`$sv-font-body: $sv-font-display`), remove `Inter`/Avenir/Helvetica/monospace/system font fallbacks from visible code, and verify computed browser `fontFamily` groups on served build routes. See `references/soundvista-neue-regrade-typography-audit-2026-05-02.md` and `references/auth-footer-typography-global-span-2026-05-04.md`.
- When a continuation resumes after context compression, first locate the latest `test-results/parity/<timestamp>/summary.json` plus the per-case `report.json`, then run one fresh parity capture before tuning. Also compute the best local prior run per case and compare fresh results against that best. Passing tests/build only proves stability; if fresh parity regresses against the best local run, stop and isolate/revert the regression before stacking more CSS changes.
- Playwright/browser runtime probes can mislead on `/lobby`: `waitUntil: 'networkidle'` may hang because of Three/WebGL/canvas activity, and headless probes can report zero-sized lobby metrics even when the parity script captures and the live browser DOM renders. Prefer `domcontentloaded` + explicit selectors for runtime checks, and treat the parity script screenshots/report as the parity source of truth.
- For design-alignment continuations, tests/build are necessary but not sufficient. After wiring interactive parity layers or overlay controls, still verify `/lobby` and `/vault` in a browser because z-index, hidden raster hitboxes, notification/profile menus, and vault view controls can pass Jest while being unclickable or visually buried.
- When a deterministic parity layer replaces hardcoded lobby visuals, avoid a split-brain model where visible cards are decorative and invisible Three cards are the only selectable content. The visible foreground/background content must be the selectable content, sourced from the same catalog as the rest of the app.
- Max strongly dislikes hardcoded UI overlays, duplicate chrome, and visual band-aids in SoundVista. If a topbar/navbar appears duplicated or clipped, trace the functional route/component/CSS source instead of stacking another overlay. Remove hardcoded raster chrome such as background-image topbars or hidden-child hitboxes unless there is a confirmed parity-only reason and the functional control remains accessible. For lobby/player/header work, split route variants (`topbar--lobby`, `topbar--player`, shared compact styles) rather than reusing a lobby class as a generic hardcoded overlay.
- For LCM/lobby content manager complaints, first verify that an actual route/component/menu item is wired in `App.js`, creator navigation, and dashboard/menu code. Do not add a fake floating creator-tools button on the lobby as a shortcut. If LCM is missing, wire the existing real manager surface into routing/navigation or report that no implementation exists under the searched names.
- For Vault view controls, do not draw replacement icons with CSS or stack duplicate visual chrome over functional buttons. Use the Figma SVG assets as decorative art and keep transparent semantic buttons/hitboxes over the two Figma segments. If only one active-state SVG exists, create the paired state by editing the SVG paths/fills to mirror the Figma active/inactive segments, then test both state asset selection and `aria-pressed`. See `references/vault-view-toggle-figma-asset-2026-05-02.md`.
- For Header/topbar popup interactions, first check whether the real state/menu is already implemented but bypassed by a wrong trigger before adding or moving chrome. The 2026-05-04 profile bug was exactly this: `menuOpen` and the Figma-style popup existed, but the profile trigger directly navigated to `/profile`. Wire the trigger to toggle the existing popup, keep navigation on the menu item, close competing overlays when opening another, and verify with role-based tests plus browser interaction. Use `localhost` for dev-auth bypass, not `127.0.0.1`. See `references/header-profile-menu-popup-2026-05-04.md`.
- Hermes background-process watch alerts can arrive as stale backlog after a noisy `npm start` watcher is killed. If repeated alerts reference the same old `proc_*` ID, verify once with `process list`, the old PID via `ps`, and `/lobby` via `curl`; then ignore further identical stale alerts instead of repeatedly re-debugging. If the dev server still needs to be live, restart it cleanly without the broad `Compiled successfully` watch pattern.
- For mobile lobby parity, the top/topbar region can dominate the diff even after broad background improvements. In the 2026-05-01 measured continuation, a subtle mobile-layer green wash plus topbar geometry/background tuning reduced diff from `18.8058%` to `17.9931%`; treat these as measured baselines, not arbitrary style taste.

Session detail: see `references/lobby-parity-2026-05-01.md` for the desktop May 2026 lobby parity pass, `references/lobby-mobile-first-parity-2026-05-01.md` for the mobile-first continuation and verification results, `references/lobby-mobile-dock-regression-2026-05-01.md` for the failed mobile dock/player experiment to avoid repeating, `references/lobby-mobile-measured-tuning-2026-05-01.md` for the later measured mobile tuning pass using regional diffs and Playwright/pixelmatch CSS sweeps, `references/lobby-mobile-chrome-sweep-2026-05-02.md` for the follow-up mobile topbar/dock/Ask Vista regression recovery sweep, `references/lobby-desktop-header-nav-parity-2026-05-02.md` for the desktop header/nav/ambient-card pass and failed broad-haze experiment, `references/mobile-dashboard-upload-parity-2026-05-02.md` for the user-screenshot-driven mobile dashboard/upload pass, `references/desktop-upload-lobby-parity-2026-05-02.md` for the desktop upload structural-regression lesson plus latest desktop lobby measurement, `references/lobby-measured-recovery-2026-05-02.md` for the late verified desktop/mobile recovery pass with gbrain writeback, `references/lobby-desktop-card-geometry-sweep-2026-05-02.md` for the desktop foreground-card geometry sweep and scratch-vs-real parity caveat, `references/lobby-desktop-geometry-continuation-2026-05-02.md` for the verified `17.666%` continuation and rejected scratch candidates, `references/lobby-design-alignment-interactions-2026-05-02.md` for making the deterministic lobby layer catalog-backed/clickable and avoiding invented rotation controls, `references/lobby-hardcoded-chrome-correction-2026-05-02.md` for Max's correction against hardcoded/duplicate overlay chrome and the LCM verification path, `references/vault-view-toggle-figma-asset-2026-05-02.md` for the Vault asset-backed full/grid view toggle and CSS-glyph removal, `references/lobby-mobile-selected-state-continuation-2026-05-02.md` for the `10793:23429` selected-mobile Figma geometry and vision-fallback approach, `references/upload-header-typography-fix-2026-05-02.md` for the upload header-back centering and Neue Regrade dropzone typography correction, `references/auth-footer-typography-global-span-2026-05-04.md` for the sign-in/sign-up footer global-span override fix, and `references/dev-server-watch-alerts-2026-05-02.md` for handling stale CRA/Hermes watch-pattern compile alerts.

## Typography requirement: Neue Regrade

When Max asks for typography parity or says the requirement is Neue Regrade, treat it as a repo-wide functional audit, not a local visual tweak.

1. Normalize shared tokens first: `$sv-font-display` and `$sv-font-body` should both resolve to Neue Regrade via the shared token path. Do not leave `Inter` as the body token.
2. Ensure `@font-face` coverage matches used styles/weights, including italic weights if the UI uses italic text.
3. Replace component-level hardcoded families with `$neue` / `$sv-font-*` tokens. Common offenders are social buttons/comments, empty states, wallet addresses, modal/global CSS, and memory/collect controls.
4. Remove visible fallback stacks that violate a strict audit (`Avenir`, `Helvetica`, browser monospace code fonts, `system-ui`). If a fallback is retained for resilience, make sure Max asked for that tradeoff; otherwise keep the implementation clean and requirement-literal.
5. Verify both statically and at runtime: scan source declarations, run `npm run build`, then serve the build and inspect computed `fontFamily` groups in the browser for visible elements.

Session detail: see `references/soundvista-neue-regrade-typography-audit-2026-05-02.md` for the exact source/runtime audit scripts and offenders from the first pass.

## Ticket audit workflow: Linear + Notion + repo reality

When Max asks what SoundVista tickets are open/fixed/left, audit all three sources and classify by proof, not tracker status alone. Do not create throwaway audit code in the repo for this class of task; use existing CLIs/scripts/tests/browser tools, shell one-liners, or `/tmp` only if a temporary probe is unavoidable and delete it before finishing.

1. Pull Linear from two lanes, not only the original `SoundVista` project. Some real active tickets live under `Sound Vista Frontend Figma Tracker` and will be missed by project-id-only queries. Query both:
   - Project-scoped: project ID `f01bc775-ec89-493a-a9c4-14ff22ac147c`.
   - Title-scoped: titles containing `SoundVista` OR `Sound Vista`, then filter non-completed/non-canceled states.
2. Pull Notion `SoundVista Tasks` data source via MCP/API and filter `Status != Done`. Known data source ID from live search: `34d272b5-6797-801f-a39f-000bf445c730`. Ignore the placeholder row named only `Max` if it appears.
3. Reconcile mismatches explicitly. Example: a Notion row may say Done while Linear says Todo; report it as tracker mismatch/stale unless code+browser evidence proves closure.
4. Inspect local repo evidence before saying fixed:
   - `git status --short --branch` and `git diff --stat` to see uncommitted work by other agents.
   - Search for ticket-specific primitives/components/tests.
   - Run `npx react-doctor --full --json --offline --fail-on none` and use the score/errors/warnings as the React-health gate when Max asks for React Doctor/Doctor validation.
   - Run targeted unit tests for affected routes/components when needed.
   - Run `CI=true npm run build` when code correctness is in question or before claiming a broad implementation pass is safe.
   - For visual/UI tickets, browser/E2E/parity evidence is useful, but Max's explicit visual acceptance can be the closure signal. Do not overrule "UI seems fine to me" with stale/strict test selector failures; classify those as test debt or review notes unless they reveal a real visible/product issue.
5. For authenticated browser checks, use the SoundVista env sources instead of guessing credentials: `.env.local` / `.env` or Doppler `api_keys/dev`, with `TEST_USER_EMAIL`, `TEST_CREATOR_EMAIL`, `TEST_USER_PASSWORD`, `TEST_CREATOR_PASSWORD`, or `PW`. Prefer existing helpers such as `e2e/helpers/auth.js`.
6. Classify each ticket with one of: `done candidate`, `done after Max visual acceptance`, `in review / Omar review`, `partial`, `not started`, `tracker mismatch/stale`, `meta/parent`.
7. Updating trackers:
   - If Max says items should be Done or Omar-review and React Doctor passes, move accepted tickets to Linear `Done` and remaining product/design-review tickets to Linear `In Review`.
   - Check whether Omar exists as a Linear/Notion user before assigning. If not, use `In Review` plus comments rather than inventing an assignee.
   - Notion integrations may be able to read/comment but not patch page properties. If property PATCH returns 403 `restricted_resource`, add clear page comments with the Linear update and permission limitation instead of looping on the same failed update.
8. For final reporting, keep it dense: React Doctor result, tracker updates made, any permissions limits, and the remaining Omar-review list.

Useful API snippets:

```bash
# Linear title-wide SoundVista audit; key comes from Doppler.
doppler run --project api_keys --config dev -- python3 - <<'PY'
import os, json, urllib.request
key=os.environ['LINEAR_API_KEY']
q='''query { issues(first: 100, filter: { or: [ { title: { containsIgnoreCase: "SoundVista" } }, { title: { containsIgnoreCase: "Sound Vista" } } ] }) { nodes { identifier title updatedAt url priority state { name type } project { name id } description } } }'''
req=urllib.request.Request('https://api.linear.app/graphql', data=json.dumps({'query':q}).encode(), headers={'Authorization':key,'Content-Type':'application/json'})
with urllib.request.urlopen(req, timeout=30) as r: data=json.load(r)
for i in sorted([x for x in data['data']['issues']['nodes'] if x['state']['type'] not in ('completed','canceled')], key=lambda x:int(x['identifier'].split('-')[1])):
    print(f"{i['identifier']}\t{i['state']['name']}\tP{i['priority']}\tproj={i['project']['name'] if i['project'] else '-'}\t{i['title']}")
PY
```

```bash
# Notion open SoundVista Tasks rows. For writes to this data source, use Doppler api_keys/dev NOTION_TOKEN_API_MCP;
# NOTION_API_KEY/HERMES_NOTION_API_KEY can read/comment but may 403 on property/schema updates.
python3 - <<'PY'
import os,json,urllib.request
key=os.environ.get('NOTION_TOKEN_API_MCP') or os.environ.get('NOTION_API_KEY')
url='https://api.notion.com/v1/data_sources/34d272b5-6797-801f-a39f-000bf445c730/query'
payload={'page_size':100,'filter':{'property':'Status','status':{'does_not_equal':'Done'}}}
req=urllib.request.Request(url, data=json.dumps(payload).encode(), headers={'Authorization':'Bearer '+key,'Notion-Version':'2025-09-03','Content-Type':'application/json'})
with urllib.request.urlopen(req, timeout=30) as r: data=json.load(r)
def text(p):
    if p['type']=='title': return ''.join(x.get('plain_text','') for x in p['title'])
    if p['type']=='rich_text': return ''.join(x.get('plain_text','') for x in p['rich_text'])
    if p['type']=='status': return (p['status'] or {}).get('name','')
    if p['type']=='select': return (p['select'] or {}).get('name','')
    if p['type']=='date': return (p['date'] or {}).get('start','') if p['date'] else ''
    return ''
for page in data['results']:
    pr=page['properties']; name=text(pr['Name'])
    if name.strip() == 'Max': continue
    print('\t'.join([text(pr['Linear ID']), name, text(pr['Status']), text(pr['Linear State']), text(pr['Priority']), text(pr['Updated'])]))
PY
```

Pitfalls:
- Do not equate `In Review` with done. For SoundVista visual tickets, `In Review` usually means code/unit evidence exists but browser/Figma visual proof is still needed.
- Do not close route/visual tickets from Jest + build alone. If Playwright/parity is red, call out the red zones and leave the ticket open or review-only.
- Do not rely on the original SoundVista Linear project alone; MAX-105..111 and MAX-134..138 may live in the `Sound Vista Frontend Figma Tracker` project.

## Stopping stale Mission Control / Hermes runs

When Max says a SoundVista project/Hermes run is stuck and asks to stop it, first distinguish a live worker from stale Mission Control state. The first 2026-07-01 stop was stale state only: no SoundVista process, cron job, launch agent, tmux session, or dev server was live, and the local SoundVista path was absent, but the Mission Control run still said `Status: active`.

Sequence:

1. Check local process/scheduler surfaces for SoundVista: Hermes background process list, `ps`, tmux, Hermes cron, launchctl, crontab, and likely dev-server ports.
2. Check Mission Control SoundVista files under `mission-control/runs/` and `mission-control/tasks/by-project/` for `Status: active` or missing top-level status.
3. If no live worker exists, do not kill/restart the global Hermes gateway. Mark the stale run/task `stopped-stale`, add a compact stop note with UTC timestamp and evidence, then refresh Mission Control dashboard state with `node scripts/refresh-dashboard --skip-remote` and verify generated state shows the stopped status.
4. If the user still sees `Ignored`, `Interrupting current task`, `Queued for the next turn`, or `Steered into current run` in Telegram `Project • SoundVista`, inspect the Matrix bridge/fleet room too. On 2026-07-01 the visible Telegram noise was actually a bot-to-bot Matrix loop in room `!JgzNubeeNXePYpheHM:matrix.maxpetrusenko.com` between `max-mini Hermes` and `lera-mini-hermes`; it was not the stale Mission Control run.
5. For that Matrix/fleet loop, check `maxiclaw` and `lera-mini` logs/processes. The active gateway processes may be only the launchd-managed `python -m hermes_cli.main gateway run --replace` with no separate child worker. Killing the PID alone is insufficient because launchd immediately respawns `ai.hermes.gateway`.
6. To stop the loop, disable and boot out the specific remote Hermes LaunchAgent on both hosts, then verify no gateway process respawns:

```bash
ssh maxiclaw 'zsh -lc '\''label=ai.hermes.gateway; domain=gui/$(id -u); launchctl bootout "$domain/$label" || true; launchctl disable "$domain/$label" || true; pkill -TERM -f "hermes_cli.main gateway run --replace" || true; sleep 3; ps -axo pid,command | grep -E "[h]ermes_cli.main gateway run --replace" || echo none; launchctl print gui/$(id -u) | grep ai.hermes.gateway || true'\'''
ssh lera-mini 'zsh -lc '\''label=ai.hermes.gateway; domain=gui/$(id -u); launchctl bootout "$domain/$label" || true; launchctl disable "$domain/$label" || true; pkill -TERM -f "hermes_cli.main gateway run --replace" || true; sleep 3; ps -axo pid,command | grep -E "[h]ermes_cli.main gateway run --replace" || echo none; launchctl print gui/$(id -u) | grep ai.hermes.gateway || true'\'''
```

7. If a real live SoundVista worker exists outside this Matrix loop, stop the specific tracked process/session only; avoid broad gateway restarts unless the user explicitly asked for platform maintenance.

Session detail: see `references/soundvista-stale-mission-control-stop-2026-07-01.md`.

## Inspection workflow

1. Check repo status and recent commits:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/SoundVista/soundvista
git status --short --branch
git log --oneline --decorate -8
```

2. Read SOW and parity docs:

```bash
sed -n '1,120p' docs/SOW_v4_scope_freeze.md
sed -n '1,120p' docs/parity/LEDGER.md
sed -n '1,120p' docs/parity/FIGMA_SOURCES.md
```

3. Run app if needed:

```bash
REACT_APP_DEV_AUTH_BYPASS=1 PORT=3200 npm start
```

4. Verify routes with browser/GStack or Playwright:

- `/lobby`
- `/player/1` or known target player route
- `/search`
- other Month 1-relevant routes only if requested

5. If changing code, run at least targeted tests and build:

```bash
CI=true npm test -- --watchAll=false
npm run build
```

- For strict parity, use project parity script:

```bash
npm run parity:capture:lobby
# or
npm run parity:capture -- --route /lobby --state default --viewport desktop
```

## Client negotiation: pilot/monthly block vs Milestone 1 fidelity

When Max asks about Adrian/SoundVista scope, rate, pilot, Milestone 1, or whether to continue after QA notes, load `references/soundvista-sow-pilot-vs-milestone-negotiation-2026-05-05.md` before drafting. Key posture:

- Acknowledge fidelity matters; do not argue that visual parity is irrelevant.
- Separate quality from capacity: the 40-hour Month 1/core platform block can be spent while Milestone 1 still has remaining UI/QA fidelity work.
- If Adrian agrees to `$70/hr` for UI/QA fidelity, stop relitigating and lock the structure from the next QA notes onward.
- Ground claims in SOW v4: `$2k/month`, part-time, Month 1 `40 hrs`, monthly scope locked at start, change orders for new scope, and tangible Month 1 acceptance proof.
- Original SOW already had `$70/hr` as the discounted rate (`$100/hr` less 30%), so do not present it as arbitrary.
- Preserve WhatsApp paragraph breaks; do not return one wall of text for a message Max will paste.

## Client reply pattern for Adrian

Adrian cares about protecting the design system. Tone should be accountable, direct, non-defensive.

Answer three bullets:

1. Estimate remaining time.
2. Whether latest Figma/components/states are source of truth.
3. Blockers to full visual parity.

Useful grounded wording:

```text
I agree the inconsistencies need to be tightened, and I don't want to be defensive about it.

I'm around 35 hours into the roughly 40-hour Month 1 pilot scope, so there are about 5 included pilot hours left. In that time I can focus on the highest-impact Milestone 1 parity gaps and give you a tighter screen-by-screen list.

For strict full visual parity across every route/component/state/breakpoint, I don't want to claim that can be completed inside the remaining pilot hours. My honest estimate is 12-20 focused hours for the core Milestone 1 screens to feel much tighter, or 30-45+ hours if we're including the broader route set and all states.
```

Avoid:

- saying the frontend is fully synced unless route-by-route evidence exists;
- blaming the design team for ambiguous Figma states;
- leading with contract language;
- overpromising pixel-perfect completion in remaining pilot hours.

## Stable blocker language

Use calm blockers, not excuses:

- Need final confirmation of which frames/states define Milestone 1 vs broader V1.
- Some routes have stale/missing canonical Figma nodes or target drift.
- Strict parity requires screenshot/diff proof, not just visual polish.
- Search behavior may need confirmation: dedicated route vs icon/popup/overlay.

## Client negotiation pattern: fidelity vs time boundary

When Adrian reframes budget/rate discussion as "fidelity first" or "lock Milestone 1 properly before structure," do not argue against fidelity. Acknowledge it directly, then separate product-quality agreement from the capacity/budget boundary.

Use this structure:

1. Agree that UI fidelity/design-system alignment matters and that Max is not asking the client to accept sloppy frontend work or move to Milestone 2 prematurely.
2. Define what "locking Milestone 1 properly" entails if it means a real QA/Figma parity cycle: reviewing comments, applying revisions, debugging differences, re-checking against design system, and iterating screen-by-screen.
3. Offer a bounded good-faith bridge inside the current Month 1/core platform structure: address today's highest-priority QA notes and provide a clear screen-by-screen status (`fixed`, `partially fixed`, `needs more time`).
4. State the boundary: open-ended UI fidelity/QA revisions cannot remain inside the same fixed $2k/month bucket while the client also expects more availability/momentum.
5. Propose capped hourly continuation for the remaining QA/UI fidelity work (e.g. $70/hr with weekly cap or approved chunks) so the client gets visual confidence and Max has allocated time to do it properly.

Useful wording:

```text
I understand, and I agree that fidelity matters. I’m not asking you to accept a sloppy frontend or move into Milestone 2 before the Milestone 1 screens feel visually solid.

My concern is the time/budget boundary around getting there.

If “locking Milestone 1 properly” now means a full QA/Figma parity cycle across the agreed screens — reviewing comments, applying revisions, debugging differences, re-checking against the design system, and iterating until everything is visually aligned — I can do that, but that is exactly the work that needs to be scoped clearly.

I’m fine using the remaining current Month 1/core platform time to address the highest-priority QA notes from today and give you a clear screen-by-screen status: fixed, partially fixed, or needs more time.

But I can’t keep treating open-ended UI fidelity/QA revisions as included inside the same fixed $2k/month structure while also increasing availability and momentum. That’s the part that doesn’t work.
```

For WhatsApp delivery, preserve paragraph breaks. Max repeatedly checks drafts pasted into WhatsApp; one-block copy makes even good content feel heavy.
