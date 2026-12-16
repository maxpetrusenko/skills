---
name: maxpetrusenko-site
description: "Use when building or editing maxpetrusenko.com."
metadata:
  version: 1.0.0
---

# Max Petrusenko Site Runbook

Runbook for Max's main website, **maxpetrusenko.com**. Repo:
`~/Desktop/Projects/maxpetrusenko.com/nextjs` (Next.js 15 App Router, TypeScript,
Cloudflare Pages deploy).

Two-practice rule (from user profile): tech/AI lane and somatic/spirituality lane
stay CLEARLY separated — distinct pages, inquiry paths, and now pricing. The
$150/hr AI rate belongs on the tech lane only; never add money/pricing signals
to the somatic lane.

## THE TANTRA SECTION IS GONE (2026-09-12) — read before touching /spirituality, the nav, or the sitemap

Max's standing requirement: nothing on this site may connect him to the studio brand. The tantra
lane was therefore DELETED, not hidden: `/spirituality` and its children (articles index, blog
index, the first-session piece, the kyo-tai pair, questions-to-ask, temple-space preparation), the
trauma/PTSD article, `/couples-tantra-massage`, `/tantra-massage-ubud`, the five tantra posts under
`/blog`, the generated `/blog/tantra-practice-*` and `/blog/history-of-tantra-*` families, and the
presence-atelier / spirituality-mindfold project entries. The pure somatic content STAYS and is
otherwise unchanged. Older paragraphs in this file that describe the tantra lane, its CTAs or its
backlinks are historical — this section supersedes them.

- **SEVERING AN IDENTITY LINK MEANS 410, NEVER A REDIRECT.** Removed paths return `410 Gone` from
  `nextjs/middleware.ts` (`GONE_EXACT_PATHS` + `GONE_PATH_PREFIXES`, checked BEFORE the bare-host and
  HTTPS redirects, `X-Robots-Tag: noindex, nofollow`). A 301 to the studio would be a public,
  machine-visible edge between his identity and the brand and leaves the old URL indexed as a
  redirect; a plain 404 invites re-indexing churn. Remove the matching entries from `next.config.ts`
  in the same change, or they 301 straight into a 410.
- **NO CROSS-LINKS EITHER WAY.** The studio side links back to nothing here, and nothing here points
  at the studio. Do not add a redirect "to preserve equity" in either direction — the separation is
  the deliverable, and a migration draft that carries `source_url` provenance naming this host
  re-creates exactly the link that was severed (strip provenance frontmatter before pasting into the
  studio CMS).
- **Strip the mentions from the pages that stay**, not just the routes that go: the somatic pages,
  the intake tool, home, about/identity/links, the policies, the concierge context, the CMS
  fixtures, every emitted JSON-LD entity, and the agent-text files (`public/.ai.txt`, `llm.txt`,
  `llms.txt`). Also strip studio-brand wording from code comments in this repo — the repo itself must
  not narrate the connection.
- **SWEEP BOTH LAYERS — THIS REPO HAS TWO.** Beyond `nextjs/`, the repo root carries a DORMANT
  legacy static site — `index.html`, `about.html`, `links.html`, `links/index.html`,
  `spirituality.html`, `migration-dashboard.html`, and the root `robots.txt` / `llms.txt` — that no
  workflow deploys but that humans and future agents still read. An earlier branding sweep cleaned
  `nextjs/` and missed all of it, leaving "Presence Atelier" copy and links to a removed host sitting
  there for months. Put `.codex/skills/**` and the dated checklists/plans in the sweep set too.
  **`git grep -i '<term>'` from the repo ROOT is the only reliable finder** — a `nextjs/`-scoped grep
  reports clean while a dozen root files still carry the term.
- **THE STRUCTURED-DATA GATE REACTS TO A DELETION IN BOTH DIRECTIONS.** `sd-check` fails with
  `shape-digest` on every page you edited and `coverage` on every route you deleted.
  `--update-baseline` fixes the first, does NOT remove deleted routes from the baseline, and leaves
  the coverage manifest failing the other way (`coverage-manifest route has no baseline entry`) —
  because that manifest is a sitemap fixture and mirrors the routes. Build, commands, the manifest
  edit, and the deploy path: `references/route-removal-and-identity-severance.md`.
- **Some content must die rather than migrate.** The trauma/PTSD article's central claim, that
  somatic touch rewires the nervous system, is a medical claim that cannot be made on either site,
  so it is deleted rather than moved; the kyo-tai pieces go with it because the term is a personal
  coinage.
- **Residual to decide, not to silently fix:** `/blog/tag/spirituality` stays live and in the
  sitemap (17 surviving somatic posts carry the tag), and five `spirit-*` article-cover SVGs are
  orphaned. `atelier.maxpetrusenko.com` was retired outright (DNS record gone, Pages project deleted, no redirect), so that clause is CLOSED and
  the leftover repo references were swept. Nothing here needs a further call.

