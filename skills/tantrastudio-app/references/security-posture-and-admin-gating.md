# Security posture: why there is no Cloudflare Access, and how the admin gate works

## Cloudflare Access is OFF THE TABLE for `app.tantrastudio.app` — permanently

Do not propose, and do not implement, a Cloudflare Access application on this host.

The account's Zero Trust is enabled but it is **personally named**: team domain
`maxpetrusenko.cloudflareaccess.com`, org "Max Petrusenko Internal Apps". Any Access
application on this brand host makes every anonymous visitor to a gated route receive a 302
whose `Location` is literally

    https://maxpetrusenko.cloudflareaccess.com/cdn-cgi/access/login/app.tantrastudio.app?...

A public, machine-readable link naming Max's identity, permanently attached to the anonymous
Tantra domain. Verified against the account's real existing Access apps. The team domain is
fixed at account level and cannot be overridden per application — changing it would re-point
the login host for all seven existing personal Access apps (Coolify, n8n, Actual, Supabase
Studio, Life Agent ×3).

**The rule that follows:** for this brand, enforce access in the APPLICATION, not at the
Cloudflare edge, unless the Zero Trust team is first made brand-neutral. That is Max's
decision to make, not a unilateral change.

## What was built instead (app-layer server-side gate)

`app.tantrastudio.app`'s admin PAGE routes used to return HTTP 200 to anonymous callers — a
client-side-gated shell containing the word "unauthorized" and no data. Admin DATA was already
server-enforced (401/403), so this was a defense-in-depth and UX gap, not a leak.

Commit **b4fa20d** moved the gate server-side, using the app's EXISTING session auth. Files:
`lib/auth-routing.js`, `server.js`, `proxy.ts`, `tests/auth-routing.test.js`.

    anonymous  -> 302 to /
    admin      -> 200 admin shell
    practitioner (active membership) -> 302 to /practitioners/self   (their own shell, not a lockout)

Measured after deploy: **19 admin routes** all 302 anonymously, including `/approvals`,
`/inbox`, `/clients`, `/crm`, `/pipeline`, `/analytics`, `/settings`, `/agent`, `/calendar`,
`/handoff`, `/knowledge`, `/payments`, `/dashboard`, `/availability/[id]/settings` and their
nested variants.

The gate keys off an explicit list (`ADMIN_ONLY_PAGE_PREFIXES`, 14 prefixes) rather than
"everything not public", deliberately — see next section.

## These routes MUST stay ungated

A blanket "not public → gate" rule would break them:

- `/services/[practitionerId]` — public, server-rendered service page (`force-dynamic`).
- `/practitioners/*` — MIXED admin + practitioner self-service tree.
- `/team/*` — intercepted upstream by `server.js` `publicTeamResponse`.

Also never session-gate machine traffic. `server.js` dispatches `/api/` and `/webhooks/`
BEFORE the page gate, with a test asserting that ordering, so `POST /api/stripe/webhook`,
the WhatsApp/Meta webhooks and `ADMIN_TOKEN` bearer calls all reach their handlers. Preserve
that ordering if you touch the dispatch.

## Rollback

Revert `b4fa20d` and redeploy. Partial, no-revert emergency rollback: delete the 14 prefixes
from `ADMIN_ONLY_PAGE_PREFIXES` in `lib/auth-routing.js` — the gate then classifies nothing as
admin-only and all page routes pass through, while the classifier tests fail loudly by design.

## Rate limiting — considered, deliberately NOT applied

Entitlement is verified (free plan allows one zone rate-limit rule) and an empty entrypoint
ruleset was created and deleted to prove it. It was not applied because `app.tantrastudio.app`
receives third-party webhook POSTs (Stripe, WhatsApp/Meta) and `ADMIN_TOKEN` machine traffic,
so a broad rule can throttle real bookings. If ever applied, the safe spec is: match admin API
and page paths only, EXCLUDING `/api/public/*`, `/api/status`, `/api/public-config` and
`/api/stripe/webhook`, at ~60 req/min per IP with mitigation=block.

## Known gap, stated honestly

A literal Google-signed-in browser session on the live host was never verified — no credentials
were available and no browser profile held a `tantra-auth-token`. The mechanism, and the admin /
practitioner / member role paths, were proven end-to-end against the real `server.js` with the
real membership layer, and live session mechanics were proven via the callback-forwarding branch
(`/dashboard?code=…` → `/auth/callback?code=…`, while a plain `/dashboard` → `/`).

**Owner check that closes it:** sign in with Google and load
`https://app.tantrastudio.app/dashboard` — it must render the admin shell, not the homepage.
