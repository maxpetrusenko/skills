# First-run triage: turning a gate's first report into decisions

A gate's first honest run on a real site returns real defects, rule misfires, and baseline noise in
one list, and the error band is usually large enough that the wrong reflex is to make the number go
down. Classify first, then act; each class has exactly one correct move and they are not
interchangeable.

## Classification table

| Class | How to recognise it | Correct action |
|---|---|---|
| Real defect | The message names a value in live markup that is actually wrong (typo'd host, missing required prop, inconsistent rating) and fixing the page is a one-line change. | Fix the page in the same lane, then re-run. **Never allowlist it.** |
| Rule misfire on an identity prop | The flagged prop is `url` / non-fragment `@id` / `item` / `mainEntityOfPage` and the host is a second surface the property genuinely owns. | Add that host to `[gate].allowed_hosts` — the binding is to a set, not to one host. |
| Rule misfire on a reference prop | The flagged prop is `image` / `logo` and the host is the site's real CDN. | Add the host to `[hosts].reference_allowlist`. |
| `sameAs` finding | The prop is `sameAs`. | Nothing to do on a correct validator: pointing off-host is `sameAs`' job and it is exempt from host-binding. If it fires anyway, the split is missing and the fix is in the validator, not the config. |
| Baseline or surface noise | The same finding repeats on the same route (`repeat-identical`), or duplicate route keys appear across build surfaces. | Fix surface selection or the baseline, not the rule. |
| Policy finding | Band is `info` / `warn` / `observation` and the message cites `sd-policy.toml`. | Never blocks. Re-verify the policy entry and bump `last_verified`. |

Two config changes look identical in a review and are not: `allowed_hosts` claims a host is the
property's own identity, `reference_allowlist` claims a host is a legitimate external reference.
Putting a CDN in `allowed_hosts` quietly widens what counts as the site's canonical identity.

## Promotion checklist (per class, never all at once)

1. List findings as rule × band × route and confirm every surviving error-band entry is a real
   defect; a quiet rule is not the same thing as a correct one.
2. Change strictness only in `sd-gate.toml` — it is hashed, so the change is visible in review.
3. Re-run from a clean build at the recorded SHA, paste raw output, and state the validator version
   with the numbers.
4. Promote one class, re-run, and confirm nothing else moved.
5. Prove it in CI, not on a branch: the run on the triggering ref is the evidence.

## Reporting shape that survives review

Lead with the correction if an earlier number was wrong, and name the instrument that was wrong (a
hand-built extraction, a stale build, an unversioned count) rather than blaming the site. When the
gate turns out to be more correct than the audit that prompted it, say so plainly: that is the
argument for the gate existing.