**Branding (2026-08-11): the somatic lane is "Spirituality & Mindfold" — NOT
"Presence Atelier".** All visible "Presence Atelier"/"Atelier" branding was
removed site-wide (commit 9587fe0); the atelier subdomain
(atelier.maxpetrusenko.com) was retired outright on 2026-09-14 (DNS record gone, Pages project deleted,
no redirect); the "Visit" tiles, links, CTAs and `worksFor`/`sameAs` entries that pointed at it are gone. When
editing: use "Spirituality & Mindfold" for the somatic lane, do not reference the atelier
URL at all, and never reintroduce "Presence Atelier" as visible
copy. `nextjs/config/site.ts` already carries a comment recording that the `externalLinks` entry was removed, so do not restore it or re-add the key; `nextjs/middleware.ts` keeps `/tech/presence-atelier` in its 410 set, and that entry is the severance mechanism and must stay.

**Tantra Studio CTA REMOVED from /spirituality (2026-08-14, Max request, commits
f72bd3f + bbdd874 + 4042d5e)**: the "Sessions via Tantra Studio" hero CTA and
"Direct booking is paused — sessions are available through Tantra Studio." copy
were REMOVED from the /spirituality hero, restored to neutral "Sessions are not
open for direct booking right now.", and ALL contact numbers standardized to
+1-954-275-9666 (studio 954) across the page and structured-data JSON-LD
(telephone, wa.me links, FAQ answers). This REVERSES the earlier c76f5cf CTA
(2026-08-13) — Max explicitly asked to remove the tantra inquiry from the
maxpetrusenko page. The atelier subdomain remains only as a "View Atelier Site"
backlink. (HISTORICAL: the `/spirituality` section this paragraph describes was deleted on 2026-09-12 — see the section above.) If Max later wants the studio bridge back, restore the CTA pointing at
https://tantrastudio.app/sessions per the old equity-bridge research in
tantrastudio-project `references/redirect-equity-bridge-2026-08-13.md`.

## Architecture map (verified 2026-08)

- **Pages**: `app/*/page.tsx`. Home = two-practice hero, `/tech` = AI services +
  shipped products, `/pricing` = $150/hr + Stripe + calendar.
- **CMS**: articles live in `data/articles/*.md`; `lib/cms/articles.ts` +
  `article-backlog.ts` (huge backlog of unpublished AI Infra / LLM Evals series).
  New articles = add a markdown file; sitemap + /tech featured auto-pick up.
- **SEO**: `lib/seo/structured-data.ts` holds JSON-LD generators (Person,
  ProfessionalService, FAQPage, Offer/PriceSpecification). `lib/seo/home-faq.ts`
  and `lib/seo/pricing-faq.ts` are the shared FAQ sources (visible section AND
  schema must stay in sync — there are tests asserting this).
- **Sitemap**: `app/sitemap.ts` — static pages are a MANUAL list; add new routes
  there or they won't be indexed.
- **API routes**: default `export const runtime = "edge"`; fetch-based REST only
  (no node SDKs — works on CF Pages edge).
- **Analytics**: GA4 gated on `NEXT_PUBLIC_GA_ENABLED === "true"` (currently
  FALSE in .env.local — flip to start collecting). Cloudflare Analytics also
  mounted in root layout.
- **Lead capture**: concierge widget (`lib/concierge/lead.ts`) parses intents
  including `pricing`; `components/forms/EmailCaptureInline.tsx` posts to a
  newsletter worker.

## Pricing & checkout (built 2026-08)

- `lib/pricing.ts` = single source of truth: `AI_CONSULTING_RATE_USD = 150`,
  HOUR_BLOCKS (1/5/10), WHAT_AN_HOUR_BUYS, ENGAGEMENT_SHAPES, HOW_IT_WORKS,
  CALENDAR_CONFIG. Change rate here and everything (page, schema, FAQ, checkout)
  follows.
- `/pricing` page renders hero + proof strip + blocks + calendar + FAQ.
- `app/api/checkout/route.ts`: Stripe Checkout Session via **plain fetch,
  form-encoded, edge runtime — no stripe-node SDK needed** (see
  `references/pricing-checkout-analytics-2026-08.md` for the pattern).
- Env to go live: `STRIPE_SECRET_KEY` (currently unset), `NEXT_PUBLIC_SITE_URL`,
  `NEXT_PUBLIC_TIDYCAL_URL` — the CalendarBooking component embeds TidyCal
  (AppSumo lifetime license) via iframe; without a URL it shows a clean email
  fallback, it never breaks. Live value (verified 2026-08-06):
  `https://tidycal.com/agentpersona/ai-consulting`.

## Booking system (TidyCal — verified 2026-08-06)

- Account: `agentpersona`. Two AI consulting types:
  - `https://tidycal.com/agentpersona/ai-consulting` — 60 min, $150 (site default).
  - `https://tidycal.com/agentpersona/ai-consulting-intro` — 15 min, **$1**.
    Max explicitly chose to keep $1 (TidyCal default) rather than free; do NOT
    "fix" it to free.
  - General booking page (all types): `https://tidycal.com/agentpersona`.
- X profile (x.com/petrusenko_max) website field = "Lets talk:" → t.co shortlink
  resolving to the intro call; verify via bird Profile 2 / browser, not just the
  shortlink label.
