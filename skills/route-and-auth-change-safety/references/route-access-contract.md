# Route ownership + access contract

The schema and the checker that enforce it. Born from a real incident: an agent added a
"gated" onboarding route under /practitioners/self, reported it as behind the sign-in gate,
and it was not gated at all. The path was on the server's PUBLIC allowlist, `pageAccess()`
returned "public", and every role is admitted to a public page, so an anonymous GET returned
200 with only a client-side localStorage probe in front of it. The same change duplicated the
owner of that flow's auth (`team-self-profile.tsx`) and the invite email's real landing (a
static handout), and the flow docs already recorded the previous surface being removed.

## Declared fields (per route)

```json
{
  "/practitioners/self": {
    "owner": "components/dashboard/team-self-profile.tsx",
    "page_gate": "public",
    "anonymous": "200 (publicPage allowlist, gate skipped)",
    "server_gate": "skipped (publicPage allowlist)",
    "protected": false,
    "indexable": false,
    "invite_target": false,
    "auth_layer": "existing profile flow"
  }
}
```

`owner` names the component that owns auth/onboarding/redirect for the route's flow.
`page_gate` is the access classification, not a guess from the path. `anonymous` is what an
anonymous caller gets, established by an HTTP probe. `protected` is the honest flag: it is
false whenever `pageAccess()` says public, no matter how gated the surface looks.
`invite_target` is true for at most one surface in the whole system, and it has to be the one
the invite-email builder emits.

## Rules a checker can enforce mechanically

- R1 every page route is declared, and no declaration is stale
- R2 `page_gate`/`anonymous`/`server_gate` match the code, and nothing may claim `protected` while
  the access classification is public (a prefix is not a gate; an allowlist entry plus a client-side
  probe is not a gate)
- R3 `indexable` lines up with the crawl rules, including the reverse direction: a URL blocked by
  robots.txt cannot have its noindex read, so "indexable: false" has to be true by one mechanism or the other
- R4 exactly one invite landing, equal to the invite email's target
- R5 no duplicate flow owner: a route inside an existing flow is owned by that flow's component

## Where it lives (TantraStudio)

    docs/route-contract.json              the declaration
    scripts/route-contract.mjs            re-derives the facts; --write / --all / --changed <base>
    tests/route-contract.test.js          asserts the contract holds AND that the checker still fails
                                          on the incident shape, so it cannot rot into a pass
    .github/workflows/route-safety-gate.yml  path-scoped lane: any page, server.js, proxy.ts,
                                          access helper, invite-email builder or crawl-rule change

The checker reads only real sources of truth: the server's public-page allowlist, the access
classifier, the robots rules, and the invite-email builder. When the declaration and the code
disagree, the code wins and the lane fails.

## Reconstructing an incident as a test

Add the failing shape to the checker's own test file rather than trusting the gate: create the
route, declare it the way the agent declared it, and assert the checker reports the violations.
A gate nobody has seen fail is a gate nobody should trust.
