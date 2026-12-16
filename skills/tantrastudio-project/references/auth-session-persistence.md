# Staying logged in: access/refresh cookies and the session gate

Why members get bounced to the login page, how the refresh actually works, and what a
"still logged out" report does and does not prove.

## The architecture

- **Access token** in a short-lived cookie (`tantra-auth-token`). Supabase access tokens expire
  in **15 minutes**; that expiry, with no refresh logic anywhere, was the original cause of
  "it logs me out every 15 minutes".
- **Refresh token** in an `httpOnly` cookie (`tantra-refresh-token`, 30-day `Max-Age`), so the
  SERVER can refresh during a hard navigation/reload — a browser-only fix cannot, because the
  server never sees `localStorage`.
- **Client** (`src/auth-session.js`): `refreshSupabaseSession` + `fetchWithSessionRefresh`, with
  a single-flight guard so N concurrent 401s produce ONE token rotation, not N.
- **Server**: `src/server-session-refresh.js` (`refreshSessionAtGate`), called from `server.js`
  around the `proxy.ts` gate, so a reload with a dead access token is refreshed in place rather
  than redirected.

Two real bugs found in this code are written up in `references/flaky-suites-and-gates.md` — the
identity memo that outlived its token, and the handoff that raced its own cookie write. Read
that file before touching any of this.

## The migration trap: a session that predates the fix cannot be refreshed

**The `httpOnly` refresh cookie is only ever created by the credential handoff at SIGN-IN.**
A session established before that code shipped has an access cookie and NO refresh cookie, so
the gate has nothing to spend and bounces the user — with the refresh logic working perfectly.

Consequences:

- "I am still logged out" after a session fix is **expected** until one fresh sign-out/sign-in
  has happened. Say that plainly and ask for the one sign-in; do not go re-reading the gate.
- Never conclude the refresh path is broken until you have seen a bounce **after** a fresh
  sign-in. An un-refreshed legacy session is the null hypothesis that explains the symptom
  without any defect.

## The rotation trap (general to rotating refresh tokens)

Supabase **rotates** the refresh token: each successful refresh invalidates the previous one.
So the refreshed value must be persisted every time — a refresh that drops the new token works
once and then fails forever. And if TWO independent holders refresh the same token (browser
`localStorage` and the server cookie), whichever refreshes first invalidates the other's
value: the next request from the loser is refused and the user is bounced. There must be ONE
refresher — this app resolves it in favour of the server (`serverRefreshIsAuthoritative`);
anything that re-introduces a second independent refresher re-creates the bug.

## Verifying a session fix against production

- **Registered, not just written.** Both credential routes answer `401 auth_required` to an
  anonymous request while a non-existent sibling path answers `403` — the paired control in
  `references/deploy-verification.md`.
- **The deployed bytes contain the fix:** `grep -c refreshSessionAtGate /app/server.js` in the
  container (expect ~3 call sites), plus `/app/src/server-session-refresh.js` present, plus the
  cap line in the deployed `src/auth-me.js` (`Math.min(Date.now() + <ttl>, tokenExpiryMs(token))`).
- **Byte parity** of the shipped sources against the commit, as always.

## When a bounce recurs anyway: the diagnostic gap is the finding

The gate logs its decision (`resolve {path, hasAccess, hasRefreshCookie, cookieNames, role}`)
**in the test harness, not in the product** — so production logs cannot explain a real bounce,
and re-reading them is wasted effort. If a fresh sign-in still bounces, the next action is to
land a low-noise gate log line in the product and reproduce once, not to keep theorising about
cookie flags.
