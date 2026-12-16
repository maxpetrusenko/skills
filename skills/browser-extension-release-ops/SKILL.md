---
name: browser-extension-release-ops
description: Use when shipping or verifying a published extension.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [chrome-web-store, extension, release, artifact-verification, customer-support]
    related_skills: [external-state-invariant-gates, customer-support-ops, parallel-lane-tracking]
---

# Browser extension release ops

Use when fixing or shipping something in a published Chrome extension, or when a customer reports a
defect that only exists in the released build.

## The governing rule

The store listing version is the only truth about what users run. A clean repo, a green suite and a
zip on disk prove nothing — the released build can be older than every commit, and an uncommitted fix
in a lane's working tree is invisible to every release. Reproduce the customer's version first; only
then decide whether the code is even broken.

## Procedure

1. **Establish the released version.** Read the listing page with a rendering client and take the
   `Version` + `Updated` fields (the page is JS-rendered; `curl` can return 0 bytes). The extension id
   usually lives in the secrets store, not the repo. An update-check endpoint is not a version reader —
   it answers `noupdate` with no version string when you claim a version you already have.
2. **Decide whether the fix is actually released.** `git show HEAD:<path> | grep <bad-value>` (does the
   repo still ship it?), `git status --porcelain <path>` (is the fix only in a dirty tree?),
   `git log --oneline -S'<bad-value>' --all -- <ext-dir>` (which commits added/removed it).
3. **Commit the fix on its own narrow-paths commit**, then commit the guard test that greps the shipping
   files for the retired value. An untracked guard test protects nothing.
4. **Bump the manifest version above the published one** — the store rejects a version it already has and
   silently keeps serving the old build.
5. **Build the artifact from a CLEAN tree, never the working tree.** Prefer the repo's own packaging
   script (`npm run package:extension` → `scripts/package-extension.mjs`). When the repo has none, clone
   or worktree at the fix commit and package there — from inside the extension dir so `manifest.json`
   lands at the ZIP ROOT (the store rejects a zip whose root is a folder), excluding repo junk with
   `zip -r -X <out>.zip . -x '<junk>' -x '.DS_Store'`. A dirty working tree carries every lane's
   unfinished edit into the upload: a package built from one shipped a 202-line background refactor
   nobody had reviewed, and the only reason it was caught is that the commit was diffed afterwards.
6. **Verify the artifact before it is uploaded.** Unzip to a temp dir and assert: manifest version, the
   user-facing links, `host_permissions` (canonical domain present, retired domain absent), and zero
   occurrences of any dead host across the whole tree. **Run the guard's assertions against the
   EXTRACTED files, never against the repo:** a guard test that greps the working tree can be green only
   because the fix is an uncommitted edit, and the clean build still ships the defect — that is how a
   dead domain survived in the share-tweet text of a "passing" tree. Count the canonical domain per file
   the guard names too, so "canonical present" is a measured fact rather than an assumption.
7. **Publish.** The store dashboard sits behind the owner's Google account and there are usually no store
   API credentials on the box, so the upload is either the owner's two-minute drag or an agent driving
   the owner's logged-in browser over CDP — a public publish needs their explicit OK, ask first. Offer the
   one-time OAuth setup (Web Store API / `chrome-webstore-upload`) when releases will repeat.
8. **Close the customer loop**: reply in-thread with the version answer and when the fix ships — see
   `customer-support-ops` step 6 for the send + delivery-proof recipe. The reply goes out before the
   upload only because a person is waiting; the fix is not done until step 7 lands.

## Verifying a release candidate before it ships

Run the repo's own suite, but check what it talks to first. The unfollow-x Playwright suite
(`npx playwright test` from the worktree root, `PLAYWRIGHT_SKIP_WEBSERVER=1` against a running
`npm run dev` in `mass-unfollow-website/`) writes to **production** by default: the subscriber spec
loads `SUPABASE_SERVICE_KEY` out of `.env` and inserts/deletes marker rows in the live table, and the
licensing spec POSTs the live `track-usage` endpoint. Point those at a dead port to keep the run
read-only:

```sh
PLAYWRIGHT_SKIP_WEBSERVER=1 SUPABASE_URL=http://127.0.0.1:9 SUPABASE_SERVICE_KEY=sandbox \
  LICENSING_BASE_URL=http://127.0.0.1:9 npx playwright test
```

The only failures then are the live-network tests, which is the honest result — say which tests and why
in the report rather than running the suite against production to get a nicer number.

A migration file that calls itself the live table's source of truth is not evidence the live table is
safe: grep it for `enable row level security` before believing the row-level protection exists, and prove
anon exposure read-only with `HEAD /rest/v1/<table>?select=id&limit=0` (200 means the public key reaches
it). Enabling RLS with no policies costs nothing when the functions use the service key, which bypasses
it — that is a one-line fix, but applying it live is a production write and belongs to the owner.

## Permission and config drift

Point the API base, `homepage_url`, `host_permissions` and every in-popup link at the same canonical
domain. A single stale host permission breaks license validation silently (the request is blocked, the
UI just looks stuck), and a retired domain left in `host_permissions` keeps the dead host in the manifest
reviewers see.

## Review prompts (product)

Ask for a rating **after** value is delivered and **after** the reported bug is fixed: an in-extension
prompt following a successful cleanup, or a follow-up email about a week after a user's first large
cleanup. Never in the same message that acknowledges a bug they just reported — that is how a happy user
turns into a three-star review. Bundling the prompt into an imminent upload is cheaper than forcing a
second store update.

