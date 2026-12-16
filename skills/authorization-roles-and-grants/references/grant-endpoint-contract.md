# The grant endpoint — contract and proof

The class of problem: a role or entitlement is normally created by a real user action (a purchase, an
invite, an approval), and now someone needs it created WITHOUT that action — for a test account, a
comped client, or a migration. Rule 5 says the app is the only safe writer, so this is an in-app
endpoint. This file is the shape it should take and the proof that it worked.

## Before you write it

1. **Find out how the store persists.** One wholesale-rewritten document (a single JSON/jsonb row
   loaded once at boot) means nothing outside the app may write it. A per-row relational store means a
   script through the store's own API is acceptable. Do not guess — read the persistence layer.
2. **Find the real routing surface.** A custom server that intercepts the API prefix makes framework
   route files inert in production. Grep for where the existing endpoints in that family are declared.
3. **Find the authorization predicate already in use** by the nearest existing privileged endpoint.
   You are going to reuse it, not invent one.

## Request shape

    POST <admin-route>/grant-<thing>
    { "email": "<subject>", "<target>": "<key-or-id>" }

Rules that matter more than the shape:

- Resolve `<target>` through the app's OWN resolver (the same one checkout/entitlement uses). A raw
  internal id accepted from a request body is an authorization hole.
- Validate the subject: a missing/malformed address is `400`, not a silent no-op.
- Resolve the target BEFORE touching state, so an unknown target is a `400` that lists the valid ones.

## Response and status codes

| Case | Status | Body |
|---|---|---|
| authenticated but not privileged (any other role, unknown token) | `403` | `{"error":"forbidden"}` and NOTHING else — read no body field before this check |
| missing/invalid subject | `400` | `{"error":"invalid_email"}` |
| unknown target | `400` | `{"error":"unknown_target", ...valid targets}` |
| created | `200` | `granted: true` + target key + the resulting entitlement status |
| already held | `200` | `granted: false` |

On the "already held" branch, do NOT call the grant function again. Re-running it can rewrite a real
purchase's amount/reference and can re-trigger a notification email. Return early instead.

## Authorization

Reuse the exact predicate of the neighbouring admin endpoint, and add an assertion that both reference
the same check. Authorization is the worst place for a second implementation, and a test that pins
them together is cheap.

Where a global gate already refuses non-privileged callers for the route's path, keep the handler's own
check anyway: the global gate only runs in one runtime, and the handler is what protects the other.

## Idempotency details worth testing

- Call twice: second call is `granted: false`, no duplicate row, no notification.
- Grant target B to a subject already holding A: A is untouched.
- Grant by the target's human name/alias: resolves to the same target as its key.
- Grant to an address with no account yet: succeeds, and the payload says the completion is deferred
  (e.g. `pending_first_login`) rather than pretending the account is fully set up.

## The read-back proof (do this, not the 2xx)

After granting, verify from the app's own read path:

    # the target's totals and the subject's own rows, read through the app
    GET <admin-route>?... | jq '.targets[] | {key, enrolledCount}'
    # expect the count to have moved by exactly the number you granted
    ... | jq '.enrollments[] | select(.email=="<subject>") | {targetKey, status, createdAt}'

Report the counts before and after and the subject's rows with their status. A grant that returns 200
and does not appear here did not happen — and if the store is one wholesale-rewritten document, a
"missing" grant is the expected result of a write that went around the app.

If the row tables are a projection, do not verify with SQL against them: they can disagree with live
state in both directions, and the live read is the only authority.

## Handing it over

Tell the user what to DO, in one line: which address to sign in with, what they should see, and that
the first sign-in is what completes the provisioning. A grant nobody can reach is not delivered work.
