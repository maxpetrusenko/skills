# Revision Re-Check Workflow (reviewer side, vN after v1)

Session case: 2026-08-14 second-pass review of article-v2.md (9 findings from
review-v1.yaml, all claimed fixed; 1 new minor found). Used by the adversarial
reviewer pass; complements `targeted-revision-edit-pass.md` (writer side).

## Sequence

1. **Hash + strategy first.** `shasum -a 256 article-vN.md` must equal the
   expected hash (mismatch = STOP, report hash_mismatch). Re-verify all frozen
   strategy hashes against the prior review's recorded values — the package
   must be untouched.
2. **Diff first, claims second.** `diff article-v1.md article-vN.md` — only the
   passages named by prior findings may differ. Any collateral edit is itself
   a new finding. Then read the writer-note to see which findings it claims
   fixed, and check each against the prior review's `required_outcome` — that
   text IS the acceptance test. The 2026-08-14 fix used the prescribed wording
   verbatim for REV-01/03/04/06 and near-verbatim for REV-02/07, which made
   verification mechanical.
3. **Independently reproduce the self-check (REV-09 class).** Run
   `anti_slop_check.py` on the new hash and compare EVERY field (sha256, word
   counts, em_dashes, not_but, glue, short_standalone, ratio) against the
   writer-note self_check. Do not trust the writer's counts — the tool
   undercounts (see SKILL.md pitfall: comma-not branch reports 0 when a
   reviewer flags 2). Manually rescan `, not ` constructions and colon usage
   (classify rhetorical-reveal vs appositive) even when the tool says 0.
4. **New-issue hunt around every edit.** Check the sentences ADJACENT to each
   changed passage, not just the changed text. 2026-08-14 example: REV-08's
   fix (scene described once) was correct, but the trim itself was the new
   issue — total words 1,606 -> 1,560, under the 1,600-1,700 floor. The
   "checklist beside the brief" definite-article opener was judged acceptable
   (pre-existing in v1, not introduced by the edit) — record the reasoning.
5. **Decentering greps need word boundaries.** Substring grep for `nous`
   matches `asynchronous`; short handles match inside longer words. Use
   `\b`-anchored patterns or manually dismiss false positives in the evidence.

## YAML artifact shapes that break the write validator

The write tool refuses invalid YAML before creating the file (write reported
as failed, file absent — retry after fixing; a failed write does NOT leave a
half-written file, so patch attempts against it fail with "Failed to read
file").

- Scalar + list under one mapping key is invalid:
  ```yaml
  revision_findings_recheck:
    REV-01: fixed        # BAD
      - note: "..."      # list after scalar
  ```
  Use nested mappings:
  ```yaml
  revision_findings_recheck:
    REV-01:
      status: fixed
      note: "..."
  ```
- Plain list scalars containing `colon+space` break parsing:
  ```yaml
  patterns_found:
    - none (issues: [])   # BAD — 'issues: ' is a mapping inside the scalar
    - "none (issues: [])" # OK
  ```
- After a successful write, confirm via the write result (verified:true /
  lint ok) and spot-check the target file hash is untouched if you re-verify.

## Verdict calibration

All prior findings fixed + only waivable/soft-contract minors (e.g. length)
=> `pass` with the minor recorded and its waiver path named in
required_outcome. Any unresolved claim/evidence issue => `revise`. Source,
truth, approval, or state-proof failures stay blockers regardless of score.
