# Marketing-site CI gates and the false-green trap

Read when: pushing anything under `site/**` in the TantraStudio repo, or when a site deploy
seems to have "succeeded" but did not ship.

## The gates `publish-site.yml` runs (all must pass)

```bash
cd /tmp/<your-worktree>   # cut from origin/main - the shared tree sits commits behind
python3 site-tools/validate-site.py              # blog wiring, sitemap->file (ONE direction), team members, chat.js presence
python3 site-tools/check-html-structure.py       # no block element nested inside a heading
python3 site-tools/check-links.py                # every local href resolves
python3 site-tools/check-analytics-wiring.py     # analytics.js declared BEFORE chat.js; real phc_ key; no ab-test.js
python3 site-tools/check-jsonld.py site          # every ld+json block parses
python3 site-tools/check-card-pricing.py         # no visible price off the pricing/product pages
python3 site-tools/gen-pricing.py --check        # /pricing + the llms.txt price bullet match site/data/pricing.json
python3 site-tools/gen-sitemap.py --check         # committed sitemap.xml matches the generator's CORE + blog scan
python3 site-tools/gen-reviews.py --check         # /reviews matches site/data/reviews.json
python3 site-tools/bump-asset-versions.py --check # a changed asset with an unchanged ?v= fails here
python3 site-tools/check-courses-nav.py           # the generated Courses dropdown on every page
python3 site-tools/test-courses-generator.py      # proof harnesses for the two generators
python3 site-tools/test-reviews-generator.py
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml   # structured data — ENFORCING (report_only=false); every sitemap route needs a baseline
```

Plus the browser job (`mobile-nav-test`), which runs on PR/nightly/dispatch and not on push.

**Do not trust a gate list in a skill — enumerate the gates from the workflow that will grade you:**
`grep -n 'run: python3' .github/workflows/publish-site.yml`. New checks land there regularly (the
`gen-*.py --check` family, `check-html-structure.py`, `check-links.py`), and a stale list
green-lights a push that lands red.

**A new GENERATED surface adds its own check to that workflow in the same change.** Page families
whose content repeats per page (pricing, calendar listings, courses, reviews, group-offering pages)
are rendered from `site/data/<thing>.json` by `site-tools/gen-<thing>.py` into `GEN:<THING>-*` marked
regions, with `--check` wired into CI. The route also needs its `CORE` tuple in `gen-sitemap.py` (see
the sitemap trap below) and its generator must scan its own output for a price-shaped token before
writing. And remember what no gate covers: `validate-site.py` cross-checks sitemap → file in ONE
direction only, so a page that is in no sitemap and no nav passes everything and stays invisible.

`playwright.static.config.ts` runs 5 specs over EVERY html page: `mobile-nav`, `nav-submenus`,
`nav-behavior`, `video-hero`, `pricing-privacy`. Both `pricing-privacy.spec.ts` and
`check-card-pricing.py` hold an exemption list; a new fixed-price product page must be added to
BOTH or the deploy gate fails (see `tantrastudio-app` → `references/shibari-course-page.md`).

## The false-green trap

`publish-site.yml`'s browser job does:

```yaml
pnpm exec playwright test --config=playwright.static.config.ts 2>&1 | tail -40
```

A pipeline's exit status is the LAST command's, so this step's exit code is `tail`'s — always 0.
The job reports **success even when tests fail**, and no `set -o pipefail` is in effect. CI has
never actually enforced the browser suite.

The three failures that were hiding behind it are all fixed (2026-09-10), but each one taught the
rule that matters more than the fix:

- `mobile-nav` failed on all 18 `/team/zarya*` pages, and the FIRST diagnosis was wrong — worth
  reading when a spec hangs rather than asserts. The Zarya header is fine: two standard `.nav-drop`
  accordions, hamburger adds `nav-open`, submenu renders unclipped, nav opacity reaches 1 in ~400ms,
  all verified in a real browser. Two separate spec bugs were stacked:
  1. The practice dropdown was located by the English label (`{ hasText: "Practice" }`) while the
     localized pages translate it (ru: "Практика"). Assert on structure, not English copy — the
     spec's own comment already said the first dropdown is the practice menu in every locale.
     Fixing this alone changed NOTHING (still 18 failed); it is necessary but was not the cause.
  2. The real cause: the chat step guards with `if (await chat.count())`. The Zarya pages render the
     FAB and hide it (0x0) while the nav is open, and clicking a 0x0 element never becomes
     actionable — so `await chat.click()` waited out the whole 30s test budget on every one of the
     18 pages (18 x 30s = the entire failure set). Gate on `await chat.isVisible()` and bound the
     click (`{ timeout: 3000 }`): 18 passed in 25s. **A spec that HANGS is a spec-bug signal; a
     guard on `count()` when you meant "can be interacted with" is unclickable-element bait.**
  Lesson: when a browser test times out, read `.last-run.json` (`{"status","failedTests"}`) and the
  per-failure `test-results/*/error-context.md` (assertion + page snapshot) instead of inferring the
  cause from a piped summary — `tail` also hides Playwright's own exit code.
