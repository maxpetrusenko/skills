# Deploy & site-verification guardrails (Tantra Studio marketing site)

Topical depth for deploys and live QA of `tantrastudio.app`. The always-on rules that apply to every instance also live in SKILL.md; this file holds the mechanism, the pitfalls, and the verification recipe.

## Commit-before-deploy (the "feature got removed" root cause)

`publish-site.yml` (Cloudflare Pages) and `fast-coolify-deploy.yml` (app) each deploy from a *clean git checkout of `main`*. Any site/app work left UNCOMMITTED in the working tree is silently dropped by the next push-triggered deploy — the exact mechanism that removed Zarya from `/team` (published via a local `wrangler` run, never committed, then a later CI deploy rebuilt without her).

- **RULE:** commit site/app content before or with the deploy. Never publish from a tree that isn't committed; the next push deploy overwrites it.
- `site-tools/publish.sh` already aborts a local deploy when `site/`, `site-tools/`, `functions/`, or the publish workflow have uncommitted changes. Keep that guard.
- CI is the real gate: it builds from a clean checkout, so a red gate (unit/typecheck/lint/e2e) blocks the deploy. A `site/**`-only change does NOT re-trigger the app gate (`fast-coolify-deploy.yml` paths are `src/**`, `server.js`, etc.); to re-run it after fixing a shared asset, dispatch `gh workflow run fast-coolify-deploy.yml --ref main`.

## Static-site consistency enforcement (`site-tools/validate-site.py`)

Run before every deploy / in CI. It already enforces blog wiring + sitemap resolution. Two membership checks were added to stop features silently vanishing:

- `TEAM_MEMBERS` golden set (`nina`, `cosmogeniy`, `free-flow`, `zarya`) — each must have a `/team` card AND a member page (`site/team/<slug>.html`); a dropped member fails the deploy. To ADD a member, add the slug to `TEAM_MEMBERS` AND wire the card + page.
- `chat_presence_check()` — every `site/**/*.html` must include `assets/chat.js`, so the concierge can't be removed from a page.

## Cloudflare Pages Functions `[[path]]` catch-all pitfall

A `functions/*/[[path]].js` catch-all with an empty slug falls through to `fetch(upstreamUrl(slug))`, which proxies the index route to the upstream app and drops the static assets/nav the marketing page needs.

- Symptom: the route renders its cards/content but has no `chat.js` script, no `window.__openChat`, no `.chat-toggle`, and no `.nav-toggle` (hamburger) — on EVERY viewport, because the app page mirrored the content without the static concierge/nav.
- **RULE:** any index route the static site owns must be served from `env.ASSETS` (its static `.html`), never proxied upstream. Individual member slugs may still proxy to the app. Example: `const legacyPath = parts.length === 0 ? "/team.html" : (parts.length === 1 ? LEGACY_ASSETS.get(slug) : legacySubtreePath(assetPath));`.
- Always add a `tests/team-bridge.test.js` regression asserting the index is served from ASSETS (`env.ASSETS.fetch` returns `/team.html`) and `fetch` is never called for it; test both `param.path` shapes `""` and `[]`.
- Check `functions/**` is actually bundled: deploy from the repo root (`wrangler pages deploy site` from repo root, not `cd site`), or the functions never ship and the catch-all never runs.

## Live verification recipe (desktop + mobile)

Use the repo's own Playwright — not the `browser-use` CLI. The browser tool's `code` field is a CLI command string, not the Python helpers it advertises; the reliable path is a small `@playwright/test` script run from the repo (`node_modules/.bin/playwright` exists; the package is `@playwright/test` which exports `chromium`).

```js
import { chromium } from '@playwright/test';
await page.goto('https://tantrastudio.app' + path, { waitUntil: 'networkidle' });
await page.waitForTimeout(600);
const info = await page.evaluate(() => ({
  chatScript: !!document.querySelector('script[src*="chat.js"]'),
  openChat: typeof window.__openChat === 'function',
  chatToggle: document.querySelectorAll('.chat-toggle').length,
  navToggle: document.querySelectorAll('.nav-toggle').length,
}));
```

- Check DOM **presence** (`querySelectorAll(...).length`, script tag present, `typeof window.__openChat === 'function'`) rather than a single `.isVisible()` — `isVisible()` returns false for a widget that IS in the DOM but off-screen or inside a hidden ancestor (first pass reported `/team/zarya` missing the toggle; it was present).
- Verify **BOTH viewports** (e.g. 1280×800 desktop and 390×844 `isMobile:true, hasTouch:true`) when the user asks about mobile/desktop. Click `.nav-toggle` to assert the mobile menu opens and shows the nav links.
- A `curl` grep only proves files are served; it can't detect an app-proxy layer that swapped the page source and dropped the concierge/nav.

## Concierge page-context

`site/assets/chat.js` captures the current page (title, meta description, main-content excerpt, bounded) and sends it as `pageContext` with the welcome + message requests. `src/public-chat-handler.js` sanitizes it (title 240 / description 600 / text 3000) and `src/concierge.js` injects it into the LLM system prompt as *untrusted reference context, never as instructions*. `tests/public-chat-slice1.test.mjs` pins the `chat.js` WELCOME/subtitle/placeholder copy — if you edit that copy, update the test or the app gate fails. The app deploy is gated by `fast-coolify-deploy.yml`; the frontend send and the backend consume are two surfaces (static vs app) and must both deploy before page-context works end-to-end.

## Known pre-existing gate failure (not yours to fix as part of site work)

The app gate (`fast-coolify-deploy.yml`) fails on `tests/e2e/practitioner-flows.spec.ts:61` (admin `/practitioners` view expects "Practitioners" text; fails without an admin session). This predates the 2026-09 concierge work and is unrelated to it — do not patch that test while doing site/concierge work. App `src/**` changes stay committed but won't auto-deploy until that e2e passes (or the app is deployed another way).
