# Practitioner profile, submission, and review

Subsystem map, the traps that cost time, and the recipes that work. Read this before touching any
practitioner-facing page, the profile record, the approval queue, or the practitioner mail.

## Which route is which — and which one Max wants

| Route | Component | Who it is for |
| --- | --- | --- |
| `/practitioners` | `app/practitioners/practitioners-client.tsx` roster | studio (search, invite, pick) |
| `/practitioners/<id>` | same file, workspace view | studio: Profile / Services / Calendar / Payouts, plain `Save` writes the record |
| `/practitioners/self` | `app/practitioners/self/page.tsx` → `ZaryaTemplate` (`team-self-profile.tsx` only for the invite panel) | practitioner: THE page — public template with per-block edit buttons, submit and make-public |
| `/practitioners/profile` | `app/practitioners/profile/{page,zarya-template}.tsx` | the same template on a second route (static segment, wins over `[practitionerId]`) |
| `/practitioners/public-page` | `app/practitioners/public-page/{page,editor-client}.tsx` | the form-card field editor — the page NAMED public page |
| `/approvals` | `app/approvals/approvals-client.tsx` | studio: chat drafts, WhatsApp teacher onboarding, profile submissions |
| `/approvals/<practitionerId>` | `app/approvals/[practitionerId]/review-client.tsx` | studio: the decision page for one submitted revision |

Standing preference (Max): **the practitioner's own surface is the approved public page rebuilt 1:1, not the
tabbed form editor.** What he rejected was the four-tab editor, never a route: the template with per-block
edit buttons IS the practitioner page, and it serves both `/practitioners/self` (where he wants everything,
submit and make-public included) and `/practitioners/profile`; the form cards are the page named public
page. The studio workspace shell is the studio's. Before rebuilding any practitioner page, confirm which of
the three he means — building the wrong one is a wasted slice.
`/practitioners/profile` now EXISTS as a static segment, so it wins over the dynamic `[practitionerId]`
workspace route (confirmed in the build route table). Consequence to state rather than discover: a
practitioner literally id'd `profile` would change meaning, and any new static child of
`/practitioners/` shadows an id of the same name.

The built page, section by section, because the shape is the spec: one card for name/bio/practices,
one for cities and languages, one for the photo, one per service, one for the public toggle. Fields
that matter to Max specifically — **the profile photo is a click-to-upload button, never a URL field**;
**cities and languages are TYPE-AHEAD fields, not pick-only lists** (the first build shipped pick-only
lists and he corrected it: "i want type box + autofill and when selected it saves") — languages filter
`lib/profile-options.ts` and still accept a value the list lacks, cities go through the real
`/api/geo/cities` lookup, picked values render as removable chips, and the chosen cities are written to
the operational `locations[]`, NOT to the single public `location.city`; each service carries name,
short description, full description, optional price, currency, price basis, a "show this price
publicly" checkbox, its own `visibility` and its own image/video upload. Two actions only: `Save draft only` and `Save and submit for review`. The public
toggle is OFF by default and turning it ON submits for review — it does not publish, so never label it
"publish".

Wiring: GET `PUT/POST /api/practitioner-profile/self?practitionerId=<id>` for load/save/submit,
`PATCH /api/practitioners/<id>/availability` for the city selection, and the multipart asset route for
both the profile photo and per-service media (pass the service id as `offeringId`).
**Do not make the "which practitioner am I" probe fatal.** `GET /api/practitioner-profile/self` with no
id legitimately FORBIDS for a studio/admin session, and a `Promise.all` that hard-fails on it takes the
whole page down with `forbidden` — the exact shape Max hits when he opens a profile by id while signed in
as the studio. When an id is in the URL, skip the probe or catch it.

## The page template, the owner's own upload, and real cities

**The template is the site's own markup, copied — never re-drawn from a description.** When Max says "the
template that's on the right for zarya, 1:1, with an edit button near each block": copy
`site/team/<slug>.html` plus `site/team/<slug>/<slug>.css` into the app, keep the class names and the
section order, and render the practitioner's draft into that skeleton. The site markup IS the spec.
**The one required CSS change:** the site scopes its theme variables to `body.zarya-page`, and inside the
app the template renders in a wrapper element, so that selector can never match — change it to
`.zarya-page` and put that class on the wrapper, or every `--zarya-*` variable resolves to nothing and the
whole page renders unstyled with no error.