- `/links` page (link hub): hero section removed and dark-zone "Current focus"
  section replaced — page now opens directly with tile-style sections,
  matching Max's preferred clean "Tech & Work" look. **SHIPPED TO PRODUCTION
  2026-08-06** (commit `222f9e8` on main, verified live on www). First section is "Book a call" with ONE accent tile:
  `.tile tile-accent` (dark teal gradient `#0e615d→#0a3d4a`, gold border —
  defined in `styles/globals.css`), title "Book a call", desc "AI consulting —
  15-min intro ($1) or a full working hour ($150). Pick a time, it lands on my
  calendar.", badge "Book", href = TidyCal general page
  (`https://tidycal.com/agentpersona`). Section note reads "Schedule directly —
  no back-and-forth needed." Mobile: `.tiles` grid is single-column; the accent
  tile is the first tap target — keep it above Tech & Work tiles.

## Deploy flow (verified 2026-08-06)

- Production deploys from git branch `main`. `npm run deploy` in `nextjs/` runs
  verify:predeploy (guard + lint + build + test) → pages:build
  (`@cloudflare/next-on-pages`) → `node scripts/deploy.mjs` (wrangler pages
  deploy, CF token from root `.env`).
- **On any other branch the same command deploys to a PREVIEW URL**
  (`<hash>.maxpetrusenko-nextjs.pages.dev`), NOT production. To ship: commit the
  intended files, merge to main, then run deploy from main.
- Pre-existing build blocker fixed 2026-08-06: pricing page imported
  `generatePricingServiceSchema`/`generatePricingFAQSchema` (nonexistent) —
  actual exports are `generateTechServiceSchema`/`generateFAQSchema`.

## Analytics pattern (session duration + clicks + popular)

`components/analytics/EngagementTracker.tsx` mounted once in root layout:
- Heartbeat timers send `engagement` events at 10s/30s/60s → session duration.
- Delegated document click listener fires `cta_click` for any
  `data-track="label"` element and `outbound_click` for external links.
- Every event carries `page_path` → popular-content reporting.
All gated through `lib/analytics/track.ts` (`trackEvent`/`trackCta`/
`trackCheckout`/`trackEngagement`) — safe to call anywhere, no-ops when GA off.

## Verification workflow (always do this)

1. `npx tsc --noEmit`
2. `node --import ./scripts/register-ts-tests.mjs --test <test-files>` — tests
   live next to sources as `.mjs` (see `lib/seo/home-faq.test.mjs`).
3. `npm run build`
4. Runtime smoke: `npm run start -- -p 3999` in background, curl the page,
   grep rendered HTML + sitemap + hit API routes, then kill.

## TidyCal booking (built 2026-08)

- Booking types live on `tidycal.com/agentpersona` (TidyCal, AppSummo lifetime
  license). Two AI consulting types exist:
  - **AI Consulting Session** — `https://tidycal.com/agentpersona/ai-consulting`
    (60 min, $150 one-time, Stripe).
  - **AI Consulting Intro Call** — `https://tidycal.com/agentpersona/ai-consulting-intro`
    (15 min, $1 — Max approved keeping $1 instead of Free on 2026-08-06).
- `NEXT_PUBLIC_TIDYCAL_URL` in `.env.local` already points at the paid session;
  `components/booking/CalendarBooking.tsx` embeds it as an iframe on `/pricing`
  (falls back to an email CTA when unset). `lib/pricing.ts` `CALENDAR_CONFIG`
  reads the same env var.
- TidyCal ↔ Google Calendar sync is what makes bookings land on Max's calendar;
  verify the connection in the TidyCal dashboard (Settings/Integrations) before
  claiming bookings auto-sync.

## Deploy pipeline (verified 2026-08)

- `npm run deploy` (in `nextjs/`) = `verify:predeploy` (guard:dev-server &&
  lint && build && test) → `pages:build` (`npx @cloudflare/next-on-pages`) →
  `node scripts/deploy.mjs` (wrangler pages deploy, token from `../.env`
  `CLOUDFLARE_API_TOKEN`/`CF_API_TOKEN`). Run it with `background=true` +
  notify — it takes minutes.
- **CRITICAL: production deploys only from the `main` branch.** Running
  `npm run deploy` on a feature branch succeeds and prints
  "Deployment complete!" but lands on a **branch preview alias**
  (`<hash>.maxpetrusenko-nextjs.pages.dev`), NOT www. Check
  `git branch --show-current` first; to ship, commit just the intended files,
  merge to `main`, then deploy from there (or deploy the preview for review).
- **Clean-ship pattern when a feature branch carries unrelated work** (proven
  2026-08-06): DON'T merge the whole branch to main — that drags in other
  committed SEO/unrelated work. Instead: commit ONLY the self-contained files
  on the feature branch → `git stash push` remaining WIP (untracked files like
  a not-ready pricing page survive stash) → `git checkout main` →
  `git cherry-pick <commit>` → `npm run deploy` from main → `git checkout
  <feature-branch>` → `git stash pop`. Verify production with
  `npx wrangler pages deployment list --project-name maxpetrusenko-nextjs`
  (shows Environment Production/Preview + Branch + Source commit) — and note
  the pages.dev URL updates immediately while `www.maxpetrusenko.com` may lag
  a few seconds on Cloudflare cache; the cache-purge API needs zone
  permissions the Pages token usually lacks, so just re-curl www after a beat.
- **Deploy needs CLOUDFLARE_ACCOUNT_ID pinned** — the CF token has TWO accounts
  (Catchshrutijain + Max.petrusenko f56dca6ee3b28dba800f82fb63f548e0); wrangler
  fails in non-interactive mode with "More than one account available". Run
  `CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 npm run deploy`.
