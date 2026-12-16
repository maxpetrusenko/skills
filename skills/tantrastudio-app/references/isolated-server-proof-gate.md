# Isolated-server proof gate (prove an API change without touching dev/prod)

Use when a change lives on the API side (a route, a handler, a save path) and you need evidence
rather than reasoning: boot the real code with a scratch store, a mock Supabase and a real HTTP
client, drive the real endpoints, and diff the observed behaviour BEFORE and AFTER the change. Never
evidence an API change with a screenshot of the UI or a green unit test alone.

## 1. Seed a scratch store with the real Store class

Never hand-write the JSON. Import the store and use its real writers so the shape is
production-shaped:

```mjs
// /tmp/<lane>/seed.mjs
import { rmSync } from "node:fs";
rmSync(process.env.DATA_FILE, { force: true });
const { Store } = await import(`${process.env.ROOT}/src/store.js`);
const store = new Store({ file: process.env.DATA_FILE });
await store.ensureLoaded();
// ... then real writers: store.upsertPractitioner(...), saveDraft(...), approveRevision(...)
await store.persist();
```

## 2. Start the server (background) and drive the real API

Blank every state backend so the scratch file is authoritative, and pass the store path:

```bash
DATABASE_URL= \
TANTRA_STUDIO_SUPABASE_URL= TANTRA_STUDIO_SUPABASE_SERVICE_ROLE_KEY= \
TANTRA_STUDIO_SUPABASE_STATE_ID= \
TANTRA_STUDIO_DATA_FILE=/tmp/<lane>/store.json \
ADMIN_API_TOKEN=<token> \
node server.js
```

Then drive it with `curl`/`fetch` on the real routes. Assert on status codes AND on what the store
now holds (read it back through a second Store instance), not on log lines.

## 3. Screenshot a client-gated dashboard page

`browser_exec` is unusable here. Use the dashboard's `localStorage` token + a real headed browser if
that page is the only proof you can get — but for an API lane prefer section 3b/3c, which produce
text you can diff.

## 3b. Proving an AUTH-GATED path (production mode + a mock Supabase auth)

A route that resolves identity through Supabase needs `NODE_ENV=production` (otherwise
`src/auth-me.js` answers `role: 'admin'` for anonymous requests and every gate looks open) plus a
local Supabase stub that answers `/auth/v1/user`. Two nearly identical stubs exist in the wild; the
one that works here:

```js
// /tmp/<lane>/mock-auth.mjs
import { createServer } from "node:http";
const users = { "user-approved": "approved@example.com", "user-fresh": "fresh@example.com" };
createServer((req, res) => {
  const token = String(req.headers.authorization || "").replace(/^Bearer /, "");
  if (req.url.startsWith("/auth/v1/user") && users[token]) {
    res.writeHead(200, { "content-type": "application/json" });
    res.end(JSON.stringify({ id: token, email: users[token] }));
    return;
  }
  res.writeHead(401, { "content-type": "application/json" });
  res.end(JSON.stringify({ error: "invalid_token" }));
}).listen(4599, "127.0.0.1");
```

Run the server with `NODE_ENV=production SUPABASE_URL=http://127.0.0.1:4599 SUPABASE_ANON_KEY=anon`
(plus the blanked `DATABASE_URL`/service-role vars from section 2) and the token IS the identity:
`Authorization: Bearer <token>`. Cast the identities through the REAL writers so the store is
production-shaped — `store.acceptInvite(invite.token, { id, email }, {})` for a fresh practitioner,
`store.upsertAppMembership({ userId, role: 'practitioner', status: 'active' })` for the scope, and
`saveDraft`/`submitForReview`/`approveRevision` from `src/practitioner-profile.js` for an APPROVED
page (then `hideProfile` / `setListing(id,'private')` / `holdProfile` for the offline cases).

Worked example: the 2026-09-22 invite-scope fix proved 201/403 on all four invite paths in both
runtimes, and the same matrix with the identity removed proved the anonymous path — which is exactly
the case dev mode cannot show you.

## 3c. Proving a SAVE path: the state endpoint, BOTH runtimes, and BEFORE/AFTER

Two extras turn the harness into a save-path proof.

**Mock the state backend too, not just auth.** `next start` loads `.env.local` on its own, so
the service-role key reappears inside that runtime and the store then tries to read
`tantra_state` over REST — against a stub that 404s, retries eight times and boots with EMPTY
state (`supabase_state_404`, every practitioner missing). Add a state branch to the stub and the
two runtimes behave identically:

```js
if (url.pathname.startsWith("/rest/v1/tantra_state")) {
  if (req.method === "GET") return send(res, 200, []);   // no remote row -> falls back to DATA_FILE
  return send(res, 204, null);                            // writes dropped; the store stays in memory
}
```

**Run the proof in BOTH runtimes and diff them.** `server.js` answers `/api/practitioner-profile/self`
with its own dispatcher while almost everything else is proxied to Next — they have drifted before,
so a proof on one runtime proves one runtime. Loop the same probe over `node server.js` and
`npm exec next start -p <port>` and keep both JSON results; identical output is the finding.

**Seed per runtime, not per run.** The store writes its local file even with the Supabase backend
enabled (`!postgresStateEnabled()` is true), so a second runtime inherits the first runtime's
mutations and your counts drift. `rm -f "$DATA_FILE"` + re-seed before each runtime.

**BEFORE and AFTER are two runs of the same script.** Run it on the unmodified tree first, keep
`proof-BEFORE-<runtime>.json`, implement, re-run, diff. The BEFORE output is what makes the AFTER
output evidence rather than a claim, and it is also how you discover that your bug report and the
real root cause are different things.

**KILL LEFTOVER LISTENERS OR THE PROOF LIES.** The single worst failure mode here: a server from a
previous run still holds port 3298/3299/4599, the new run's bind fails silently, and the probe
happily talks to the OLD process running the OLD code — you then read "the fix did nothing" (or
"the fix works") from a stale binary. Before every run: `pgrep -fl 'server.js|next start'`, kill
them, and confirm `lsof -nP -iTCP:3298 -iTCP:3299 -iTCP:4599 -sTCP:LISTEN` is empty. A probe
result that contradicts the source diff is a stale listener until proven otherwise.

**Read the probe's own assertions sceptically.** A "did the text land" check that searches the raw
response body will report `landed: true` on a 422 whose error message QUOTES the declined text.
Assert on the revision numbers and on a read-back of the store, not on a substring of the body.

## 4. Close out

- `lsof -ti tcp:3199 | xargs -r kill` when done; the scratch dir is disposable.
- **Never `git add -A` in this tree** — it routinely carries ~200 dirty entries from
  parallel lanes, so a commit needs explicit paths.
- Record the timestamps in UTC (`date -u`) if you are appending to a `docs/logs/<date>.md`
  that already uses UTC.
- `gh` on this Mac needs the proxy vars unset (`env -u HTTP_PROXY -u HTTPS_PROXY gh run list -R
  maxpetrusenko/TantraStudio ...`) or every call dies with a TLS/`x509` error; `gh run view <id>
  --log-failed` is how you read a red job, and reading the failing STEP matters (a run can be red
  from a report-only job while the deploy step succeeded). Landing the fix is the lane, not a push:
  push the branch, `gh pr create`, `gh pr edit <n> --add-label merge-queue`, then watch
  `gh run list --workflow "Build & Push Image (off-VPS)"` and prove the live result with
  `curl -s https://app.tantrastudio.app/api/status` (`release.sha` must equal the landed commit).