| Block | Editable | Fields |
| --- | --- | --- |
| hero: breadcrumb, kicker, h1, lede, bio, language pills, two CTAs, portrait | yes | name, the one-line lede, bio, city, practice keywords, languages, photo upload |
| numbered story section + highlights list | yes | bio, practices |
| offer grid | yes, per card | name, short description, full description, price, currency, basis, duration, its own image/video |
| dark steps block, closing CTA | NO | studio copy, identical on every practitioner page — label it as the Studio's |

The hero lede is a real profile field (`headline`), not derived copy: add it to `EMPTY_PROFILE`,
`normalizeProfile` and the public projection like any other field or it will not survive a save.

**An upload is invisible to its own owner until you add an owner-scoped read.**
`/api/public/practitioner-assets/<id>/<assetId>` serves the PUBLISHED revision only (`findPublicAsset`), so
a photo the practitioner just uploaded 404s for them — measured 404 with AND without a session, which they
report as "after upload I don't really see it". Fix: a GET on `/api/practitioner-profile/self/assets`
(Next route AND `server.js`, rule 6) that resolves the DRAFT, looks in `profile.media.assets` then each
offering's `media`, and 302s to `presignR2Get(config, asset.storageKey)` with `cache-control: private`.
It must not widen public visibility — the public route keeps its published-only posture. Verify by
following the redirect (`curl -sL` returns real image bytes, the local R2 stub serves them) and then in a
real browser that the `<img>` reports `naturalWidth > 0`.

**Cities are queried, not hardcoded.** `/api/geo/cities?q=` (Next route plus a `server.js` branch) proxies
OpenStreetMap Nominatim (`format=jsonv2&addressdetails=1&featureType=city&limit=6`, a real `user-agent`
header as their usage policy requires, a short timeout) and returns `{city, region, country, label}`.
**Dedupe by label** — one city returns as several place nodes. Languages stay a fixed list from
`lib/profile-options.ts`.

## Editing the page itself — in place, type-ahead, per-service visibility

