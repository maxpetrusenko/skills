# Teacher onboarding → activation → rotation → Trustpilot (2026-08-13 build)

Three walking-skeleton slices shipped live to app.tantrastudio.app the same
day. Phase 0 plan in repo: `docs/plans/plan-teacher-onboarding-activation-rotation-reviews.md`.
Brain: `manager/brain/shared/projects/tantra-studio.md` → "TEACHER ONBOARDING
→ ACTIVATION → CLIENT MATCH/ROTATION → TRUSTPILOT" section.

## Spec (Max 2026-08-13)

1. Onboard teacher: ask location (editable after), services, cost, preferred
   name, availability — one question at a time in the WhatsApp thread.
2. Once set → ACTIVATE (practitioner status active, auto-created from
   intake, upsert by phone via `data.contactPhone`). Teacher can later text
   "update my location: City, Country".
3. Client texts with location+service → match active teachers → ROTATE
   (round-robin by `data.rotation.matchCount`, tie-break
   `lastMatchedAt` nulls-first). Intro draft is approval-first, never
   publishes price.
4. After successful booking (session marked completed) → Trustpilot review
   ask (never fabricated; logged in `tantra_reviews`).

## Slices & commits (all on main, Coolify auto-deployed)

| Slice | Commits | Tests | What |
|---|---|---|---|
| 1 | `422a834` | 93/93 | `src/rotation.js` (findPractitionersForMatch / rotateMatch / markMatched — pure), `src/practitioner-onboarding.js` (keywords + Q1-Q5 + thread.data.onboarding state), store: `practitionerOnboardingDrafts` CRUD, `activatePractitionerFromIntake` (upsert by `data.contactPhone`), `updatePractitionerLocation`, `listActivePractitioners`; server.js onboarding lane + `/api/practitioner-onboarding` GET + `/:id/approve` + `/:id/reject` (authOk); app/api mirrors. |
| 2 | `1b6d6dc`, `11a9735` | 107/107 | `src/client-match.js` `extractClientMatch(text)`; match lane in handleInboundWhatsApp before normal client draft (draft reason `practitioner-match`, `practitionerId`); markMatched on `POST /api/drafts/:id/approve` when reason match; `GET /api/approvals` gains `practitionerOnboardingDrafts`; approvals UI Teacher onboarding section + match badge; teacher location-edit conversation path. `11a9735` = parent's mirror-rule fix (worker skipped mirrors). |
| 3 | `f861729`, `9b56680` | 115/115 | `src/review-ask.js` `buildReviewAskText` + `REVIEW_ASK_AFTER_MS` (24h default); store `markSessionCompleted`; `POST /api/sessions/:id/complete` (authOk) → review-ask draft (reason `review-ask`, approval-first) + `addReview` log row (rating 0, answers.askedFor 'trustpilot'). `9b56680` = parent's fixes (see below). |

## Bugs the parent caught (all real, all would have shipped broken)

1. **rotation shape mismatch** — worker unit-tested top-level
   `practitioner.rotation` while activation writes `data.rotation`. Pure
   module passed its own tests; prod would always pick the first teacher.
   Fix: helpers read `p.data?.rotation ?? p.rotation`, write `data.rotation`;
   tests updated to the persisted shape.
2. **"app/api doesn't exist"** — slice-2 worker skipped the mirror rule and
   reported the directory absent. It exists. Parent patched mirrors
   (`app/api/approvals/route.js` + `app/api/drafts/[id]/approve/route.js`).
3. **config.js supabaseUrl deletion** — slice-3 worker's find-replace
   REPLACED `supabaseUrl: env('SUPABASE_URL')` with its new line. Auth
   tests failed; worker claimed "pre-existing". Root cause found by diffing
   config.js. Never trust that blame; diff what the worker touched.
4. **missing authOk on server.js route** — mirror had it, server.js (the
   prod path) didn't. Anyone could POST /api/sessions/:id/complete.
5. **test bug** — `const inactive = store.createPractitioner(...)` not
   captured → ReferenceError in the new test.

## Verification recipes that worked

- Route-live probe: `curl -s -o /dev/null -w "%{http_code}" -X POST
  https://app.tantrastudio.app/api/<new-route>` unauthenticated → **403** =
  exists + authOk-protected + new build live (old build 404s). This is the
  deploy check when the coolify CLI times out (which is often).
- Decode truncated test stderr: the node:test harness prints stderr as a
  ~340-byte Buffer; re-run the eval manually with the test's env vars
  (AUTH_ALLOWED_EMAILS / SUPABASE_URL / SUPABASE_ANON_KEY) to see the real
  assertion.
- Baseline worktree: `git worktree add /tmp/ts-baseline <commit>` + `npm ci`
  — auth tests spawn subprocesses with `process.cwd()`-relative paths, so a
  worktree tests its own code. Remove with `git worktree remove --force`.

## Open items for Max

- Trustpilot business account creation (email verify) — flow is built, the
  link is https://www.trustpilot.com/review/tantrastudio.app.
- Availability is free-text; structured days/times later if wanted.
- Match intros are approval-first; auto-send can be flipped later.
- "Successful booking" trigger is manual: Max calls the complete API (or a
  future cron) after the session; review-ask then flows through his approval.


<!-- === moved verbatim from SKILL.md, 2026-09-10 size split === -->

## Teacher onboarding → activation → rotation → Trustpilot (SHIPPING 2026-08-13)

Max spec: onboard teachers (practitioners) via WhatsApp asking location
(editable after), services, cost, preferred name, availability → approval
activates them (practitioner status active, auto-created from intake).
Client texts with a match → ROTATE active teachers (round-robin via
`rotation.matchCount`/`lastMatchedAt` in practitioner.data). After a
successful booking → Trustpilot review ask (never fabricated; logged in
`tantra_reviews`). Phase 0 plan + spec:
`docs/plans/plan-teacher-onboarding-activation-rotation-reviews.md` (repo);
supersedes the manual practitioner-creation step of
`docs/trainer-onboarding-plan.md` (08-07 draft, Q-script/geo policy still
valid).

Status: ALL 3 SLICES SHIPPED 2026-08-13 — Slice 1 `422a834`
(onboarding lane + activation, 93/93), Slice 2 `1b6d6dc` + mirror fix
`11a9735` (client match + rotation + approvals UI, 107/107), Slice 3
`f861729` + fix `9b56680` (Trustpilot review ask via
POST /api/sessions/:id/complete, 115/115). Modules: `src/rotation.js`
(pure match/rotate), `src/practitioner-onboarding.js` (state machine),
`src/client-match.js` (`extractClientMatch` pure helper), `src/store.js`
additions (`practitionerOnboardingDrafts`, `activatePractitionerFromIntake`,
`updatePractitionerLocation`, `listActivePractitioners`, `markSessionCompleted`),
`src/review-ask.js` (`buildReviewAskText`). API routes follow the server.js
mirror rule. Full build detail: `references/teacher-onboarding-2026-08-13.md`.

**Field-shape rule: practitioner feature fields go in the jsonb `data`
column, NOT top-level** (proven: a worker built rotation reading/writing
top-level `rotation` while activation wrote `data.rotation` — the mismatch
would have made prod rotation always pick the first teacher. Standardize
on `data.*`, and make pure modules tolerant: `p.data?.rotation ?? p.rotation`
on read).

**Telegram intro workflow (Max, durable 2026-08-13)**: Max's actual
introductions with practitioners run over TELEGRAM: he asks the practitioner
first if she has time for another client, then shares the client conversation
+ phone number. Automation should only PREP that handoff, never send the
number without her availability check.
