# Phase 2 CRM + Prod Supabase Migration Recipe (2026-08-07)

## Phase 2 spec location

The full Phase 2 growth-system spec (reach-out agent, waitlist, referral
program, post-session NPS, CRM) lives in the GBrain page:
`manager/brain/shared/projects/tantra-studio.md` under `# PHASE 2 — Growth
System (Max 2026-08-07)`. Read it before building any Phase 2 slice. It has
the build order, table naming, and the open-questions list.

## Slice 1 shipped (2026-08-07, commit a6417ee)

CRM data layer + admin view, following the EXISTING store/db patterns exactly:

- 5 drizzle tables in `src/db/schema.js` (all with scopeColumns + jsonb `data`
  + auditColumns): `tantra_leads`, `tantra_waitlist`, `tantra_referrals`,
  `tantra_credits`, `tantra_reviews`. Migration: `drizzle/0001_strong_harrier.sql`.
- Store methods in `src/store.js`: listLeads/addLead/updateLeadStatus/
  deleteLead, listWaitlist/addWaitlist/deleteWaitlist, listReferrals/
  addReferral/updateReferralStatus, listCredits/addCredit, listReviews/addReview.
  Convention: id = `prefix-${randomUUID()}`, createdAt/updatedAt = `now()`,
  `this.save()` after mutation.
- Registered in `src/db/state-rows.js` (stateToRows/rowsToState) +
  `src/db/postgres-state.js` (tables map + deleteOrder/insertOrder — the new
  tables have no children, delete early / insert late).
- 11 routes in `server.js` api() + mirrored in `app/api/crm/*` (GET/POST per
  entity + `/api/crm/summary` + `/api/crm/leads/:id/status`). All
  authOk-protected (non-public; unauth GET returns 403 — that's the probe
  that proves a route is live without needing a session).
- Admin page `app/crm/page.tsx` + `components/crm/*` (LeadCreateForm,
  WaitlistCreateForm, LeadStatusSelect) + `app/crm/api.ts` fetch helpers.
- Tests `tests/crm.test.js` (6 tests, temp DATA_FILE pattern). Full suite 73/73.
- **server.js mirror rule applies**: prod routes come from server.js api(),
  app/api/* only matters for the standalone build.

Verify live after deploy: `curl -s https://app.tantrastudio.app/api/crm/summary`
→ 403 without auth (route exists + protected); `/crm` page returns 200.

## Prod Supabase migration recipe (KEY technique)

The app uses self-hosted Supabase on the Contabo VPS. Drizzle migrations are
generated (`pnpm db:generate` → SQL in `drizzle/`) but applying to PROD is a
manual step — the app deploy does NOT run them.

How to find the right Postgres container (2026-08-07 field-tested):

```bash
ssh -i ~/.ssh/contabo_vmi3203669_ed25519 max@173.249.52.27
# Env has the DB name (typically "postgres"): sudo grep '^POSTGRES_DB=' /opt/supabase/.env
# The tantra DB is in the "supabase-db" container — NOT the postgresql-* ones
# (those are other projects; role "postgres" does not exist there, or they
# have no tantra tables). Confirm by probing for an existing tantra table:
for c in $(sudo docker ps --format '{{.Names}}'); do
  hit=$(sudo docker exec "$c" psql -U postgres -d postgres -tAc \
    "select count(*) from information_schema.tables where table_schema='public' and table_name='tantra_state'" 2>&1 | head -1)
  echo "$c => $hit"   # expect "supabase-db => 1"
done
```

Apply a generated drizzle migration (additive CREATE TABLEs are safe; the
`--> statement-breakpoint` comment lines are harmless to psql):

```bash
scp drizzle/0001_strong_harrier.sql max@173.249.52.27:/tmp/
ssh max@173.249.52.27 "sudo docker exec -i supabase-db psql -U postgres -d postgres -v ON_ERROR_STOP=1 < /tmp/0001_strong_harrier.sql"
# verify:
ssh max@173.249.52.27 "sudo docker exec supabase-db psql -U postgres -d postgres -tAc \
  \"select table_name from information_schema.tables where table_schema='public' and table_name in (...)\""
```

Pitfalls: the inline shell-command parser can block long one-liners over SSH —
write the probe/apply as a script file, scp it, run `sudo bash /tmp/script.sh`.
`ON_ERROR_STOP=1` makes additive migration failures visible. Only apply
additive migrations this way (new tables/indexes); destructive or ALTER
migrations need a staging/dev apply first per AGENTS.md.

## Resend finding (email for Slice 5)

- `RESEND_API_KEY` exists in Doppler `api_keys` dev AND prd. Verified domain:
  `maxpetrusenko.com` (confirmed via `GET https://api.resend.com/domains`).
- **The Resend account is FREE plan = 1 domain only** (maxpetrusenko.com
  already uses it). Adding `tantrastudio.app` returns 403
  "Your plan includes 1 domain. Upgrade to add more."
- Options for tantra-brand email: (a) upgrade Resend (~$20/mo) to add
  tantrastudio.app, (b) send from `noreply@maxpetrusenko.com` today (works,
  but links the anonymous tantra brand to Max's personal domain — acceptable
  for post-booking NPS to existing clients), (c) gws/Gmail SMTP from a tantra
  workspace. Decision needed before Slice 5; (b) is the free interim.

## Remaining Phase 2 build order

1. ✅ CRM schema + admin list pages (Slice 1, commit a6417ee)
2. Reach-out agent (web research → practitioner_leads + dedupe; no cold-send
   automation without Max approval)
3. Waiting-list capture (site form + API + admin view)
4. Referral codes + credits ledger ($50 off first session client-side; $50
   referrer credit after referred person's FIRST COMPLETED booking)
5. Resend + post-session NPS email (~9pm client-local after booking date,
   questionnaire, $5 off next booking per completion, max 5) + Resend domain
   decision above
6. Verify prod deploy + proof gates per slice


<!-- === moved verbatim from SKILL.md, 2026-09-10 size split === -->

## Phase 2 growth system + CRM (2026-08-07)

Full spec lives in GBrain `brain/shared/projects/tantra-studio.md` under
`# PHASE 2 — Growth System` (reach-out agent, city waitlists, referral
program, post-session NPS email, CRM). **Slice 1 shipped** (commit `a6417ee`):
5 drizzle tables (`tantra_leads/waitlist/referrals/credits/reviews`), store
methods, 11 auth-protected `/api/crm/*` routes (server.js + app/api mirror),
admin page `app/crm`. **Key technique: applying a drizzle migration to prod
Supabase on Contabo is manual** — the app's `supabase-db` docker container
(not the `postgresql-*` ones) holds the tantra DB; apply generated SQL via
`docker exec -i supabase-db psql`. Full recipe, Resend finding (free plan =
1 domain, maxpetrusenko.com only), and remaining build order:
`references/crm-phase2-and-prod-migration-2026-08-07.md`.