Gate it in code so it cannot fire at a bad moment: only after a run that completed **and** unfollowed a
meaningful count (15+), at most once per install keyed on a storage flag written BEFORE the prompt is
shown, dismissible, and carrying a support escape hatch so an unhappy user has somewhere to go that is
not a one-star review. Wire it to the run's completion event, not to install or to a settings change.

## Store reviews and ratings

- **There is no dispute path — reply is the mechanism.** The public reviews page offers exactly one
  recourse, "Report illegal content"; a negative review that is factually right about the product cannot
  be flagged away, and attempting it reads as retaliation. Developer replies DO exist on Chrome Web
  Store, so the play is reply + fix. Read the listing's own `/reviews` URL with a rendering client
  (the page is JS-built) and list reviewers, dates, and any developer reply already posted before
  drafting anything.
- **Root-cause every negative review in code before writing a word of reply.** A "you claim X and X does
  nothing" review is usually an entitlement mismatch: the control exists but sits inside the paid-only
  block (`#advancedSettings`), whose inputs `setAdvancedAccess(false)` disables, while the store copy
  advertises the feature unqualified. Check the second-order cause too — a feature that silently no-ops
  when its data lookup fails (an unknown last-activity value returns "keep"), so even a paying user sees
  nothing happen. Name both causes in the reply and in the fix list.
- **Fix the copy and the label, not the reviewer.** State in the listing and on the site which filters
  are paid, and mark the locked control as paid in the UI; the "it's bait to make you subscribe" reading
  disappears at the source. Reply shape: concede the specific mismatch, name the fix and that it is
  coming, offer the trial — never argue the review is unfair.
- **Ratings from household or team accounts are a policy risk to the listing, not a head start.**
  Ratings left by family or staff breach store policy and are exactly what gets a listing penalized.
  Never solicit ratings from family or teammates, leave existing ones alone rather than drawing
  attention to them, and treat real-user prompts as the only sustainable score.
- **The public developer name is the Google account display name**, set in the dashboard and not in the
  code: a repo-wide attribution removal does not touch it. List it as a residual and name where it
  changes instead of implying the surface is clean.

## The store listing is a ranking asset, not just a download page

The listing competes for the product's own commercial queries and routinely outranks the website for them:
measured on `mass unfollow twitter extension`, the #2 and #3 slots were held by listings with 250 and 5
users while a 110-post site sat at #4, and the owner's own listing held #1 for the head term. Two
consequences that change priorities:

- **Listing title, description and keyword copy are SEO surface with zero test coverage.** On the commercial
  cluster this is usually higher yield than another batch of blog posts, and it is one dashboard edit.
- **Rating count and score are commercial inputs, not vanity.** A listing at 3.5 stars / 4 ratings loses the
  click to a leader at 4.2 stars / 181 even when it wins the slot — which is what makes the review prompt
  worth shipping, and why it gets bundled into the next upload instead of waiting for a dedicated release.

Track the listing as a release surface alongside the artifact: version, `Updated` date, rating count, user
count. Those four move for users and for search at the same time.

## Pitfalls

- Shipping a new build while the listing description, screenshots and support URL still describe the old
  one; the listing is customer-facing surface that no test covers.
- Treating a built zip as a published version: the artifact on disk and the version the store serves are
  different facts, and only the second one is what users experience. Re-read the listing's `Version` +
  `Updated` after any upload attempt before telling anyone the fix is live.
- Reading a customer report as a bug in your code when the installed build predates the fix by months —
  check the version history before debugging anything.
- Deleting a stale-copy or host-permission test because it "fails on main"; fix its expectation against
  the shipped artifact instead.
- **A route stub that mocks ONE API base while the code tries several is a false green.** When the
  extension resolves against an ordered base list (`API_BASE_URLS = ['https://<domain>/...',
  'https://<site>.netlify.app/...']`), stubbing only the fallback URL means the primary is still called
  for real: it answers `invalid license` in CI, the assertion fails, and the stub never fired. Route a
  PATTERN covering every base (`/https:\/\/unfollow-x\.(com|netlify\.app)\/\.netlify\/functions\/verify-license/`),
  and after any domain or API-base move grep the test tree for the retired host — the code and its tests
  are migrated by different passes and the test is the half that silently stops exercising anything.
- **A spec gated behind an env flag only runs when CI sets it.** `test.skip(!shouldRunExtensionTests())`
  is right for keeping a headed browser out of a default run, but the workflow must set the flag
  explicitly, or the suite is skipped forever and rots (an env-gated license spec sat unexecuted long
  enough for a base-URL migration to make it permanently red). Put the gated specs in their own CI step
  with the flag set, under `xvfb-run` on Linux, and treat "passed locally" as no evidence at all.
- **Keep the prompt's gating rules in a module free of `chrome.*` calls.** Pure predicates
  (`shouldAskForRating({ totalUnfollows, alreadyAsked })`), the storage key, and the store/support URLs in
  `popup/modules/rating-prompt.js` let the rules be unit tested in seconds and stop the DOM glue from being
  the only place the "once per install, 15+ unfollows" contract exists. The popup imports them; the test
  imports the module. Driving the popup end to end proves the wiring, not the rules.

For the Playwright recipe that drives the real popup — unpacked extension load, service-worker messaging,
unit-testing a plain-`.js` ESM module from Node, and the CI flags that make it deterministic — see
`references/extension-testing-playwright.md`.
