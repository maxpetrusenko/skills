# Proving a gate runs — and gates

A green run proves a step executed. It does not prove the gate would stop anything, and it does not
prove the gate measured anything. Three levels, three proofs, none interchangeable.

## Level 1 — the rule is load-bearing

Keep a fixture pair per rule: the input that must fire, and the input that must NOT (a third-party
organization reviewed on a page that also reviews its own entity; a `Product` the site makes with a
genuine rating; a brand string in visible text but not in JSON-LD). Then prove the rule itself:

1. Run the fixture suite before the rule exists → the firing fixture must pass silently.
2. Run it after → the same fixture must fire the rule and exit non-zero.

A rule with no failing pre-change run is decoration. If no pre-change binary survives on disk, say
so and label the pre-change evidence a RECONSTRUCTION, validated by reproducing the previous
release's own proof counts and by a byte-identical finding set on a real surface — never present a
reconstruction as a byte-pin.

## Level 2 — the invocation is real

```bash
# every invocation, with file:line
grep -rn 'sd-check' .github/workflows/
# run each exactly as written, from the workflow's own working directory
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml --json /tmp/r.json
```

Read the exit code AND the summary line. Two ways this level lies:

- The step passes `--url` (live mode) instead of `--config` (dir mode). Live mode with no credential
  records a skip, reports `routes_checked=0`, and exits 0 — the config is never read, so every knob
  in it is inert. Editing the config still triggers the workflow if the config is in `on.push.paths`,
  which makes an ignored file look exercised.
- The config resolves relative paths against its own directory, so a config under `.github/scripts/`
  with repo-root paths dies with `cannot read policy` (exit 2). A `hashFiles` guard on the validator
  hides this completely, because the step never runs.

## Level 3 — CI actually blocks

The only proof that anything is protected:

1. Cut a throwaway branch from the gate branch.
2. Introduce a violation guaranteed to fire, and flip `report_only = false` in THAT branch's config
   only. Verified-fire is the requirement: a plausible-looking edit can be a no-op — generators that
   embed their own `@context` and spread it into the payload produce zero `context-missing` findings,
   so removing it from one component changes nothing. Confirm locally first (`exit 1` plus the rule
   named) before you push.
3. Push, then read the real run: `gh run list`, `gh run view <id> --log`. Required evidence:
   - the gate step's conclusion is **failure**, with the rule named in the log;
   - the deploy step is **skipped**;
   - the host's deployment list shows **no new deployment**;
   - the live artifact is byte-identical before and after (`shasum` of the fetched page).
4. Delete the throwaway branch locally and on the remote; confirm the production state is unchanged.

A run that goes red but still deploys is a FINDING, not a failed test — report it as the finding.

## Can it gate at all?

```bash
# same job, gate before deploy, no continue-on-error, no skippable if:
gh api repos/{owner}/{repo}/branches/main/protection   # 403 private-no-plan, 404 unprotected
wrangler pages project list                            # Git Provider column decides the class
```

- Gate step and deploy step in the same job, sequential → structurally blocking.
- A separate gate workflow with no `needs:` from a deploy job → cannot block, by construction.
- A **direct-upload** host project can be deployed past CI by anyone with the token — ungateable.
- A **Git-connected** host builds on push itself and never consults your workflow — so the workflow
  cannot block it, from the other direction. **It is still gateable: put the validator in the build
  command.** A wrapper that runs the build, then the validator, and propagates the exit code makes a
  violation fail the build, so nothing publishes; `netlify.toml`'s `command` points at that wrapper.
  Prove it with a throwaway PR — many hosts build only the production branch, so a bare branch push
  produces no build at all — and read the host's own signals (deploy state `error`, the failed build
  log). Some hosts post CHECK RUNS rather than commit statuses, so `commits/<sha>/statuses` is empty
  and proves nothing either way.
- With no branch protection, a red PR check is advisory and a red merge is still a merge. What you
  actually have is that a red gate blocks the DEPLOY. State it that way.

## False greens to sweep in the same pass

- A job that pipes its command through `tail` reports SUCCESS when the tests fail.
- A deploy step guarded on a secret that `exit 0`s with a warning means a green deploy step does not
  imply a deploy happened.
- A parity/coverage check whose routes are all excluded compares `sampled 0 of 0` and exits 0.
- A step that writes its own report and then exits 0 on a zero-finding result cannot be distinguished
  from a validator that never ran.

## False REDS to sweep in the same pass

A check can be red for reasons that have nothing to do with the property.

- **A block is not a missing artifact.** An `HTTP 403` on `sitemap.xml`, reported as an
  indexing-blocking error, was an edge/WAF block aimed at the fetching machine's address range: the
  identical request (method, user-agent, headers, and the same client code path) returned 200 with
  valid XML from a residential address, and the file was declared in `robots.txt`. Make the request
  from a second vantage point before believing a live failure. Then classify it: a 401/403/429 whose
  body carries an edge-block signature is an OBSERVATION naming the status and the ray id and stating
  the content was NOT verified; a 404, or a 403 the origin itself produced, stays an error.
- **Assert the right non-zero.** Exit 2 means the run broke (missing file, unread surface); a control
  asserting only `!= 0` passes while misconfigured. Assert exit 1 **and** the specific finding line.
- **Fixtures must speak the provider's wire format.** A fixture supplying lowercase `cf-ray` while the
  provider sends `CF-RAY` passes while production prints `cf-ray ?`. Read such headers
  case-insensitively in the code and copy the wire casing into the fixture.
- **Test an exemption in both directions** (a provider block page must not fail; an origin 403 or a 404
  must still fail), or the new branch swallows the very class it was written to distinguish.