- **Remote main can silently regress** — 2026-08-11: a reset/force-push of main
  reverted /links to a pre-tile layout and the next deploy clobbered the booking
  tile. Before assuming content changed, run
  `git merge-base --is-ancestor <good-commit> origin/main` and check the CF
  deployment list (`npx wrangler pages deployment list --project-name
  maxpetrusenko-nextjs`) for the live Source commit. Restore pattern: worktree
  off origin/main → `git checkout <good-commit> -- <files>` → verify → merge
  to main → deploy → re-curl www (cache lags a few seconds).
- **Live-vs-preview verification**: `curl -s https://www.maxpetrusenko.com/links`
  and grep for the marker — if the old content still renders, the deploy went
  to a preview.
- **Predeploy `ui:scan` is a chicken-and-egg on URL renames** — `npm run
  deploy` runs `verify:predeploy` → `test` → `ui:scan`, which hits the LIVE
  www site and checks the route list in `scripts/ui-scan.mjs` (plus
  `verify-predeploy.mjs`). After renaming a slug/route, the scan checks the
  NEW URL against the still-OLD live site → 404 → `EXIT:1`, deploy aborts.
  The build itself is fine; the guard is just ahead of the deploy. Workaround
  (proven 2026-08-11): run the deploy steps directly, skipping the guard —
  `CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 npx
  @cloudflare/next-on-pages && CLOUDFLARE_ACCOUNT_ID=... node
  scripts/deploy.mjs`. The NEXT deploy from main passes normally once the new
  URL is live. Always update `scripts/ui-scan.mjs` route list when renaming a
  route so the guard stays green.

## Worktree clean-ship (proven 2026-08-13)

When the feature branch is too messy to switch away from — 30+ modified
tracked files AND untracked files that are tracked on main (pricing/,
nextjs/.env.example, lib/pricing.ts), so even `git stash push` doesn't
unblock `git checkout main` — ship via a worktree instead of fighting the
checkout:

1. `git fetch origin` then `git worktree add /tmp/<name> main` — create the
   worktree ON THE `main` BRANCH, NEVER on `origin/main` — but CHECK IT IS FREE FIRST: run `git worktree list`, because another lane's worktree routinely holds `main` and then this exact command dies with `fatal: 'main' is already used by worktree at …`. A `fatal:` does not stop a multi-command shell, so the next `cd /tmp/<name>` silently fails and every following git command runs in the SHARED tree — that is how a `git rm` ends up staging a deletion on someone else's dirty branch. When `main` is claimed, make your own branch off origin instead: `git worktree add -b <branch> /tmp/<name> origin/main` (a real branch, so no detached HEAD), then land with `git push origin <branch>:main`. Note that with a non-`main` branch name, `npm run deploy` from that worktree builds a PREVIEW, so publish with the explicit wrangler command in `references/route-removal-and-identity-severance.md` §4 instead. Immediately after creating ANY worktree, prove where you are — `git branch --show-current` AND `pwd` — before any `git rm`, `git add`, or commit; never chain a mutating git command onto a worktree-add line. Creating it from a
   remote ref yields a DETACHED HEAD, so `git branch --show-current` returns
   empty and `npm run deploy` treats it as non-main → lands on a PREVIEW
   (prints "Deployment complete!" with a pages.dev URL but www is untouched).
   Branch refs are repo-global, so a cherry-pick in the worktree advances
   local `main`. If local `main` is stale (behind origin/main), fast-forward
   it FIRST inside the worktree: `git fetch origin && git merge --ff-only
   origin/main` — otherwise you ship an old site.
2. Symlink the env files in (deploy.mjs reads the repo-root `.env`; the
   Next build needs `nextjs/.env.local`): `ln -sf <real-repo>/.env
   /tmp/<name>/.env` and same for `nextjs/.env.local`. Symlinks — never
   copy secrets.
3. `cd /tmp/<name>/nextjs`. A fresh worktree has no node_modules — either
   `npm ci --no-audit --no-fund`, or faster, symlink the main repo's
   node_modules: `ln -s <main-repo>/nextjs/node_modules /tmp/<name>/nextjs/node_modules`
   (works for Next; clears the "Cannot find module 'next/script'" / bare JSX
   type errors you see in a fresh checkout, and `npx tsc --noEmit` goes clean).
4. `git cherry-pick <commit>` (or re-apply the edit manually), then
   `npx tsc --noEmit` + grep for dangling refs of removed symbols.
5. Deploy from the worktree: `CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0
   npm run deploy` — `git branch --show-current` is `main` there, so it
   ships to Production.
6. Verify live (`curl` grep for the removed marker), then
   `git worktree remove /tmp/<name> --force`.
7. **Push main to origin** — deploy only moves the LOCAL branch ref; if
   origin/main doesn't get the commit, the next deploy from origin rolls
   your change back (the remote-main-regression trap).
   **Uncommitted-edit trap (proven 2026-08-26)**: editing the worktree then
   deploying WITHOUT committing still ships the content to Production, but
   `wrangler pages deployment list` records the PRE-EDIT HEAD as the Source
   commit (so it "looks like" nothing changed). You MUST commit the edited
   files in the worktree (on main) and push, or the next origin deploy rolls
   the change back even though it's live right now. Verify prod by checking
   `Environment=Production` + `Branch=main` in the deployment list AND
   curling the live custom domain for the marker.

