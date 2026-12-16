# Auth and login operations (tantra-studio app)

The app has TWO identity paths and no password lane: Google OAuth (PKCE) for everyone, plus
Supabase magic links. Self-hosted GoTrue (`supabase-auth`) backs both, and the same GoTrue serves
several of Max's apps — treat its config as shared infra, not a Tantra-only knob.

## Login surface map

Sign-in is only served on two entry routes. Do not hunt for a login button elsewhere.

| Route | Serving the `Sign in with Google` affordance |
|---|---|
| `/` (home) | yes — the owner/admin and general entry |
| `/invite` (with or without `?token=`) | yes — the invite lane, preserving `token` via `redirect_to` |
| `/practitioners`, `/practitioners/self`, `/dashboard`, `/members` | no — the gate renders client-side in `components/dashboard/app-frame.tsx` / `team-self-profile.tsx`, so server HTML shows nothing |

`/auth/callback` captures the PKCE code, hash session or email OTP, then routes by role:
admin -> `/dashboard`, practitioner -> `/practitioners/self?practitionerId=...`, member -> `/members`.

## The click-through test (real accounts)

1. Fresh incognito, open `https://app.tantrastudio.app/`, Sign in with Google with an address in
   `AUTH_ALLOWED_EMAILS`. It must return to `app.tantrastudio.app`, not to the Supabase host, and
   land on `/dashboard`. Open `/api/me` in that same tab and confirm `role: "admin"`.
2. Send a direct invite from the dashboard team panel to a test address. Open the returned
   `inviteUrl` in a DIFFERENT incognito profile and sign in with Google as **that** address.
   Accept, and it must land on `/practitioners/self?practitionerId=...`.
3. Negatives, all of which matter more than the happy path: a different Google account on a direct
   invite -> `403 invite_email_mismatch`; an already-accepted invite URL -> currently accepts AGAIN
   (a real defect, record it, do not call it a pass); `?token=` from another session -> no access.
4. Open-redirect guard: `https://supabase.maxpetrusenko.com/auth/v1/authorize?provider=google&redirect_to=https://evil.example.com/x`
   must land on SITE_URL (`app.tantrastudio.app`) after consent. GoTrue does NOT refuse an unlisted
   `redirect_to` at `/auth/v1/authorize` — it carries it into the Google request and enforces the
   allow list at `/auth/v1/callback`, falling back to SITE_URL. Test the callback, never conclude
   from the authorize response.

## Local HTTP smoke — the repeatable, zero-production-risk half

Run from a clean `origin/main` worktree. Four quirks make the naive version silently meaningless:

1. **`NODE_ENV=production` needs a build first.** `server.js` boots Next, so without `pnpm build`
   it dies with `Could not find a production build in the '.next' directory`. Build, or use
   `NODE_ENV=development`.
2. **Pick a free port and verify it.** Audit and agent runs leave test servers listening (they
   outlive the session), so a fixed port returns answers from a DIFFERENT worktree's code. Check
   `lsof -nP -iTCP -sTCP:LISTEN | grep <port>` before trusting any response.
3. **The invite token is only inside `inviteUrl`.** The create response is
   `{practitioner, invite, emailSent, note, inviteUrl}` and `invite` has no `token` key.
4. **Do not use `/api/me` to verify a machine token.** `resolveOrJoinAuthMe` needs a real Supabase
   user, so `/api/me` answers `401 auth_required` even with a valid admin token. Use a token-gated
   write instead — invite creation is what `isAdminApiToken` short-circuits.

```bash
pnpm build
PORT=3399 NODE_ENV=production TANTRA_STUDIO_APP_URL=http://127.0.0.1:3399 \
TANTRA_STUDIO_DATA_FILE="$TMP/store.json" TANTRA_STUDIO_SUPABASE_URL= \
TANTRA_STUDIO_SUPABASE_ANON_KEY= TANTRA_STUDIO_SUPABASE_SERVICE_ROLE_KEY= \
TANTRA_STUDIO_DATABASE_URL= TANTRA_STUDIO_ADMIN_TOKEN=*** node server.js
```

Expected, in order: `GET /api/status` 200; `POST /api/practitioners/invites` with
`Authorization: Bearer *** 201 with `invite.status=pending`, `emailSent:false` and a note that
Supabase email is unconfigured; `GET /api/public/invites/<token>` 200 pending;
`POST /api/public/invites/<token>/accept` with the same machine token **401 `auth_required`** (that
is the success condition — acceptance requires a real Supabase user); `GET /invite?token=<token>` 200.

## Inspecting the live GoTrue config without leaking secrets

Print presence, never values — the env carries the SMTP password, the Google client secret and the
JWT secret:

```bash
ssh max-vps 'sudo docker inspect supabase-auth --format "{{range .Config.Env}}{{println .}}{{end}}" \
  | awk -F= "{k=\$1; v=substr(\$0,length(k)+2); print k\"=\"(length(v)>0?\"SET\":\"EMPTY\")}"'
```

Filter that to the keys you need (`GOTRUE_SMTP_*`, `GOTRUE_EXTERNAL_GOOGLE_*`, `GOTRUE_SITE_URL`,
`GOTRUE_URI_ALLOW_LIST`, `GOTRUE_MAILER_*`, `GOTRUE_DISABLE_SIGNUP`, `GOTRUE_MAILER_AUTOCONFIRM`)
and print the non-secret values directly. Two readings change the plan every time:
`GOTRUE_DISABLE_SIGNUP=false` + Google enabled means ANY Google account can obtain a session, so the
app layer is the only thing standing between an arbitrary user and a practitioner record; and a
configured `GOTRUE_SMTP_HOST` means magic-link/invite mail is a DELIVERY test, not a config gap —
do not re-report it as missing. Bare-name greps on the host find nothing: the container uses the
`GOTRUE_`-prefixed names and the app uses `TANTRA_STUDIO_`-prefixed ones.

## Known defect to fix (confirmed live, not inferred)

`GET /api/public/invites/<token>` is unauthenticated and returns the practitioner's `payout` object
and `availability` alongside the invite. The public directory path uses a restricted projection;
this route does not. Treat it as a privacy defect in the same class as the anonymity invariant.
