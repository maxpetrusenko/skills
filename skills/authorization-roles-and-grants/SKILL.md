---
name: authorization-roles-and-grants
description: "Use when granting access or fixing a user's role."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [authorization, roles, entitlements, access, grants, auth]
    related_skills: [correctness-audit, external-state-invariant-gates, verifying-delegated-work]
---

# Authorization roles and access grants

## Trigger

Use when the ask is any of: "give this account access", "make them an admin/a client", "add a role",
"the member cannot see their own area", "set up a test account so I can check", "why does this user
land on the wrong page after signing in". Also load it before changing anything that decides WHO a
caller is, or WHAT they own — those are two different decisions and conflating them is the usual root
cause.

## Iron rules

1. **IDENTITY AND ENTITLEMENT ARE SEPARATE AXES.** A role (who the caller is) and an entitlement
   (what they own) are stored, resolved and updated independently. Establish BOTH before reasoning
   about access, and never infer one from the other: a paying customer with no role row and a role
   holder with nothing purchased are both normal states in a working system. The corollary that
   catches people: an identity resolver may return the caller's **email even when it resolves the
   role as anonymous** — and if the access check authorizes on that email, entitlements work while
   the role is still wrong, which is exactly how a "wrong role" bug survives a fully green suite.

2. **ENUMERATE WHERE EVERY ROLE COMES FROM, THEN CHECK THE FALLBACK.** For each role, name the
   source: an env allowlist, a token, a store row, a claim. Whatever is left over lands in the
   default branch, and the default branch usually grants the least — so anything that *should* have a
   role but has no source resolves as a stranger and is bounced. When you add a role, add its source
   AND its default-branch exclusion in the same change.

3. **A ROLE -> DESTINATION MAPPING IMPLEMENTED IN TWO PLACES WILL DRIFT, AND THE TESTED PATH WINS.**
   Log-in routing is routinely written twice — once in a callback that handles the real sign-in flow,
   once in a shared helper used by a landing-page redirect and/or middleware. Nothing makes them
   agree: the callback path gets exercised by every real login and stays correct, while the helper's
   missing case silently sends the new role to the public/landing page. Then it hides, because the
   working path is the one everyone tests. Either make both call ONE mapping, or add a test that
   asserts they name the same destination per role. When fixing the fallback, keep it public: widening
   a `"/"` default to a member area admits every unrecognised value.

4. **A ROLE THAT IS NEVER ASSIGNED IS NOT A ROLE.** Roles are only real if something creates them.
   A reconcile/backfill that covers one population (staff, practitioners) leaves every other
   population with no role row at all, so a role-gated read returns anonymous for customers whose
   access otherwise works. Fix it at the point where identity meets entitlement (lazily, at the read),
   not by a bulk script — and follow the existing reconcile policy exactly: create only where the row
   is MISSING, never resurrect `revoked`/`suspended`/`pending`, never demote an active privileged row.

5. **NEVER GRANT ACCESS BY WRITING THE STORE FROM OUTSIDE THE APP.** This is the rule that turns a
   five-minute grant into silent data loss. When a store keeps its state as ONE document the process
   loads at boot and rewrites WHOLESALE on every save, the running process is the only safe writer: a
   SQL edit or a one-off script is clobbered by the next save with no merge, no error and no warning,
   and any mirror tables are a projection of a past import, not live data. Check how the store
   persists BEFORE writing to it. The fix for "grant access without a payment" is an in-app path:
   an admin-gated endpoint, or a boot reconcile that runs atomically with a restart. Full contract:
   `references/grant-endpoint-contract.md`.

6. **REGISTER THE GRANT WHERE THE APP ACTUALLY ROUTES ITS API.** A framework route file is inert when
   a custom server intercepts the path first — the endpoint answers 404 in production while compiling
   and passing local tests. Find the real routing surface, add the branch there, and prove it live by
   hitting it: a route that EXISTS but refuses you answers 403/401, a route that is not wired answers
   404. That difference is also your cheapest deploy discriminator.

7. **A GRANT ENDPOINT MUST BE IDEMPOTENT, NARROW, AND REUSE THE EXISTING AUTHORIZATION PREDICATE.**
   Idempotent: a second call reports "already held" and must NOT re-run the grant, because re-running
   it can overwrite a real purchase's amount or reference. Narrow: resolve the target through the
   app's OWN resolver so an arbitrary internal id cannot be granted. Reuse: call the same admin check
   your existing admin endpoints use rather than inventing a second one, and string-assert both so
   they cannot drift — authorization is exactly the place a duplicate implementation is worst.

8. **PROVE A GRANT BY READING IT BACK, NEVER BY THE WRITE'S 2xx.** A 200/201 from the grant is not
   evidence anything persisted, and idempotency means a second identical call looks like success too.
   Re-read the affected state through the app: the entitlement count for the target, and the caller's
   own rows. Show those numbers.