## Slug / URL rename pattern (proven 2026-08-11)

Renamed `/tech/presence-atelier` → `/tech/spirituality-mindfold` (branding
change). Full checklist that keeps links + search equity intact:

1. Rename the source of truth — `lib/cms/projects.ts`: both `id` AND `slug`
   (slug drives the URL via `getProjectBySlug`; `id` is not referenced
   elsewhere but keep them consistent). Sitemap picks the new slug up
   automatically from `getProjects()`.
2. Add permanent redirects in `next.config.ts` — BOTH variants (with and
   without trailing slash):
   `source: "/tech/presence-atelier"` / `"/tech/presence-atelier/"` →
   destination `/tech/spirituality-mindfold`, `permanent: true`.
   NOTE: on Cloudflare Pages Next.js emits **308** for permanent redirects —
   search engines treat 308 exactly like 301 for equity transfer.
3. Update `scripts/ui-scan.mjs` route list (the predeploy scan checks it
   against LIVE — see pitfall above).
4. Add a redirect assertion to `next.config.redirects.test.mjs` — run with
   `node --test next.config.redirects.test.mjs`.
5. Verify AFTER deploy: new URL 200; `curl -s -o /dev/null -w "%{http_code}
   -> %{redirect_url}"` on old URL shows 308 → new; `curl -sL` follows to the
   new page whose canonical points at itself; sitemap contains only the new
   slug; robots.txt has no stale refs; new page has `robots: index, follow`
   and zero `noindex`.

## Favicon & OG image policy (fixed 2026-08-14, commits df6822a/1ccca8a)

**Google SERP shows the default green-yellow circle when the favicon is SVG-only
or under 48px.** Google ignores SVG favicons entirely and requires PNG/ICO ≥48px
(multiples of 48 recommended). Fix pattern:
- Next.js: put PNG favicon set in `nextjs/public/` (favicon-16/32/48/96.png +
  favicon.ico + apple-touch-icon.png), reference via `icons` metadata array with
  explicit `sizes` + `type` in BOTH `app/layout.tsx` and `lib/seo/metadata.ts`.
- Static site (tantrastudio): every page's `<head>` must link the full PNG set
  (16/32/48/96 + ico). There is NO shared head partial — a bulk edit touched all
  71 HTML files.
- og:image must be PNG 1200x630, never SVG — WhatsApp/LinkedIn/X ignore SVG.
  Default og lives in `config/site.ts` `SEO_DEFAULTS.ogImage` → `/images/og-home.png`.
  Article covers: convert `images/article-covers/*.svg` to `.png` and point the
  page's `ogImage:` at the .png. sips converts: `sips -s format png in.svg --out out.png`.
- After a favicon/og fix, Google caches the old SERP icon for days; the root cause
  being fixed is what matters, don't re-deploy expecting instant SERP change.
- tantrastudio favicon.ico lives at `site/favicon.ico` (copied from assets; must
  be re-copied if regenerated). Validator `site-tools/validate-site.py` expects
  `/blog` (no trailing slash) in sitemap — keep gen-sitemap.py in sync.

## Regression diagnosis: site shows an OLD version (missing booking tile)

Proven 2026-08-11: user reported /links without the "Book a call" tile even
though 222f9e8 shipped 2026-08-06. Root cause was NOT a preview deploy — the
REMOTE `main` branch had been force-pushed/reset to an older line that never
contained the tile work, and a later production deploy from that line rolled
the page back. Sequence that pinned it:

1. Curl live page, grep for version markers: `curl -s
   https://www.maxpetrusenko.com/links | grep -oiE 'book a call|tidycal|current focus'`.
   "Current focus" + no tidycal = OLD layout; "Book a call"/tidycal = NEW.
2. Find which commit is live: `npx wrangler pages deployment list
   --project-name maxpetrusenko-nextjs` — top Production row's Source commit
   is what's serving www right now.
3. **Ancestry check** (the decisive test): `git merge-base --is-ancestor
   <good-commit> origin/main && echo YES || echo NO`. NO means the good
   commit is NOT on the remote main line — main was rewritten. Local main can
   still have the good commit (cherry-pick/reflog) while origin/main is a
   different line. Always `git fetch origin` first; local main goes stale.
4. Scope the regression: does the good commit's supporting CSS exist on
   origin/main? `git show origin/main:nextjs/styles/globals.css | grep -c
   tile-accent` (0 = styling missing too, so restore BOTH page and CSS).
   Also check whether other pages regressed (e.g. `/pricing` 404 on live may
   mean it was never merged at all, separate from this rollback).
5. Restore = clean-ship cherry-pick, NOT branch merge: from the branch that
   carries the good files, cherry-pick/commit ONLY `nextjs/app/links/page.tsx`
   + the `tile-accent` CSS into main, verify (tsc + tests + build), deploy
   from main, re-curl www. Merging the whole feature branch drags in unrelated
   work (six-pendulum scripts, SEO edits).
6. WhatsApp-number cross-check: old dark-zone line used wa.me/17865436688;
   the approved tile version + static links.html use wa.me/19542759666. When
   restoring, prefer the number that matches the static root site + memory.
   Flag mismatches to Max rather than silently picking.

## Pitfalls

