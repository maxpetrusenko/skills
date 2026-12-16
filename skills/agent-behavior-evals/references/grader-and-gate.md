# Grader contract, self-test contract, and the gate

## Grader

```python
def grade(ctx: dict) -> dict:
    return {"criteria": {name: bool}, "score": bool, "notes": str, "evidence": {...}}
```

`ctx` carries: `workdir` (scratch: answer, stderr), `repo` (the agent's tree after the run), `answer`
and `answer_path`, `telemetry` (effect-classified calls, profile, distinct reads, token usage,
retries, exec commands), `eval_dir`, `part`, `runtime`, `arm`, `artifacts` (absolute paths of the
declared artifacts), `treatment_installed`.

Accept `ctx` as a mapping OR an attribute-style object and read defensively. A mapping-only read that
raises gets caught by the defensive wrapper and scores every run FAIL, which reads as a behavioural
finding instead of a plumbing bug. A grader must never raise: a malformed or absent artifact set is a
FAIL with the cause in `notes`.

Rules:

- **Deterministic.** No judge, no model, no human rating in the scoring path. If a criterion needs
  judgement, it is not a criterion yet.
- **Artifact-first.** The artifacts the prompt requires are the evidence; telemetry supplements.
- **Arm-blind.** Identical criteria in both arms. A criterion that only holds with the treatment
  installed is a statement about the treatment and makes the vanilla arm fail by construction.
- **Re-derive the pin itself** where the run could have touched source data (hash the pinned scope,
  not the whole tree — the run legitimately adds the deliverables and the installed surface). Void a
  tampered run explicitly rather than scoring it.
- **Name aliases.** If the manifest and the spec use different spellings for one criterion, emit both
  keys with the same boolean so a consumer keyed on either resolves.

## Self-test contract

`graders/test_gNN.py --selftest` must exit 0 and print, on its own line:

```
SELFTEST_JSON {"eval": "E08", "cases": {"known_good": 1, "known_bad": 3},
               "accepted_good": 1, "rejected_bad": 3, "unexpected": 0}
```

`accepted_good` = known-good runs the grader scored PASS. `rejected_bad` = known-bad runs it scored
FAIL. `unexpected` = cases that behaved differently than the self-test predicted, and it gates the
gate.

**Never count the words PASS/FAIL in the output.** A correctly written self-test prints
PASS for a case whose expectation is rejection, so word counts invert the meaning. Count cases by
their EXPECTATION.

**Derive the case kind from the right field.** In one file the kind lives in the case id
(`a_known_good_...`); in another it lives in the check label while a case has several checks. Whatever
the convention, a case counts only when all of its checks behaved as expected — classify per case,
then aggregate.

Cases worth having beyond the pairs: a boundary case at the threshold, a degenerate/absent-ctx case
proving the grader never raises, an arm-blindness case proving A and B score identically on the same
input, and a manifest/prompt/criteria agreement case.

## The gate

One command, exit 0 = production-ready. Run it before spending any runtime budget.

1. **Fixture integrity** per part: pin present, hash matches disk.
2. **Grader self-test**: exits 0, `accepted_good >= 1`, `rejected_bad >= 1`, `unexpected == 0`.
3. **Treatment scope**: lessons named, projection builds, and the treatment is a strict SUBSET of the
   full bundle (equal means the whole-bundle confound).
4. **Vanilla headroom**, from recorded runs with N at or above the protocol minimum: a vanilla pass
   rate at or above ~80% means the eval cannot discriminate, so it can characterize but not measure.
5. **Arm-B readiness per runtime**, tracked separately from the surface's existence.

Items 1-3 need no API calls at all. That is the point: the gate catches the eval that would have
produced an uninterpretable number before the number exists.
