# E2E (Playwright) Gate Debugging

## Admin/authed e2e tests fail in CI but pass locally

The CI deploy gate runs `pnpm test:e2e` against a CLEAN checkout of main. An env var that exists only as an uncommitted local edit in `playwright.config.ts` will NOT reach CI. Symptom: an admin route test that passes on the working tree times out in CI.

Mechanism: `webServer.env` in `playwright.config.ts` is the only env the e2e server sees. If `TANTRA_STUDIO_ADMIN_TOKEN` is missing there, then with `NODE_ENV=production` and empty Supabase, `resolveAuthMe` returns `anonymous` -> `/api/me` returns 401 -> the `proxy.ts` middleware sees non-admin and redirects the admin route to the login gate ("Sign in with Google") -> `getByRole('main').getByText('Practitioners')` times out.

Rule: verify the token env in the COMMITTED file (`git show HEAD:playwright.config.ts`), not just the working tree. If absent, the `TANTRA_STUDIO_ADMIN_TOKEN` and `TANTRA_PREVIEW_SYNTHETIC` webServer env lines must be committed. To match CI exactly, reproduce the failing e2e in a clean `git worktree` at origin/main, never the main working tree.

## Instrument the running server to see what it actually observes

When the middleware's sub-request and a direct curl disagree (e.g. curl returns admin, middleware gets 401), add targeted `console.error` to print what the RUNNING process sees:
- `proxy.ts` middleware: log `request.headers.get("authorization")` and the `/api/me` response status.
- `/api/me` handler: log `requestAuthToken(req)`, `config.adminApiToken`, `config.supabaseUrl`.

This separates "request never carries the header" from "server config is empty". `server.js` is NOT bundled by Next, so its edits take effect without a rebuild; `proxy.ts` IS bundled into middleware, so rebuild after editing it.

## Don't trust a dirty working tree for e2e repro

The working tree often carries parallel agents' WIP (untracked files, a local-only import in `server.js`) that produces a false local failure — e.g. `node tests/e2e/start-server.mjs` crashes on a missing untracked module — while CI's clean checkout boots fine. Reproduce e2e in a clean worktree, and stage only the file you intend to commit.

## The deploy workflow `paths:` filter doesn't include test/config files

`fast-coolify-deploy.yml` triggers only on the paths it lists (`server.js`, `src/**`, `app/**`, `data/**`, `package.json`, `pnpm-lock`, `Dockerfile`, the workflow file). Committing `playwright.config.ts` or `tests/**` does NOT auto-trigger the gate. Use `gh workflow run fast-coolify-deploy.yml --ref main` to dispatch, or add the config path to the filter.

## Playwright strict-mode locator ambiguity

`getByRole("button", { name: "Services" })` resolves to multiple elements because accessible-name matching is substring/case-insensitive by default and "Services" is part of onboarding lesson buttons ("02 Practices and services"). Use `exact: true` for tab buttons.

Also: content assertions go stale when a feature replaces a legacy surface (a managed-profile card instead of the legacy markdown editor). Verify the tab's ACTUAL rendered content before trusting the assertion; a feature-behavior question is a product decision, not a locator typo.
