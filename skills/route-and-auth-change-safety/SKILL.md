---
name: route-and-auth-change-safety
description: Use when changing routes or auth gates in a live app.
---

# Route and auth changes in a live app

Both directions of this change fail quietly. Retiring a route orphans the links that
pointed at it; widening a gate leaks data that was already fetched. Neither is visible in
the happy-path click-through the change was built from, and both ship looking fine.

## Retiring, renaming, or redirecting a route

Before deleting or redirecting a route, grep every inbound link and classify it:

| where to look | the question |
|---|---|
| anchors, `href`s, emails, post-payment redirects | does it still land somewhere that does the thing it promised? |
| the ANONYMOUS path | can a signed-out visitor still reach what they need? |

- **A redirect preserves the hop, not the capability.** A route that rendered a form for
  signed-out visitors is a *capability*. Redirecting it to a gated route hands every link
  that pointed there a dead end. The links that break are exactly the ones whose audience
  has no session: emailed links, post-payment "go to your X" pages, in-app recovery links.
- **The signed-out path is the one nothing tests.** Walk it explicitly after any route
  change. A browser spec that starts from a logged-in stub can never see it, so it stays
  green while a paying customer meets a wall.
- **Assert links RESOLVE, not that they exist.** `expect(anchors).toContain('/courses')`
  passes while `/courses` returns 404 on that origin. Assert the status of the target, on
  the origin the link is actually rendered on — marketing and app origins differ.
- **One canonical destination per job.** A second page for the same content is how the
  entry point gets orphaned in the first place. If anonymous and signed-in callers need
  different things from the same URL, branch INSIDE the route (server-side, before
  render) instead of splitting it into two URLs.

## Widening or adding a gate

- **Branch the server-side FETCH before you branch the render.** In a server-rendered or
  RSC app, data fetched in a server component rides into the response payload and is
  readable in view-source even when nothing renders it. A page-level
  `if (!isAdmin) return null` does not undo the fetch. Branch where the data is loaded —
  dynamic-import the admin-only component so its fetching code is never reached at all for
  a non-admin role.
- **Prefix matchers silently un-gate children.** A gate shaped like
  `startswith(prefix + '/')` means removing the parent prefix also opens every child,
  including an admin console that inherited the parent's protection. Re-list the children
  explicitly in the same change, and make unrecognised children fail CLOSED (default deny)
  so a new sub-page is locked until someone deliberately opens it.
- **A client-side gate is UX, not a boundary.** A client gate whose states are only
  checking/anonymous/admin shows a signed-in member a sign-in wall, and it is not
  enforceable anyway. Enforce server-side with the SAME predicate as every other gate; a
  second, parallel notion of "who may see this" is how the two drift apart.
- **Branch both ends of the redirect contract.** Fixing a role-to-destination map means
  fixing the middleware gate and the destination page together; one without the other
  bounces the newly-created role straight back to the public page.

## Adding a route behind a custom server dispatcher

A framework route is not live until the process that answers the port knows about it. When the
app runs its own HTTP server in front of the framework (a Node `server.js` that catches `/api/*`
and delegates some paths to the framework), a new endpoint needs TWO registrations, and each
missing one has its own signature:

| what is missing | what the caller sees |
|---|---|
| the dispatcher does not name the path | 404 in the server's own shape (`{"error":"not_found"}`) |
| the path is dispatched, the route does not authorize | 200 to anonymous callers — an open proxy |
| the path only reaches the server's legacy auth branch | 403, the bare word a UI renders when an agent says the route was added |

- **Check the ORDER of delegation versus the gate.** If the dispatcher hands the path to the
  framework BEFORE running its own authorization, no upstream check ever sees that request, so
  the route must enforce access itself — with the app's shared helper (a route-support module's
  `authMemberOk(request, store)`-style call), not a hand-rolled header test, which a bogus token
  passes and which proves only that the client sent something.
- **Give the new route a named refusal** (`401 {error:'places_unauthorized'}`) instead of letting
  the generic 403 stand in for it: the response then says which layer refused, which is the
  difference between a five-minute diagnosis and an afternoon.