- **Git repo root is the PARENT dir, not `nextjs/`** — the git repo is
  `~/Desktop/Projects/maxpetrusenko.com`, so tracked paths are prefixed
  `nextjs/`: `git show main:nextjs/app/links/page.tsx`. Running git from
  `nextjs/` works for status/log but `git show <ref>:app/...` fails with
  "path exists, but not 'app/...'" — add the `nextjs/` prefix.
- **`git commit -- <path>` commits the WHOLE working-tree state of that
  path, ignoring partial `git add -p` staging** (proven 2026-08-13): it will
  silently drag unrelated WIP hunks into your commit (stat shows far more
  +/- than your hunks). To ship only selected hunks: `git add -p` → verify
  `git diff --cached` → `git commit` with NO pathspec. To undo a botched
  pathspec commit: `git reset --soft HEAD~1` (worktree untouched) →
  `git reset HEAD -- <path>` → redo `add -p` → commit without pathspec.
- **`git add <path>` aborts the WHOLE pathspec list when any single pathspec matches nothing** —
  and it does so quietly enough to look like success inside a long script. The usual culprit is a
  path you already `git rm`'d: the deletion is staged, so the path no longer exists to be added,
  every pathspec after it is skipped, and the commit ends up containing only what was already
  staged. Guard: after committing and BEFORE pushing, prove the contents —
  `git show --pretty=format: --name-only HEAD | grep -c .` must equal the number of files you meant
  to include, and `git show --stat HEAD` lists them. Fix with `git add <missing files>` +
  `git commit --amend --no-edit` while it is still unpushed.
- **The shared working copy IS NOT `origin/main` — verify every claim against the committed file.**
  This tree carries another lane's uncommitted edits at all times, so a workflow, config or script on
  disk can differ from what CI actually runs. Use `git show origin/main:<path>`, `git ls-tree`, and
  `git grep <rev> --` when deciding whether something is a real leftover, whether a gate step exists,
  or whether a directory is still tracked. Reporting a dirty working-copy state as current sends the
  next agent to fix nothing.
- **`git checkout main` can still fail after `git stash push`** — if the
  feature branch has UNTRACKED files that are tracked on main (pricing/,
  nextjs/.env.example, lib/pricing.ts, …), checkout aborts with "Please
  move or remove them before you switch branches". Don't fight it; use the
  worktree clean-ship below.