- `mobile-nav` + `nav-submenus` failed on `/terms`: `site/terms.html` existed on disk but was
  **untracked**, so it was absent from a CI checkout and 404'd there while working locally. Note the
  inverse too: on `origin/main`, 4 pages already linked `/terms` from their nav/footer while the file
  had never been committed — a live 404 in production that no gate could see before `check-links.py`.
  Committing the page + adding it to the sitemap (one curated line, see below) fixed both.
- `pricing-privacy` failed on the same 18 Zarya pages because the browser spec carried no
  exemption for them while `check-card-pricing.py` did. Max approved her public package prices with
  the $50 markup, so the python exemption is the correct one — mirror it into the browser spec.
  Prove that fix by running just that spec in the clone: it goes from `18 failed / 205 passed` to
  `218 passed / 0 failed`.

**A gate whose regex is wrong is worse than no gate.** `check-analytics-wiring.py`'s
`SCRIPT_SRC_RE` required the `src` value to END in `.js`, so every cache-busted tag
(`chat.js?v=3`) was skipped — and the whole rest of the site uses those. Rule 2c therefore never
fired while **84 of 112 pages** declared `chat.js` before `analytics.js` and silently dropped the
concierge's init-time events. When you add a check, prove it fires: unit-test the regex against a
real tag from the site (`?v=` included) and against a synthetic violation before trusting a green
run. Scan with an independent script, not the gate you just wrote.

**A gate that only fires on ONE shape of a bug is still a false green.** `check-analytics-wiring.py`'s
third rule flags a PostHog snippet that is present but carries a placeholder key — so a page with **no
PostHog snippet at all** passes it silently, and CI prints `ANALYTICS-WIRING OK — 112 pages clean`
while the site's money pages record nothing. Verified with `curl -s <url> | grep -c posthog`:
`/sessions/tantra-online-course`, `/sessions/shibari` and `/sessions/shibari-guide` all return **0**,
while `/` and other marketing pages return 3. `site/assets/analytics.js` sends only
`if (window.posthog && typeof window.posthog.capture === 'function')` — with no snippet, every
pageview and `data-track` click goes into an in-memory array and is dropped. Rule: after adding or
editing any page under `site/**`, check it explicitly with `grep -c posthog` (expect >= 2) and never
read a green analytics-wiring run as proof the page is measured. A page that takes money must be
measured before any traffic is spent on it.

**A capture form is not capture until its endpoint exists.** `site/sessions/shibari-guide.html`
renders a real email form whose `MAGNET_ENDPOINT` posts to `/api/public/course/lead` — an endpoint
that was never built. Verified: `curl -X POST https://app.tantrastudio.app/api/public/course/lead`
returns **404**, so the typed address is discarded and the visitor is handed to WhatsApp. The same
file's copy promises "unsubscribe anytime with one tap" while the repo implements no unsubscribe at
all. Before believing a capture surface works, POST to its endpoint and read the status; grep for
`unsubscribe` / `List-Unsubscribe` before telling Max a list is sendable. Check the inverse too — the
repo also has live endpoints with no UI wired to them (`POST /api/public/waitlist`).

Deliberate holding pattern: adding `set -o pipefail` to the browser step NOW converts a false green
into a blocked deploy. Sequence it: fix the real failures (above), get the full static suite green in
a clean clone, and only then harden the workflow — otherwise the first honest run red-lights every
site push.

## How to push site work without sweeping other lanes' WIP

The working tree normally carries other agents' uncommitted edits (`site/sessions.html`,
`site/sessions/tantra-online-course.html`, `site/llms.txt`, `src/**`, `app/**`), and
`publish-site.yml` deploys from a **clean git checkout** — so anything uncommitted is silently
dropped, and anything committed by mistake ships. Pattern that never touches the shared tree:

```bash
git clone --quiet --no-hardlinks ~/Desktop/Projects/tantraStudio /tmp/tantra-ship
cd /tmp/tantra-ship
git remote set-url origin https://github.com/maxpetrusenko/TantraStudio.git
git fetch origin main && git rebase origin/main      # local HEAD is usually behind
# copy ONLY your files in, re-run the gates above, commit, then:
git push origin HEAD:main
```