9. **A STATUS LIKE `pending_first_login` IS EXPECTED, NOT A FAILURE.** Granting access to an account
   that has never signed in means there is no user id to attach anything to yet. Design the row to
   complete itself at first sign-in, say so when handing the work over, and tell the user to sign in
   once — do not report a half-provisioned account as broken.

10. **AN ENV-ALLOWLIST TEST CANNOT PROTECT THE PRODUCTION ALLOWLIST.** Tests that build their own
    environment and assert the allowlist contents pass whatever production actually holds, so a wrong
    or extra privileged address in the deployed config is structurally invisible to a green suite.
    Read the LIVE value from the running process's own environment before trusting it, and compare
    sets rather than eyeballing. Same trap in reverse: a test asserting "both these addresses are
    admins" in its own fixtures documents an intent that production may not share.

11. **WHEN A PAGE IS NARROWED TO ONE ITEM, CHROME CONDITIONED ON >=2 BECOMES UNREACHABLE — DELETE
    IT.** Splitting "all my X on one page" into a picker plus one X per page routinely strands a
    switcher/jump-nav that returns null below two items; it can never render again, yet it still
    carries the very "which one is selected" affordance the split was meant to remove. Grep for
    components whose render condition can no longer be satisfied and remove them. Then convert their
    test into an ABSENCE assertion (no switcher, no tablist, no `aria-current` naming an item) plus the
    general invariant — stronger than a style diff and it catches the whole family. Feed a nav and the
    list it navigates from ONE filtered source, never the wider data set: a nav given the full list it
    no longer renders will link to an anchor that does not exist, i.e. a control that does nothing.
    Assert every in-page anchor resolves to a real element so a dangling link cannot ship.

12. **AN INVITED RECORD IS NOT A MEMBER UNTIL IT IS APPROVED — AND EVERY ENUMERATION MUST FILTER, NOT JUST THE PAGE THAT RENDERS IT.** Creating an invitation writes the record immediately with a `pending`/`invited` status, so any surface that lists the raw collection publishes an unapproved person as a team member and inflates every count; the operator reports it as "I see the invite but they were never approved". Keep ONE visibility predicate (`isApproved` / `approvedOnly` / `hiddenCount` in a shared module) and route EVERY listing through it: the main list AND its default selection, secondary team/roster surfaces, and dashboard summaries — with counts derived from the FILTERED array, never the raw one. Two states must stay non-destructive: a record with NO status is visible (a pre-status record must never vanish on deploy), and an unapproved record stays reachable by direct id with a "not approved yet" note so vetting, approval and deletion still work — a list may say how many are held back, but must not name them. Audit the public surfaces separately; they are usually already gated (404 unless approved/published), so a report like this means the OPERATOR surfaces leak. Finally, this fix lives in a client component: it is not live until the served bundle carries it.

13. **A SURFACE THAT CLAIMS TO BE PERMISSION-DERIVED MUST DERIVE ALL OF IT — A GROUP HARDCODED ON A
    SIDE PATH FAILS EXACTLY FOR THE MOST PRIVILEGED ACCOUNT.** Measured: a "one left menu" builder
    produced the Learn and My-page groups from the permission list while the Studio group was appended
    by a separate hardcoded admin branch. Every account rendered *through the permission path* — the
    owner, and studio staff holding only an action permission — got an EMPTY menu, while the default
    admin view looked perfect because it was the branch that never consulted permissions. So: ONE
    builder, every group derived, and make the wildcard explicit (`isOwner` makes `has(p)` true for
    every `p`) rather than listing the owner's permissions by hand. An action-only permission (grant,
    refund, impersonate) deliberately produces no nav item — that is a decision, not a bug, so decide
    whether such an account gets a landing surface or is a wrong grant; otherwise you ship a
    signed-in user staring at a dead app.
    **VERIFY BY RENDERING THE SURFACE FOR EVERY ACCOUNT IN THE FIXTURE SET, NOT THE DEFAULT ONE.** The
    default selection is the hand-written branch and will look right; the defect lives in the ones
    nobody clicks. Enumerate the fixture accounts, print each resolved surface, and report the count
    you checked.
    **AND BUILD THE MOCK'S OWN FRAMES FROM THAT SAME BUILDER.** A hand-written frame in a prototype can
    display a menu the builder cannot produce — the demo and the code then disagree, and that
    disagreement is what the user notices first, before any of the derived-branch detail.

## References

- `references/grant-endpoint-contract.md` — the shape of a safe in-app grant endpoint (request,
  status codes, idempotency, authorization reuse) plus the read-back verification recipe.