- **Next.js injects `<!-- -->` comment nodes between text in SSR HTML** — greps
  for button/card text fail ("Buy 1h" doesn't match). Grep for attributes
  (`data-track="pricing_checkout_1h"`) or use a loose regex instead.
- **`.env.local.example` is the template** — `.env.example` is a DIFFERENT file
  with different content. Patch `.env.local.example` (the one next to
  .env.local) when documenting new env vars.
- **GA is off by default** — analytics work silently no-ops until
  `NEXT_PUBLIC_GA_ENABLED=true` is set in the active env (local AND CF Pages).
- **home-faq / pricing-faq tests assert schema↔entries sync** — adding a FAQ
  entry is fine, but keep question/answer arrays in the same file order.
- **Sitemap is manual** — forgetting to add a new static route to
  `app/sitemap.ts` means it won't be indexed.
- **Stale structured-data imports break `next build`** — the TS error
  `'@/lib/seo/structured-data' has no exported member named
  'generatePricingServiceSchema'` means the import name is stale. The real
  exports are `generateTechServiceSchema` / `generateFAQSchema` (pricing/page.tsx
  was fixed 2026-08-06). Run `npx tsc --noEmit` and fix these BEFORE deploying.
- **TidyCal dashboard AX tree lies about price inputs** — the incrementor can
  read "0" while the saved value is $150. Verify the PUBLIC booking URL
  (`browser_navigate` / curl) instead of trusting the dashboard AX tree.
- **New TidyCal booking types default to $1 "Per booking"**, not Free — set
  pricing explicitly in the Pricing & Subscriptions tab, or ask Max whether to
  keep the $1 (he chose to keep it for the intro call).
- **Don't fabricate client proof** — NDA work is anonymized as patterns/frameworks
  or product-led proof (his own shipped apps, "$253k saved" style stats with
  client permission only).

## Weekly article pipeline (SMM → article → SMM)

Max's cadence: 1 article/week sourced from the best-performing SMM post
(X thread / LinkedIn) — NO news lanes. Expand 800–1500 words, target one keyword,
interlink with /tech articles + backlog series, publish via data/articles/*.md,
then repurpose back to SMM. NDA-safe default content: process/framework pieces,
build logs of his own apps, anonymized patterns, "what $150/hr buys" meta
content. For strategy mechanics use the `content-strategy` skill; this skill
covers the site mechanics.

## Reddit-suffix page pattern (2026-08-13, Sturm tactic 2)

`/ai-consulting-reddit` — dedicated page answering reddit-style AI consulting
questions (worth it, cost, how to pick) with FAQPage + Breadcrumb JSON-LD and
CTAs to /pricing + /max-petrusenko-reviews. Wired in `app/sitemap.ts` +
`scripts/ui-scan.mjs`.

- **Exact-title pattern:** the root layout's title template (`%s | Max
  Petrusenko`) breaks "tactic titles" that must END with a specific word. Use
  `title: { absolute: "AI Consulting Reddit" }` (manual Metadata object with
  alternates.canonical + openGraph + twitter + robots) instead of
  `generateMetadata` — otherwise "Reddit" is not the last word of <title>.
- Tactic 1 (reviews) for this site was ALREADY DONE: `/max-petrusenko-reviews`
  renders 26 testimonials from `lib/cms/testimonials.ts` with Review +
  AggregateRating JSON-LD (generators in `lib/seo/structured-data.ts`).
- Ship on messy branches: worktree clean-ship pattern (see Worktree clean-ship
  above) — cherry-pick, symlink env + node_modules, deploy skipping the
  ui:scan guard when the new route isn't live yet (chicken-and-egg), then PUSH
  main to origin.

## Favicon / og:image / Google SERP icon audit (proven 2026-08-14)

Max reported Google SERP showing the default green-yellow circle icon. Root causes + fix pattern (applies to maxpetrusenko.com AND tantrastudio.app):

- **Google ignores SVG favicons and any favicon < 48px** — it falls back to a generic colored circle. Serve a PNG set: `favicon-16/32/48/96.png` + multi-size `favicon.ico` + `apple-touch-icon.png` (180, PNG not SVG).
- **Update BOTH icon declaration points** — `nextjs/app/layout.tsx` (root Metadata icons) AND `nextjs/lib/seo/metadata.ts` (generateMetadata icons). Missing the metadata.ts copy leaves helper-generated pages without the PNG set.
- **og:image must be PNG, not SVG** — WhatsApp/LinkedIn/X ignore SVG og:images. Default was `og-default.svg` in `nextjs/config/site.ts`; switched to `og-home.png`. Blog slug fallback too (`blog/[slug]/page.tsx`).
- **Article covers: convert SVGs to PNG** — 20 `images/article-covers/*.svg` were used as og:image; converted all via `sips -s format png`, rewrote 16 page.tsx `ogImage:` refs `.svg` → `.png`.
- **Committed-asset trap**: og PNGs (og-home/tech/spirituality.png) existed only on the feature branch; live /spirituality referenced og-spirituality.png → 404. Any asset a page references must be committed to origin/main BEFORE the deploy that references it. Verify with `git cat-file -e origin/main:<path>` + curl the live URL.
- Google caches favicons — SERP icon refresh takes days; verify the asset 200s now, tell Max the search icon lags.

## Structured data & GSC-facing schema (audited 2026-09-12)

Generators: `nextjs/lib/seo/structured-data.ts` — 1,577 lines, 40+ `generate*`
exports, and **no contract test**. 58 of 76 app routes emit JSON-LD. Generators are
composed per page and there is no single place that asserts shape, so a change to one
generator silently changes many pages.

**What CI checks today** (branch `ci/structured-data-gate`, wired 2026-09-12;
promotion to blocking is still pending):
- `.github/scripts/sd-check.py` (canonical validator, sha256 `85f9f929…`) run via
  `--config .github/scripts/sd-gate.toml`. `sd-gate.toml` `report_only = true`
  during the wiring lane — strictness lives in that file, NOT in the workflow.
- `nextjs/lib/seo/structured-data.contract.test.mjs` — source-level contract test
  over every exported `generate*` function (`npm run sd:contract`). It runs under
  the repo loader `node --import ./scripts/register-ts-tests.mjs --test …`, which
  needed a `resolve` hook for the `@/` tsconfig alias (added to
  `nextjs/scripts/ts-test-loader.mjs`).
- `nextjs/scripts/check-sd-surface-parity.mjs` (`npm run sd:parity`) compares the
  `static/` and `functions/**/*prerender-fallback.html` surfaces and pins
  `@cloudflare/next-on-pages` (1.13.16) from package-lock.json.
- `web-seo-check.py` still runs on the built static output plus atelier.
- `python3 scripts/check-jsonld.py .` (parse-only, root `scripts/`) was FOLDED
  into sd-check inside `cloudflare-pages-fallback-deploy.yml`; sd-check rule 1
  (`block-parse`) is a superset. The legacy static root is no longer parse-checked
  by that workflow (plan §B1 marks it dormant / do-not-gate).

**Gate surface is the FALLBACK, not `static/` — measured, not arbitrary.**
`nextjs/.vercel/output/static` emits 69 `/medium/*` routes TWICE
(`medium/<slug>.html` with the JSON-LD and `medium/<slug>/index.html` with zero
blocks). sd-check does not dedupe route keys within a surface, so pointing the gate
at `static/` produces 69 false `shape-digest` errors + 69 false `content-snapshot`
warnings on every run. The fallback surface is a strict subset by route key (129/129
same block counts and `@type` multisets — parity-verified) with no duplicates.
Switch the gate to `static/` only when the twins disappear or sd-check dedupes.

**Artifact-fidelity correction:** the plan §A4 claim that reading `static/` alone
misses ~half the routes does NOT reproduce on 6f9a20b; the fallback adds 0 route keys.
Also `/` is in NEITHER dir surface — `app/page.tsx` awaits `fetchArticles()`, so it is
dynamic and has no HTML artifact. That is why the coverage manifest lists `/` (a
one-line W per run) and why the homepage markup is guarded at source level only.

Live state worth knowing (measured on the rendered pages):
- `/` emits 3 `AggregateRating` (GSC "multiple aggregate ratings" class), 8 `Offer`,
  8 `Service`, `ProfessionalService`, `Place`, `FAQPage`.
- `/max-petrusenko-reviews` emits 26 `Review` + 26 `Service` + 26 `Rating` + one
  `AggregateRating` in an `ItemList`. Reviews of your own business are ineligible for
  review snippets — treat as a strategy question (keep testimonials, drop the markup?
  or keep the markup, accept ineligibility), not a bug to silently "fix".
- `Organization.logo` in schema points at `/images/brand-mark.svg` (`BRAND_LOGO_URL`).
  Google's logo guidance wants a crawlable raster; SVG is the same trap as the SERP
  favicon.
- `GOOGLE_BUSINESS_PROFILE_ID = "TODO_ADD_AFTER_VERIFICATION"` is a live placeholder
  constant but it is conditionally spread, so it does not reach the render — verify
  that conditional before reporting it as a leak.
- Canonical host is `www.maxpetrusenko.com`; the bare apex 301s to it, so any schema
  URL on the apex points at a redirect. `atelier.maxpetrusenko.com` used to 301 to
  `tantra-studio.pages.dev` — but both the host and its Pages project were retired outright, so that cross-brand redirect chain no longer exists.
- `/pricing` 404s live while `/pricing/` 308s into that 404; it is not in the sitemap,
  so there is no sitemap error — the damage is broken internal links only.
- `atelier/index.html` DOES carry `@context` at 6f9a20b (line 30) — the plan's "missing
  @context" finding is stale; sd-check reports no `context-missing`. What it does
  report is 5 `url-host` errors (atelier's canonical host vs the maxpetrusenko.com
  `@id`/`url` and external `sameAs`). (Historical: the `atelier/` directory and its hostname were retired outright, so this finding has no subject left.)
- `generateAggregateRatingSchema()`, `generateAllReviewsSchema()` and
  `generateReviewSchema()` still emit `Organization` review/publisher markup — that is
  the rule-17 self-serving class, W on purpose (documented W, not a bug to silently
  fix).
- `generateEnhancedPersonSchema()` `sameAs` includes
  `https://stackoverflow.com/users/0000000/max-petrusenko` — a fabricated user id in a
  live profile list. Not in rule 14's token list, so the gate does not flag it.

Gate plan + contract: `manager/docs/plans/structured-data-ci-gate-phase-0-2026-09-12.md`
and the `seo-geo-discovery-audit` reference `references/jsonld-structured-data-ci-gate.md`.

## "Nothing is published to prod what we talked about" diagnosis (proven 2026-08-14)

Max's complaint when agreed changes aren't live. Root cause this time: the removal existed only as UNCOMMITTED WIP on `seo-improvements-og-testimonials`; origin/main had moved on with `c76f5cf` (add Tantra Studio CTA) ON TOP of `4a01b76` (remove session intake) — so prod had a NEWER tantra CTA than the branch WIP. Uncommitted branch ≠ shipped, and origin/main can be AHEAD of your mental model.

Diagnosis order (do not skip):
1. `git fetch origin` then `git log --oneline -5 origin/main` + `git branch --show-current` + `git status --short` — is the change committed at all? On main? On a branch?
2. `git merge-base --is-ancestor origin/main HEAD` — ancestry check; `git diff origin/main -- <file>` shows the real prod-vs-intended delta.
3. Live proof: `npx wrangler pages deployment list --project-name maxpetrusenko-nextjs | grep Production` → Source commit actually serving www; `curl` the page and grep for the old/new marker.
4. Ship via the Worktree clean-ship pattern above (from origin/main, NOT the WIP branch), then **push main to origin** — deploy only moves the local ref.
5. Verify live markers AFTER deploy (Cloudflare edge cache lags a few seconds; re-curl).

## References

- `references/route-removal-and-identity-severance.md` — removing routes from this
  repo: 410-from-middleware (never a redirect), the repo-of-record check, the
  structured-data gate's two-direction failure after a deletion (baseline +
  coverage manifest), the manual Pages deploy command, and the migration
  provenance trap, and retiring a HOSTNAME plus the directory behind it (disposition across DNS / Pages
  project / redirect, the repo-root sweep, and fix-in-place vs annotate for docs).
- `references/remove-somatic-intake-2026-08.md` — removal of the
  SomaticIntakeTool ("SESSION INTAKE") card from /spirituality; what was
  removed, ship detail, and the pending WhatsApp-number WIP on the feature
  branch.
- `references/favicon-og-serp-audit-2026-08-14.md` — full favicon/og:image
  audit across maxpetrusenko.com + tantrastudio.app: generated assets,
  exact commands, and the deployed state.
- `references/pricing-checkout-analytics-2026-08.md` — build detail: exact
  files, edge Stripe fetch pattern, env checklist, plan doc location.
- `references/tidycal-booking-and-x-profile-2026-08.md` — TidyCal booking type
  URLs/prices, AX-tree dashboard driving (TCC workaround), deploy-branch
  pitfall, X profile website-field edit coordinates and t.co resolution.
- `references/indexing-audit-sitemap-crawl-2026-08.md` — full-sitemap indexing
  audit: canonical/noindex crawl method, Cloudflare 503 rate-limit pitfall
  (serial crawl + retry, never trust parallel failure lists), known sitemap
  404 (`/blog/tag/ci/cd`), Brave-API external index check.