The clone needs `node_modules` for playwright only; symlink it from the main repo. Verify the
pushed deploy against production with `curl`, never by trusting the commit or the workflow status.

**Copy nothing but binaries from the shared tree.** `cp`-ing files into the clone carries whatever
that lane had half-written, and it is invisible until you read the diff: one such commit swept in a
full redesign of `sessions/tantra-online-course.html` (+503 lines), copy rewrites on 12 marketing
pages, `chat.css?v=2`→`?v=3` bumps and every `/terms` footer link. Instead: `git reset --hard
origin/main` inside the clone (main moves — another lane pushed while the work was in flight), then
re-apply your own edits programmatically and range-check them: the intended line-level swap should
show ~2 changed lines per page, so scan every changed file with `git diff` and flag any hunk that
isn't yours before committing. Rebuild from `origin/main` rather than trying to un-sweep a commit.

## No structured data without the facts

`Event` markup needs a real `startDate` and `location`. Until a date is confirmed, an offering page
uses `CollectionPage`/`ItemList` (hub), `WebPage` and `FAQPage` (detail) — an `Event` block carrying
invented or placeholder dates is the same defect class as the placeholder `Review` /
`aggregateRating` markup that once shipped live on `/reviews` and `/trust`, and the whole rich-result
surface it touches is ineligible until it goes. Grep every site change for the placeholder literals
(`YYYY-MM-DD`, `2026-MM-DD`, `PLACEHOLDER`, `Replace with`, `First name`) before claiming markup is
wired. The structured-data gate enforces COVERAGE, not truth: every route in `site/sitemap.xml` must have a
baseline entry (next section), while a plausible-looking invented date passes it untouched —
domain-level fabrication is on the reviewer.

## Two traps in the repo's own tooling

- **`site-tools/gen-sitemap.py` owns the committed `site/sitemap.xml` — the old "hand-edit only,
  never regenerate" rule is dead.** `publish-site.yml` runs `gen-sitemap.py --check`, and the curated
  routes were folded INTO its `CORE` list (shibari cluster, `/team/zarya*`, city guides, pricing,
  calendar), so a hand-added `<url>` line with no `CORE` tuple fails `--check` on the next run and is
  deleted outright by the next `--write`. Adding a page means: add the `(path, changefreq, priority)`
  tuple to `CORE`, run `python3 site-tools/gen-sitemap.py --write`, diff the URL set BOTH ways (your
  route added, nothing lost), then `--check` (expect in-sync) — and stage only `site/sitemap.xml`
  plus the generator, never `git add -A`.

## The second false signal: a deploy that reports "success" by never running

`publish-site.yml` had `concurrency: {group: publish-site-<ref>, cancel-in-progress: true}`. With
several lanes pushing to `main`, every push cancelled the in-flight site run, so nothing deployed:
four consecutive runs showed `completed/cancelled` and production sat **two deploys behind**
(still serving an old hero video and a 404 social card while `main` looked fully fixed).
Committed work is not shipped work — and a green `main` plus a stale site is the hardest shape to
notice, because every gate you run locally passes.

How to tell: `gh run list --limit 10` and look for `cancelled` on `Publish Marketing Site`; then
`curl` the live page for a string only your commit introduced (`?v=3`, a new og:image path). Do that
before claiming anything is live. Now serialised (`cancel-in-progress: false`), so the newest run
finishes and deploys last; a manual `gh workflow run publish-site.yml --ref main` also works.

Corollary: a new gate added to the publish job can block the deploy. `check-links.py` did exactly
that when another lane's revert re-introduced 7 dead routes — the fix was a 2-line href remap, and
it had to land before the site would ship again.

## Two ways a verified fix still does not ship

1. **Files left uncommitted in the clone.** `git add <one directory>` stages only that directory;
   every other file copied into the clone stays modified/untracked. The local tree then reads as
   fixed while the pushed artifact is partial — the shape that ships a half-fix and leaves CI
   failing on the exact symptom you believed you had cleared. After committing, run
   `git status --short` and `git show --stat HEAD` and confirm the committed file set equals the
   intended set before calling anything done.
2. **A rejected push read as success.** `main` moves while you work, so `git push origin HEAD:main`
   can be refused as non-fast-forward. Read the push's own output (`<old>..<new> HEAD -> main`) —
   `git rev-parse HEAD` prints your LOCAL sha and looks the same whether or not the push landed.
   Recover with `git fetch origin main && git rebase origin/main`, re-run the python gates, push
   again, then confirm the remote advanced with `git ls-remote origin main`.