- **A framework route only exists for that server once the app is BUILT.** Neither a running dev
  server nor a second one (a framework usually refuses a second dev instance on the same project
  directory, so a spare port is not a workaround) proves the new path; build and boot the
  production runtime on a spare port instead.
- **Never assume a config/env name.** Read the app's config module for the variable it actually
  reads before setting a token: a plausible prefixed name sitting next to the real one is
  silently ignored, and every gated request 403s while the token "is set".
- **Assert both registrations in a test that reads the two files** (the dispatcher's dispatch
  entry and the route's own auth call). Two silent failure modes with opposite symptoms is
  exactly the shape a later edit reopens.

## Deriving access from the code that decides it

When you write the contract (or any checker that states what a route's access IS), re-derive the
facts from the module that actually decides, inside the gate. Never hand-copy the verdicts into the
declaration: a copied value is a second opinion that drifts the moment the classifier changes.

- **An admit predicate can make a classification equivalent to "everyone".** A gate that resolves
auth only for paths it considers non-public, feeding a classifier whose `public` verdict admits every
role, serves anonymous callers 200 even for paths absent from its allowlist. So "is this protected"
is answered by the classifier's verdict PLUS the admit predicate — not by whether the dispatcher
skipped its auth step, and not by allowlist membership alone.
- **Read the decision function's whole body, and read its call site.** A parse that misses one clause
in a boolean chain silently mis-states an entire route group: a `path === '/' ||` clause that a
`startsWith`-only regex dropped made the root derive as gated and redirected for anonymous callers,
when the root is in fact the public door. Check the call site too — one dispatcher may special-case
paths (a dedicated public response) before the generic gate ever runs.
- **Spot-check derived values against behaviour you already know before shipping the gate.** Compare a
few derived verdicts with a known-true probe (the anonymous GET of a route you have watched return
200, the door, a public directory). A derived value that contradicts a probe means the parser is
wrong, not the probe: fix the derivation first, then trust the gate.
- **Key the declaration on exact paths and the artifact on tree hashes.** Prefixes and branch names
are how a wrong verdict gets generalised to siblings that do not share it.

## Verify by probe, not by reading

Boot the production runtime and assert HTTP status + `Location` for the ALLOWED and the
REFUSED cases, and grep the raw response body — flight payload included — for a canary.
Always with a **positive control**: prove the canary IS reachable for an authorised role,
or a clean grep proves nothing. A client-rendered input will not appear in `curl` output;
assert its container copy server-side and leave the rest to the browser spec.

For a NEW route the probe matrix is four cases, and all four get quoted: anonymous, bogus token,
valid token, malformed input. A route proven only with a valid token has not been proven.

## Route ownership: the preflight before any new route, gate, redirect or onboarding surface

Answer every line below from the code and from a probe, never from a path prefix:

- which existing component or route owns this flow's auth and redirects (grep the sibling paths)
- what the flow docs say, including whether a surface of this kind was already removed and why
- what the server/middleware gate actually does for the path (the public allowlist, the access classifier)
- what an ANONYMOUS request gets, at HTTP level. A 200 means there is no gate
- what a signed-in request gets and where it lands
- which inbound links or emails point at the old surface, and whether this change replaces it or duplicates it
- whether the same UI already exists inside the flow

Rules that follow from those answers:

- A path prefix is not a gate. Membership of a public allowlist plus a client-side token probe is not
  a gate. Only a server-side refusal (redirect or 401 on an anonymous GET) is a gate.
- If auth/onboarding/redirect logic already exists in a component or flow, extend that owner unless a
  doc records the architectural reason for a new one. A new route plus a new door for an existing flow
  is the failure mode, not a style preference.
- Declare the route in the repo's route contract in the SAME change (owner, page_gate, anonymous,
  protected, indexable, invite_target, auth_layer). Schema, rules and the TantraStudio file paths:
  `references/route-access-contract.md`.
- Exactly one surface owns the invite landing, and it must be the one the invite-email builder emits.
- Verify before claiming: the anonymous GET of the real URL, and the committed test file (`git show
  <sha>:<path>`), not the intention to write one.