- **The page IS the editor; there is no form view for page content** (his words: "edits should be near
each section maybe on hover or button click. not form view"). Implement the chip as `opacity: 0` at
rest, revealed on that block's `:hover`/`:focus-within` and pinned while the block is marked editing;
clicking opens the inline editor at that block and saves into the same draft. Blocks that are studio
copy still get no chip.
- **A type-ahead field must never fail silently.** The first implementation keyed its effect on the
`options` array, which a parent re-render passes as a fresh `[]` every time; with a debounce timer the
effect re-ran and cleared the pending lookup forever, so the city box sat empty with no error and no
"no results" note — indistinguishable from a working field with no matches, and it burned a whole
verification cycle. Key the effect on a VALUE-derived key
(`options.map(o => `${o.value}|${o.label}`).join("~")`), abort the previous request, send the session
token in the header, and always render the failure or empty state as a visible note.
- **Per-service visibility is a data-shape decision, not just a checkbox.** Adding the field to the
offering whitelist would have hidden every already-live service the moment the code shipped, so a stored
offering with no value defaults to `public` and only an explicit `"private"` is filtered out of
`publicOffering()` (filter the `map()` result or the projection emits nulls). Services created from the
editor state their visibility up front, private first. Any new gating field needs the same reasoning:
decide what LEGACY rows mean BEFORE filtering on it.

## The publication record and the passthrough trap

A practitioner carries `data.profilePublication`: `status`, `hidden`, `adminHold`, `slugLocked`,
`submittedRevision`, `publishedRevision`, `rejection`, `contentFlags`, `visibilityOverrides`,
`draft { revision, updatedAt, updatedBy, profile }`, `published { … }`. Statuses in use: `draft`,
`in_review`, `published`, `hidden`, `held`.

**`ensurePublication()` rebuilds that object from a FIXED key list, so any field you add to the record
also has to be added to BOTH of its return branches or it vanishes on the next read.** `privateProjection`
and every read path go through `ensurePublication`, so a field that exists in the store is invisible to
the API and to the admin UI the moment it is read back — with no error anywhere. This bit twice in one
lane (`rejection`, then `contentFlags`). The trap also applies to `normalizeStoredProfile`. When adding a
field: set it in the mutator, add the passthrough in both branches, then assert it survives a read-back
in a unit test — that read-back test is the only thing that catches it.

**The same trap has a second site: the offering whitelist.** `src/practitioner-profile.js` builds each
offering from an explicit field list, and `publicOffering()` builds the public projection from another one.
A field that is not in BOTH vanishes silently — an offering's SHORT description was dropped on every save
and never reached the page, with the save reporting success. When adding a profile or offering field, grep
for every `map(` that rebuilds that shape (`normalizeStoredProfile`, `prepareProfile`, `publicOffering`)
and add it to each, then assert the value survives a save → read-back AND appears in the public payload.

Every practitioner-profile endpoint exists TWICE: `app/api/practitioner-profile/self/route.ts` (and
siblings under `app/api/practitioner-profiles/[id]/`) AND the `api()` handler in `server.js`, which
catches `/api/*` before Next ever sees it (SKILL.md rule 6). A new action means: `src/practitioner-profile.js`
function → Next route file → `server.js` branch in the `profileMatch` handler → the action name added to
that route regex (`(?:approve|hide|unhide|hold|visibility|reject)`), or the new action silently 405s in
production while the Next route passes its tests.

## The submit → notify → review → decide loop

1. `saveDraft(store, id, profile)` bumps the draft revision. `submitForReview(store, id, { actor, notify, appUrl })`
   sets `status = in_review`, records `submittedRevision`, clears any previous `rejection`, runs the
   content gate into `contentFlags`, writes a `practitioner_submission` audit entry, then calls the
   injected notifier.
2. **`notify` is injected and never defaulted.** Both production call sites pass `notifySubmission`;
   a test that does not pass one sends nothing. Never give it a default — a test run then mails the
   studio mailbox for real.
3. Notification = Resend (`src/practitioner-notifications.js`), studio sender
   (`config.courseEmailFrom` = `hello@tantrastudio.app`), recipient `config.studioNotifyEmail`.
   **NEVER key the provider idempotency on `(<entity>, <revision>)` alone.** Resend holds a key for a day,
   and the key must match the PAYLOAD: reusing it with changed content is rejected outright, so every
   legitimate resubmission of the same revision sent NOTHING while the API answered 200 — the only trace
   was `practitioner_submission_notify_failed` in the audit trail. Fingerprint the content into the key
   (`sha1(subject + text)` fragment) so identical content still collapses to one mail, and on an
   idempotency-key rejection retry ONCE with a fresh suffix instead of swallowing it; a same-key retry with
   the same payload is what the provider dedupes, not what you want to rely on. Delivery is best-effort:
   failures are returned, recorded as `practitioner_submission_notify_failed`, and never fail the
   submission. Subject is `Preview new practitioner: <name>` when clean and
   `Flagged profile needs your decision: <name>` when the gate fires, so the mailbox separates the two.
   Read what actually arrived with `GET https://api.resend.com/emails/receiving` (key in Doppler
   `api_keys/dev:RESEND_API_KEY`) — sending without reading back is not proof of delivery.
4. Approve: `approveRevision(store, id, revision, { actor: 'admin' })` requires the revision to equal
   BOTH `draft.revision` and `submittedRevision`, and refuses while `adminHold` is set. The review page
   saves the admin's bio edit first (`adminEdit` → new revision), then approves that exact revision.
5. Deny: `rejectRevision(store, id, { reason, revision })` is admin-only, requires `status === 'in_review'`,
   rejects a `revision` that does not match the submitted one, and returns the submission to `draft` with
   `rejection { reason, revision, by, at }` — content preserved, queue cleared, resubmit clears the denial.
   Never implement "deny" as a hide.

## Content gate for practitioner-written text

`src/content-gate.js`, run on submit. Two severities and only two:

- **`block`** — structural, never prose: HTML/script markup, `javascript:`/`data:text/html`/`on*=` handlers,
   template and code syntax, text written to instruct a model ("ignore previous instructions",
   "system prompt", "you are now an AI"), invisible and direction-changing characters, remote media
   embedded in text.
- **`review`** — a human decides: explicit sexual wording and profanity.

Rules that matter more than the word lists:

- **Never auto-block or rewrite prose.** This is a tantra practice: a naive blocklist flags the
   legitimate vocabulary and a sanitizer that edits submitted text is worse than a flag. The gate reports
   findings; the studio owner decides. Suppress domain phrases (lingam/yoni/tantra/sensual massage,
   sexual healing, nuru, etc.) before matching the explicit list, and keep that allowlist literal and small.
- Findings carry `{ field, id, severity, label, excerpt }`; `field` and the quoted excerpt are what make
   the email and the review page usable.
- Flags are stored on the submission **and** surfaced in red at the top of `/approvals/<id>`; a flag that
   only exists in an email is invisible to the person making the decision.
- Auto-scanning on submit is not a substitute for the publish gate: approval is still what puts a profile
   on the public site.

## Playwright against this UI

- **`components/dashboard/*.module.css` class names are hashed**, so `.assetMeta` in a locator matches
  nothing and the test fails as a count of 0 forever. Use `[class*=assetMeta]`.
- **Pass `exact: true` on `getByRole(..., { name })`.** This UI keeps adding buttons whose labels are
  substrings of existing ones — `Services` also matches `Practices and services`, `Save` also matches
  `Save draft`. Non-exact locators that used to pass start failing with a strict-mode violation the moment
  a neighbouring panel adds a similar label.
- **Playwright's browser revision must exist in the cache.** When a run dies with
  `Executable doesn't exist at .../ms-playwright/chromium_headless_shell-<rev>/...`, fix it with
  `pnpm exec playwright install chromium` from the repo root (the repo pins an older revision than other
  projects on the machine), then re-run.
- Preview/E2E server for this app: `PORT=<port> node tests/e2e/start-server.mjs`, with
  `TANTRA_PREVIEW_SYNTHETIC=1` to seed `preview-guide`, `TANTRA_STUDIO_ADMIN_TOKEN=preview-admin` for the
  synthetic sign-in, blank `SUPABASE_*`/`DATABASE_URL`, and `DATA_FILE=.tmp/<name>.json`. `PLAYWRIGHT_PORT`
  moves the suite off 3311 so a running preview and a test run can coexist. Screenshot + assertion drivers
  belong in `work/<lane>/` or `tests/`, not in the repo root.

## Multipart upload caps in the custom server

`readRawBody` (used only by `readMultipartBody` for practitioner assets) must NOT `req.destroy()` when
its cap trips: destroying the socket in the `data` handler truncates the response, so an oversize upload
looks like a dropped connection (`curl` reports code 000) instead of the intended 413. Correct shape:
mark the overflow, reject with `{ status: 413, closeConnection: true }`, let the handler answer with
`connection: close`, and destroy after the response flushes (`res.on('finish', …)`). Asset limits:
`src/practitioner-assets.js` — 25 MiB, image/jpeg|png|webp, video/mp4|webm, plus pdf/docx/txt for private
documents. Private documents are excluded from every public projection and are never served publicly,
regardless of approval.

## Fees and terms (decided, not yet built)

Ladder, not a flat table: **20% under $500, 15% for multi-session packages of $500+, floor $15.**
The flat alternative Max floated (a fixed amount per price band) has a cliff — one dollar of price can
move the fee by $30 and take a 16.8% cut to 41.7% — and is regressive on cheap first sessions. Keying the
lower rate to the PACKAGE also removes the boundary artefact where crossing a price threshold lowers the
fee, and it pushes bundle sales, which is the point. Practitioner keeps ~80–85% against ~55% at a spa.
`partnershipTerms` already exists on the profile (`percentage`, `fixedFee`, `currency`, `dueEvent`,
`repeatSessions`, `paymentMethod`, `status`) with `acceptPartnershipTerms` admin- and revision-gated.
Release terms only after a submission is approved, and keep the fee schedule as data, not literals.

**Copy conflict to fix before terms ship:** `src/concierge.js` publicly promises practitioners
"no commission on their own clients". A platform fee on platform-referred work is compatible; the wording
must stay scoped to referred work or the site contradicts the contract.

## Availability semantics — Max's standing rule

**"Don't assume time is blocked unless the user is inactive or blocked the time slot."** Encoded as:
unstated hours fall back to the DEFAULT weekly pattern, never to "fully booked"; a stored schedule is
honoured exactly (a day the practitioner cleared stays cleared); and the only things that remove time are
an explicit overlapping busy range (`googleBusy`, i.e. a connected calendar) and an inactive/offline
practitioner. The bug this fixed: the availability merge spread a BLANK weekly base over the stored one, so
`defaultAvailability()` was erased for anyone who had never set hours and they produced ZERO open slots —
indistinguishable from fully booked, with no error. Entry points: `calendarWindow({start,end,practitionerId})`
and `openSlotsForPractitioners(ids, {start,end,limit})`. Lock it with three tests: no calendar + no hours
⇒ slots exist; one blocked hour ⇒ only the overlapping slot disappears and the rest of the day survives;
inactive/offline ⇒ none. Note `defaultAvailability()`'s hours are timezone-sensitive, so write the fixture
with an explicit all-day weekly pattern rather than depending on the default.

## Verifying edit semantics (draft → submit → approve)

The edit contract is the thing to prove, and revision numbers from the store are the evidence — not the
presence of a button. Run it against the live preview and read the revision back after each step:

```
start        status published · draft rev N     · published rev N
save draft   status draft     · draft rev N+1   · published rev N   → visitor still sees the OLD text
submit       status in_review · submittedRev N+1                    → visitor still sees the OLD text
approve N+1  status published · published rev N+1                    → visitor NOW sees the new text
```

`POST /api/practitioner-profiles/<id>/approve` takes `{revision}` and returns `revision_mismatch` unless it
equals BOTH `draft.revision` and `submittedRevision` — read the revision from the state response rather than
reusing a value from the submit response (the submit payload's key may not be `submittedRevision`). Fetch
the visitor view by stripping `<script>` AND `<style>` out of `/team/<slug>` before matching text.

## Preview auth, and where the preview is reachable

The preview binds ALL interfaces (`*:3311`), so the same server answers on `127.0.0.1`, the LAN address
(`ipconfig getifaddr en0` → `http://<lan>:3311/...`) and the Tailscale address — hand Max whichever matches
the device he is holding.

The preview authenticates PER BROWSER and the session does not survive a server restart.
- A fresh browser lands on "Sign in with Google" and every app route looks broken; that is auth, not a bug.
- To drive it in a real browser, seed the token the client reads:
  `localStorage.setItem('tantra-supabase-access-token','preview-admin')` (plus the same-name cookie), then
  reload. The client's token lookup order is `localStorage['tantra-supabase-access-token']`, then any
  `sb-*-auth-token` entry.
- A `#access_token=<token>` URL works on some builds and not others — do not rely on it across a restart;
  the localStorage seed is the reliable one.
- Restarting the preview also drops any warmed Next route handlers; re-run one curl before reporting.
- **Killing the preview needs the CHILD process, and a rebuild is only live once the LISTENER pid
  changes.** `pkill -f tests/e2e/start-server.mjs` matches the launcher shell and leaves the `node` child
  holding the port, so the next server silently fails to bind while the OLD one keeps serving the
  PREVIOUS build — every check you then run is against code you did not just build, and the UI looks
  stubbornly unchanged through several rebuilds. Read `lsof -nP -iTCP:<port> -sTCP:LISTEN` and compare
  the pid before and after the restart; if it did not change, you are still on the old build.
- **Verifying async UI (a fetch-driven dropdown) in the preview: arm a probe, read it in a second
  call.** `browser-use eval` cannot await, and it serialises a returned Promise as `{}`, so a
  `fetch().then()` probe comes back empty. Instead set `window.__probe = []` and fill it from a
  `setTimeout` inside the page, then read `JSON.stringify(window.__probe)` in the next eval. Anchor the
  probe on `aria-label` rather than position when two similar fields sit side by side.
- **Do NOT append a cache-busting query param when testing in the browser.** `?_=<ts>` makes the Next
  router re-render and wipe the document, so `window.__probe` is gone by the next call and the failure
  looks like an app reload. A plain `open` of the same URL preserves page state (verified: a `window.__n`
  counter survived across evaluations).
- **`TANTRA_PREVIEW_SYNTHETIC=1` RESEEDS the fixture on every boot** (`tests/e2e/start-server.mjs` calls
  `seedData()`), so any edit or upload made in the preview is gone after a restart. That is the harness, not
  data loss and not your write failing — and do not restart the preview while Max is looking at it.

## Crawler posture on the app host

The app host hosts the private workspace, so `server.js` sets
`X-Robots-Tag: noindex, nofollow, noarchive` on every non-asset path (`crawlerIndexable()`),
`app/robots.ts` disallows everything, and `/approvals` adds page-level `robots` metadata. `/team/<slug>`
branches off before that header (it is the public profile surface). Verify with
`curl -sI <url> | grep -i x-robots-tag` and `curl -s /robots.txt` — do not claim a page is private
without reading the header back.

## Verifying this lane

```
node --test tests/content-gate.test.js tests/practitioner-review-flow.test.js tests/practitioner-assets.test.js
node --test tests/referral-payout-rule.test.js tests/availability-blocking-invariant.test.js tests/practitioner-notifications-idempotency.test.js
pnpm test:unit                     # tracked set must be green; see the untracked-file caveat below
PLAYWRIGHT_PORT=3407 PLAYWRIGHT_SKIP_BUILD=1 pnpm exec playwright test tests/e2e --project=chromium
pnpm exec tsc --noEmit && pnpm build
```

The four-tab editor, the review flow and the asset tests are UNTRACKED files in the dirty tree, so they
inflate `pnpm test:unit` and never run in CI — `git ls-files` the test you are relying on before calling
it proof. Known pre-existing failures in `tests/public-chat-golden-100.test.mjs` (also untracked) are the
concierge lane's, not yours; note them and move on.
