# Uncommitted-final-fix trap (CharacterQuilt audit screen, 2026-08-26)

Situation: an agent ran an eval-style audit, and its SUBMISSION/DECISIONS
declared the work complete and pointed at a "canonical fix" commit. The repo
history had a documented concurrent-agent collision (a second agent edited the
same directory in parallel and committed on top of the first agent's work).

## What the reviewer had to establish
1. Does the claimed "complete" deliverable actually pass the graded commands on
   the CURRENT tree?
2. Is that passing state COMMITTED and reachable from HEAD, or only present as
   uncommitted working-tree drift?

## The checks that answered it
```bash
git log --oneline -3                       # actual HEAD
git diff --stat 9a35b95 HEAD               # did HEAD move past the canonical claim?
git show HEAD:audit.py | grep -c "_logical_key"        # => 0  (fix NOT in HEAD)
grep -c "_logical_key" audit.py                        # => 5  (fix IS in working tree)
git show HEAD:tests/test_campaign_audit.py | grep -c "test_audit_harness_mutates"  # => 0
grep -c "test_audit_harness_mutates" tests/test_campaign_audit.py                 # => 1
```
`make demo / test / verify / audit` all ran green on the working tree, yet HEAD
did not contain `_logical_key` or its regression test. The submission named
`9a35b95` as canonical; the live HEAD (`3ccc791` in this review, above
`551ddb1`) was different. So: **every command passes locally but a reviewer who
checks out HEAD sees the pre-fix harness** — the "41 deleted / 40 vs 45 missing"
label bug and a missing regression test.

## Verification judgment, not just commands
- Read the reporting harness output (`make audit`), don't just confirm it ran.
  Section B groups damaged plans on an identity key; grouping on `company_id`
  (blank for unresolved rows) fused six companies into one `""` bucket and made
  the labels disagree with the check. Verify the harness groups on the same key
  the coverage check uses — here `entity_key` via `_logical_key`.
- A harness fix without a committed regression test is a half-submission: check
  the tests prove the fix.

## Does an "X found myself vs taken from the agent" line hold up?
The submission claims a finding was the reviewer's own. Check the transcript for
that step actually being run (interleaved company-id-less rows at indices
12/37/61/98/149/202 — the upload's row-ids are NOT globally increasing, which
kills a naive id-order unstable-ordering detector). "Claimed in docs" != "is in
the repo/transcript."
