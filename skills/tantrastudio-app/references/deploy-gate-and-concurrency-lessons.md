# Deploy gate, CI chain, and multi-session mechanics

Hard-won rules for the `tantraStudio/` repo. Read before touching CI, deploys, or landing a change.

## Coolify auto-deploys main — the GitHub gate is NOT the deployment
Coolify's git integration ships `main` on push, independently of `.github/workflows/fast-coolify-deploy.yml`. A red "Fast Coolify Deploy" run does **not** mean prod is stale. Always verify prod by hitting the live URL, never by reading the gate colour — claiming "404 in prod" off a red workflow is a wrong answer. (Confirmed: the app served newly-pushed API routes while the gate had been red for several commits.)

- The gate job `Gates, Coolify` runs, in order: `pnpm test:unit` -> `pnpm typecheck` -> `pnpm lint` -> `pnpm test:e2e` -> `pnpm test:browser` -> `Deploy to Coolify`. An early failure hides every later step: each fix reveals the next blocker, so expect a chain, not one bug.
- The workflow is **path-filtered** (`server.js`, `src/**`, `app/**`, `data/**`, `package.json`, `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `Dockerfile`, the workflow file). A `tests/**`-only commit will **not** trigger it. Re-check `main` with `gh workflow run fast-coolify-deploy.yml --ref main` (`workflow_dispatch`) instead of pushing a dummy code change.
- Concurrency group is `fast-coolify-deploy-${{ github.ref }}` with `cancel-in-progress: true`, so a new app-path push cancels the in-flight run. Re-check which run is current before trusting any result.
- `site/**` has its own workflows (`publish-site`, `seo-indexing-gate`). App-path commits don't fire them and site commits don't fire the app gate.

## Multiple sessions edit this repo at once — land from a clean worktree
The `tantraStudio/` working tree is often dirty with another session's uncommitted work. Never commit from it, and never assume a modified file is yours — diff it first.

- Land your own change from a worktree off `origin/main`: `git worktree add -b <name> /tmp/<x> origin/main`, then apply **only your hunks** so the other session's edits aren't swept into your commit.
- Give the worktree `node_modules` with a hardlink copy: `cp -al <repo>/node_modules /tmp/<x>/node_modules`. A **symlink** to `node_modules` outside the project root is rejected by Turbopack and the app won't boot.
- Before pushing: `git fetch origin && git rebase origin/main` (the remote moves fast). After pushing, confirm your fix is still an ancestor of `origin/main`.
- Playwright's default port is 3311 (`playwright.config.ts`) and is often held by another session's server. Override with `PLAYWRIGHT_PORT=<free port>` — do not kill their process.

## A red gate is usually a stale test, not a broken product
Before "fixing" the app to satisfy a failing spec, check whether the asserted UI strings still exist in committed source (`tests/practitioner-ui-contract.test.js` asserts component source directly, so it is the fastest source of truth).

- When a screen gains new buttons **above** existing ones, loose role-name locators become ambiguous and time out. Fix with `{ exact: true }` on the locator rather than rewriting the app or the screen.
- Lint failures are usually `@typescript-eslint/no-explicit-any` and `react/no-unescaped-entities`. Replace `any` with real named types (no `eslint-disable`) and escape the apostrophe.

## Before reporting a deploy claim
State the evidence: the live HTTP status you actually received. Distinguish "the gate is red" from "prod is not deployed" — they are independent here.

## Known surfaces (practitioner self-onboarding)
- Static intake page: `site/onboarding/collaborator-onboarding.html` (noindex; excluded from the SEO/card-pricing/chat-script validators).
- App endpoints (public, same-origin + per-IP limited): `POST /api/public/practitioner-onboarding` (capture) and `/verify-email`; agent lane `POST /api/public/practitioner-onboarding/chat`.
- A completed agent conversation creates a `doc_complete` practitioner-onboarding draft (`source: self-onboarding`) that Max reviews via `GET /api/practitioner-onboarding` (auth-gated).

## Maintenance note
`SKILL.md` for this skill is ~109 KB, over the 100 KB limit, so `skill_manage` patches to it are **rejected**. Add knowledge as `tantrastudio-project` / the six lane subskills → `references/*.md` until the runbook is split into a smaller SKILL.md plus references. Do not try to patch the body.