3. **Nothing independent looked at production afterwards.** Your own final check re-reads the
   strings you already believed in. Dispatch a read-only verification lane that is told to falsify
   the work, given the pushed commit SHAs and the claim list (page states, links, schema, CI
   conclusion), and required to answer with commands plus raw output. Keep it read-only (no edits,
   no commits, no deploy) so it cannot paper over what it finds. That brief is what surfaced a
   partial commit, a CI job reporting success while its log said `38 failed`, and leftover template
   tokens on a sibling page — none of which the author-side check would have caught.

## The two checks that block a site deploy while every other gate is green

Both are steps in `publish-site.yml`'s deploy job, neither is covered by the `--check` set you run
locally, and a failure means the site does NOT publish. Run them before any push that adds pages or
touches shared chrome.

**1. A sitewide nav/footer edit must be mirrored into the generator that OWNS those pages.**
`gen-courses.py` re-renders the entire Practice nav-drop and the footer Practice column on the three
pages it owns — `site/courses.html`, `site/sessions/tantra-guide.html`,
`site/sessions/shibari-guide.html` — from `site-tools/courses-templates/courses-page.html.tmpl` and
`magnet-page.html.tmpl`. Editing those three as hand-written HTML (the obvious way to do a ~130-page
nav sweep) makes the generator report drift, fails the `Prove the courses generator` step, and blocks
the deploy; the next regeneration then silently DROPS the entry, which is the "feature I added got
removed" class. Land every sitewide chrome change in those two templates as well, then prove it:

```bash
python3 site-tools/gen-courses.py --check           # expect OK / in sync
python3 site-tools/test-courses-generator.py        # the step that fails in CI: expect COURSES GENERATOR PROOF: OK
python3 site-tools/check-courses-nav.py             # NOT sufficient — it only inspects the Courses dropdown
```

**2. Every new route needs a structured-data baseline entry.** `sd-check.py` runs with
`report_only = false` and `coverage_manifest = ../../site/sitemap.xml`, so each route the sitemap
lists must have a baseline in `tests/fixtures/sd-baseline/tantra/`. A new page is an error-band
`coverage` finding (`coverage-manifest route has no baseline entry`), exit non-zero, deploy blocked —
one per route, so a hub plus four city pages plus an article is six errors.

```bash
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --update-baseline
git status --porcelain tests/fixtures/sd-baseline/  # one new <route>.json per route, plus _index.json
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml   # expect summary: error=0
```

Baseline filenames are the route path with `/` → `__` (`jams__koh-phangan.json`), bare for a
top-level route (`jams.json`, `blog__what-is-tantra-jam.json`). **Commit the regenerated
`_index.json` with them** — it is not bookkeeping: restoring the old index brings every error back
(measured), while `--update-baseline` adds only the missing routes, so the diff stays small.

## New page names: the file name IS the canonical

Cloudflare Pages maps `/blog/x` → `site/blog/x.html`, so a file named for one slug while its
`<link rel="canonical">` (and every inbound link) names another is served at the wrong URL and 404s
at the canonical. `check-links.py` resolves `/blog/X` → `site/blog/X.html`, so the mismatch is either
a dead link in the gate or a live 404 — both shipped by the same mistake. Write the canonical first,
name the file after it, and after any rename grep the tree for the other spelling down to zero hits
(the harness's own notes and the wiring notes count too, or the next lane re-adds the stale slug).

## Reading a run, and a deploy that is merely QUEUED

The deploy job shares one self-hosted runner (`mini-tantra`) with every other tantra job, so a push
can sit minutes behind a sibling lane's app gates while production stays untouched — that is a queue,
not a broken deploy, and re-pushing makes it worse. Read the runner's own log for the live job and
its verdict:

```bash
ssh mini 'L=$(ls -t ~/actions-runner/_diag/Worker_*.log | head -1); grep -a -E "jobDisplayName|Job result" "$L"'
```

For the run result itself, query the API from the mini (the runner's host reaches it), reading the
token in place from `~/.config/gh/hosts.yml` and never printing it — list runs, then the failing job's
`steps` to name the exact failing step, instead of inferring from the build's red X. The manual
deploy fallback needs no Doppler token on this Mac: `npx wrangler whoami` shows OAuth with
`pages (write)` on the tantra account, so
`CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 npx wrangler pages deploy site --project-name=tantra-studio --branch=main`
publishes the current tree (from the repo root, so `functions/` is bundled) and a later
push-triggered run re-ties the deployment to a commit.
