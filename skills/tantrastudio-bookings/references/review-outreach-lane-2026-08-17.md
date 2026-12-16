# Review-outreach lane: deploy verification + live test recipe (2026-08-17)

Session detail from building `GET /api/crm/sessions-for-outreach` + the
`tantra_review_outreach.sh` cron (commit `17efe7f`, deployed, auth-verified).
SKILL.md has the lane architecture; this file has the pitfalls that cost real
debugging time and the exact recipe used to test with Max's own number.

## PITFALL 1 — "403 = new build live" heuristic is WRONG for GET /api/crm/*

The SKILL.md "Verifying subagent workers" section says curl a new
authOk-protected route unauthenticated and treat **403 = new build live
(old build 404s)**. This FAILED for the sessions-for-outreach route:

- The global GET guard in server.js (~line 694) returns 403 for ANY unknown
  GET path when `config.supabaseUrl` is set — so the OLD build (pre-commit,
  route didn't exist) ALSO returned 403. 403 tells you nothing about whether
  the new build is running for GET routes.
- Correct verification sequence:
  1. `coolify app deployments list dj6dgxzvwuyn7e43shdtbu4m --format json` →
     newest row shows `status: finished` AND the expected commit SHA
     (the table view truncates; use --format json and read `status` + `commit`).
  2. Confirm the RUNNING container carries the new sha:
     `ssh max-vps 'docker ps --format "{{.Names}}\t{{.Image}}" | grep dj6dgxzvwuyn7e43shdtbu4m'`
     → image tag must show the new commit (e.g. `dj6dgxzvwuyn7e43shdtbu4m:17efe7f...`).
     Coolify keeps old containers around; the running one is the truth.
- Env vars added to Coolify AFTER a build snapshot do NOT appear in the
  running container. After `coolify app env create ...`, re-trigger
  `coolify deploy uuid dj6dgxzvwuyn7e43shdtbu4m`, then verify inside:
  `ssh max-vps 'docker exec <container> printenv TANTRA_ADMIN_TOKEN'`.
  Without this, an auth path that depends on the new env 403s even though the
  code deployed.

## PITFALL 2 — cron PATH: wacli and timeout are not on cron's PATH

- `timeout` does not exist on the mini (macOS) — the loop script and any new
  cron must NOT call `timeout`; zsh on the mini has no `timeout` binary.
- `wacli` lives at `~/.local/bin/wacli` — NOT on the default cron PATH.
  `tantra_review_outreach.sh` resolves it explicitly:
  `WACLI_BIN` = `command -v wacli` → `~/.local/bin/wacli` → fallback `wacli`,
  exported as `TANTRA_REVIEW_WACLI_BIN` and used in every subprocess call.
  Any new mini cron that touches WhatsApp must do the same.
- `TANTRA_ADMIN_TOKEN` must be sourced from `~/.hermes/.env` inside the script
  if not already in env (cron does not source the shell env file).

## Live test recipe — verify the lane with Max's own number (never a real client)

Max asked: "test with my 6688 phone number as im jon, send me a text using
what you built before sending to jon". This is the proven recipe:

1. Resolve Max's test chat LID to a phone:
   - Chat list: `wacli chats list --store ~/.wacli --json` →
     `122024466882596@lid` is "Max Petrusenko" (the test chat).
   - Phone: `sqlite3 ~/.wacli/session.db "select lid, pn from whatsmeow_lid_map where lid='122024466882596'"`
     → `17865436688`. Send target is `17865436688@s.whatsapp.net` (phone-form
     JID routes through the LID map; verified delivered).
2. Seed a test client + past session via the API (needs the M2M token):
   - `POST /api/clients` `{"name":"Jon Test","phone":"+17865436688"}` →
     client id `client-jon-test` (phone is masked `+178****6688` in display,
     stored full — that's fine).
   - `POST /api/sessions` with `{"clientId":"client-jon-test",
     "practitionerId":"max","title":"Private Tantra Massage","status":"booked",
     "start":"<now-5d ISO>","durationMinutes":120}`.
3. Dry-run the cron: `DRY_RUN=1 TANTRA_REVIEW_OUTREACH_ENABLED=1
   ./tantra_review_outreach.sh` → log shows `DRY-SEND [17865436688@s.whatsapp.net]`
   + state file gains `tier1`.
4. Reset state BEFORE the real send (dry-run already marked tier1 sent):
   `rm -f ~/.hermes/evals/tantra-whatsapp/review-outreach-state.json`.
5. Real run: `TANTRA_REVIEW_OUTREACH_ENABLED=1 ./tantra_review_outreach.sh` →
   log `SENT [17865436688@s.whatsapp.net] id 3EB0...` — the message lands on
   Max's phone within seconds.
6. Reply-loop test: Max replies ("5 stars, it was amazing" or "couldn't
   connect, want rematch"); next cron run parses via `tantra_outreach_parse.py`,
   POSTs review + credit, sends the TANTRA10 code / rematch offer, and marks
   `replied: true` so all future tiers stop.
7. Cleanup: the seeded client + session are TEST rows in prod — delete via
   the API or CRM admin after verification (or keep client-jon-test as the
   permanent loop-test fixture).

## wacli JSON shape (for reply scanning)

`wacli messages list --store ~/.wacli --chat <jid> --limit 25 --json` returns
`{"data":{"messages":[{...}]}}` with CAPITALIZED keys: `MsgID`, `Text`,
`MediaType`, `FromMe`, `Timestamp` (unix seconds). The loop and
`list_replies_since` in the outreach script parse exactly this shape — do not
switch to lowercase-key assumptions.

## Data gap reminder

`tantra_sessions` was EMPTY (0 rows) — WhatsApp bookings live as LID threads,
never session rows, so the outreach cron has nothing to scan until sessions
are recorded (mini router record-on-accept, CRM admin entry, or seeding).
The auth path (403→200) IS verified; `[]` was the correct answer for zero rows.

## "BUILT" IS NOT "INSTALLED" — audit before promising collection

Re-audited later and the lane was NOT running: no cron entry, `TANTRA_REVIEW_OUTREACH_ENABLED`
unset (a `DRY_RUN=1` invocation returns `GATE_BLOCKED … exit=3`, read-only), `TANTRA_ADMIN_TOKEN`
absent from `~/.hermes/.env`, the parser module not at the path the script loads it from, both
files mode `644`, and no log file ever written. Treat the lane as built-but-not-installed: before
any collection run, prove the cron entry exists, the gate var and admin token are present, the
script's own module path resolves, the files are executable, and a log file appears after a
dry-run. Report what is missing as the owner's decision — never "enable it and send".
The prod-side `tantra_sessions` question still needs a PROD query: the dev admin token returns
`403 forbidden` and the database URL in the dev config does not resolve.

## The review surface must be honest, and no gate polices it

The published review page carried a placeholder template with a fabricated aggregate rating, and
`docs/trust-reviews-setup.md` was instructing the fabrication (`LocalBusiness` + `aggregateRating`
on a page with zero reviews). The mechanism that replaced it:

- `site/reviews.html` renders only from `site/data/reviews.json` (+ `practitioner-endorsements.json`).
  An EMPTY list is a valid, honest state and must render no rating token at all.
- `site-tools/gen-reviews.py` renders the cards and JSON-LD and refuses (exit 2) on a missing key,
  wrong type, duplicate id, `consent !== true`, a rating outside 1-10, or placeholder-looking text.
  It never emits `AggregateRating` — self-serving review markup on your own Organization earns
  nothing and is error band in the structured-data gate. `gen-reviews.py --check` is the drift
  gate; `site-tools/test-reviews-generator.py` is the assertion harness.
- `/leave-a-review` is the collection surface: a WhatsApp deep link with a prefilled request, a
  mailto to the brand mailbox, and an explicit consent + removal paragraph. No backend.
- The generator steps are NOT on the deploy path until they are added to `publish-site.yml` beside
  the Courses generator steps — a checker that exists is not a checker that runs.
- **The trap that bites when the first real review lands:** adding `Review` nodes changes that
  route's shape digest, which is error band, so the deploy fails until the structured-data baseline
  is re-recorded. Re-record once, LAST: `--update-baseline` recomputes the whole snapshot and will
  re-record siblings' in-flight routes too.
- Never fabricate a review, name, rating or date to make the page look finished; an honest empty
  state is the correct rendering until real consented reviews exist.


<!-- === moved verbatim from SKILL.md, 2026-09-10 size split === -->

## REVIEW OUTREACH LANE (2026-08-17 — built, auth-verified, gated OFF)

Max's ask: follow up on every booked session at 3d / 7d / 30d to collect
feedback + rate the practitioner, offer another practitioner if the client
didn't connect, and give a 10% discount code for any feedback. Trustpilot is
NOT ready — feedback is collected direct (`source: 'direct'`) until it is.

BUILT + DEPLOYED (commit `17efe7f`, live, auth verified):
1. `GET /api/crm/sessions-for-outreach?before=ISO` (server.js + app/api mirror,
   authOk) → past booked/held sessions joined with client + practitioner.
   Store method: `listSessionsForOutreach({before, statuses})` (src/store.js).
2. **M2M admin token**: `config.adminApiToken` reads `TANTRA_ADMIN_TOKEN`
   (Coolify env, value set 2026-08-17; mini `~/.hermes/.env` has the same
   value). authOk in server.js AND app/api/_studio.js accept a matching
   Bearer token WITHOUT Supabase (cron/scripts only). This is the token the
   reach-out script's `TANTRA_ADMIN_TOKEN` placeholder was always missing.
   NEVER print the value; it's `tsadmin_...` 40 chars (verify by hash only).
3. `~/.hermes/scripts/tantra_review_outreach.sh` (mini, canonical copy
   `manager/scripts/tantra_review_outreach.sh`): daily cron lane.
   - GATE: refuses to run unless `TANTRA_REVIEW_OUTREACH_ENABLED=1`
     (mirrors REACH_OUT_ENABLED convention). Sends AUTO (wacli) when enabled;
     `DRY_RUN=1` logs without sending.
   - Reads `TANTRA_ADMIN_TOKEN` from `~/.hermes/.env` if not in env (cron
     doesn't source it).
   - 3-tier ladder, MAX 3 messages per client ever, each tier ONCE:
     tier1 (day 3) warm check-in + offer another practitioner if not connected;
     tier2 (day 7) ask reply 1-5 + comment, send `TANTRA10-XXXX` discount for
     ANY feedback, POST review (`source: 'direct'`) + credit to CRM;
     tier3 (day 30) final ask same. **Stop-on-reply**: any reply cancels all
     future tiers (per-session state file
     `~/.hermes/evals/tantra-whatsapp/review-outreach-state.json`).
   - "didn't connect" / "want rematch" → posts feedback + sends warm re-match
     offer (no new practitioner outreach without Max — Telegram-intro rule).
4. Parser module `tantra_outreach_parse.py` (mini + manager/scripts canonical):
   `parse_reply(text)` → {rating 1-5 EN/ES, comment, connectedWithPractitioner,
   wantsRematch, ambiguous}; `parse_session_complete_reply`; `generate_discount_code`
   → `TANTRA10-XXXX`. 8/8 unit tests (`manager/tests/test_tantra_outreach_parse.py`).

**KNOWN DATA GAP (needs Max decision — this is why Jon's booking never fired):**
`tantra_sessions` table is EMPTY (0 rows, verified 2026-08-17). WhatsApp
bookings on the mini live as lead threads (LID chats in cli-seen-v2.txt), NOT
as structured session rows. The outreach cron therefore has nothing to scan.
Options: (a) record confirmed bookings as `tantra_sessions` rows from the mini
router when practitioner accepts (needs a session-date capture at ping-accept
time), (b) Max/admin creates session rows in the CRM admin UI at booking time,
(c) seed Jon's session manually to test the lane. Untested in prod until this
is resolved — the 403→200 auth path IS verified, the empty `[]` result is
correct given zero rows.

**TESTED LIVE 2026-08-17 (Max as "Jon", phone +1786…6688 = LID 122024466882596):**
- Tier1 message sends via cron, auto (wacli), 3 tiers all ask 1-10 rating +
  "would you recommend to a friend" + 10% discount for ANY feedback (Max's
  spec 2026-08-17 — originally built with 1-5, upgraded to 1-10).
- Parser handles 1-10 (bare "9", "8/10", "9 out of 10", EN+ES) + recommend
  yes/no. 11/11 tests.
- CREDIT FIX (commit `152331b`): `addCredit` was DROPPING `code`+`status`
  (store only kept clientId/amount/reason) — discount code never reached the
  CRM. Now persists both; new `redeemCredit(code)` (active→redeemed once, 404
  on unknown/used) + `POST /api/crm/credits/redeem` (server.js + mirror).
  Verified live: post-with-code → list per client → redeem → 404 double.
- TEST CHAT PATTERN: to test the lane use phone +17865436688 (Max's own 6688
  test number, maps to LID 122024466882596@lid via ~/.wacli/session.db
  whatsmeow_lid_map). Cron resolves phone→JID + LID both (commit in
  tantra_review_outreach.sh: `resolve_chat_jids`); replies often arrive via
  the LID chat, NOT the phone JID — always check both.
- LOOP GUARD (mini wa-cli-loop.sh, backup .bak-outreach-20260817): a client
  feedback reply containing "teacher"/"practitioner" was misclassified as
  practitioner-intake (PRAC_FOLLOWUP) → STUCK escalate + no reply. Guard
  added: chats in review-outreach state (unreplied session with tiersSent)
  skip practitioner classification entirely.
- handle_reply dedupes by normalized reply text (`processedReplies` array in
  state) — never re-sends discount / re-posts review for the same reply.
- Practitioner name in tier messages comes from the SESSION's practitionerId
  (e.g. `pr-elena` → "Elena"), NOT from Max. Keep session practitionerId
  correct or the message will say the wrong practitioner's name.
