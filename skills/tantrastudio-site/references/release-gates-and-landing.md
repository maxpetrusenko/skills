# TantraStudio release gates, clean URLs, and landing changes safely

## Adding a page under `site/` trips SEVERAL independent gates at once
`publish-site.yml` (push to main touching `site/**`) runs these before the static deploy, and `seo-indexing-gate.yml` runs on the same trigger. A new page must satisfy all of them:

1. `site-tools/validate-site.py` — every deployable `site/**.html` MUST contain `assets/chat.js` (fails "chat script missing"). Also enforces team-member wiring + sitemap/blog parity.
2. `site-tools/check-card-pricing.py` — no visible hardcoded price (`$<2+ digits>`, `N USD`, `€`, `per session`) and no price-CTA words. Exemption lives in its `PRODUCT_PRICING_EXEMPT` set.
3. `site-tools/check-jsonld.py` and `site-tools/check-analytics-wiring.py` — JSON-LD parses; analytics wiring intact.
4. Browser specs (`tests/browser/mobile-nav.spec.ts`, `nav-submenus.spec.ts`, `pricing-privacy.spec.ts`) walk ALL `site/**.html` — via `siteRoutes()` in `tests/browser/helpers/static-site-server.ts` AND per-spec `htmlPages()` walkers — asserting the standard nav/submenu and no hardcoded prices.
5. `.github/scripts/web-seo-check.py` (dir mode) — ERRORs on `canonical-missing` and on any page carrying `noindex`; it enumerates `site/**.html` minus its `EXCLUDE_PARTS` directory set.

**Pattern for a deliberately private/unlisted page** (noindex collaborator page, draft preview, internal form): exemptions are explicit and per-tool — add the directory to `check-card-pricing.py`'s exempt set, skip it in `validate-site.py`'s chat check, filter it out of the three browser walkers, and add it to `web-seo-check.py`'s `EXCLUDE_PARTS` — each with a one-line comment saying why. Do NOT try to satisfy a marketing-page gate on a page that is intentionally not a marketing page.

## Deploy mechanics that explain "my code is pushed but not live"
- `publish-site.yml` has two jobs — `mobile-nav-test` (browser) and `publish` (validate → `wrangler pages deploy site` → IndexNow). They have **no `needs:` between them**, so a red browser-test job does not block the static deploy.
- The SEO gate is a **separate workflow**, also not blocking the deploy — but green it anyway.
- **App deploys are a different lane** (`fast-coolify-deploy.yml` → Coolify on Contabo) and are blocked by the **lint** step: pre-existing `@typescript-eslint/no-explicit-any` / `react/no-unescaped-entities` errors under `app/**` block the build even when your own diff is clean. Before blaming your change: `gh run view <id> --log-failed | grep -E "##\[error\].*error "` and check whether the files named are yours.
- Run triage: `gh run list --limit 10 --json databaseId,headSha,status,conclusion,workflowName`.

## Cloudflare Pages clean URLs — verify the CLEAN url
`https://tantrastudio.app/<page>.html` 308-redirects to `/<page>`. Always verify `curl -s -o /dev/null -w "%{http_code}" https://tantrastudio.app/<page>`; the `.html` request returns 308, not 200, so a `.html` check reads as failure when the page is actually live.
Hide a whole lane from crawlers with BOTH a `<meta name="robots" content="noindex, nofollow">` and an `_headers` rule (`/lane/*` → `X-Robots-Tag: noindex, nofollow`); Cloudflare Pages honors `_headers`.

## Landing a change when other agent sessions share the working tree
This repo routinely carries 100+ uncommitted files from other concurrent sessions plus a stack of stashes. A plain `git add <shared file>` sweeps their work into your commit. Land yours in an isolated worktree instead:

1. Save your own edits: `git diff -- <your files> > /tmp/mine.patch`.
2. `git worktree add -b <branch> /tmp/<wt> origin/main` — clean baseline, shared tree untouched.
3. Copy your NEW files in; `git apply /tmp/mine.patch` for files that are purely yours; for a file with MIXED hunks (your change interleaved with another session's), re-apply ONLY your hunks by hand against the worktree's `origin/main` version.
4. `ln -s <main-repo>/node_modules /tmp/<wt>/node_modules` so tests run without a reinstall.
5. Run the suite in the worktree, then `git push origin <branch>:main` (fast-forward). The full browser suite is `pnpm exec playwright test --config playwright.static.config.ts` — **646 tests, ~8.8 minutes (measured 2026-09-14, green at `4d7a209`)** — and it is the only nav/footer proof available: on a push to main the nav job is skipped by design (minutes budget) and, when it does run, it has no `needs:` edge so it never blocks the deploy. Run it as a tracked background job (`background=true, notify=true`) and **never poll it with `sleep`** — a lane that sleep-polled this suite burned its whole budget and lost its summary after the work had already shipped and deployed.
6. Clean up: `git worktree remove --force /tmp/<wt>`, then `git branch -D <branch>` (remove the worktree before deleting its branch).

- `git push` rejected with "behind its remote counterpart" means another session pushed — do NOT pull into the dirty tree; land via the worktree.
- `git stash push -- <file>` holds one file's concurrent edits while you work on it; if a later pop conflicts, `git reset -q <file> && git checkout -- <file>` clears the conflict markers (the stash entry is kept).

## Verifying a delegated worker's claims before landing
Workers report success they may not have achieved. Before trusting a slice: confirm the named files exist with the claimed line counts, re-run the test command yourself, and smoke the endpoint/route with a live call (a read-only or invalid-payload call proves the route is deployed without creating prod data). Committed != deployed — check the live URL.
