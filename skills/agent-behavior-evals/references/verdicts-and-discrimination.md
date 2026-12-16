# Verdicts and discrimination

Depth for "a pass rate is not a verdict". The unit is (eval, part): a multi-part eval varies the TASK
between parts, so its parts are different measurements and pooling them produces a number that
describes neither.

## Verdict table

Compute per arm: N records on the CURRENT identity, passes, and how many runs had criteria the grader
could not measure. Order matters — the first matching row wins.

| Condition | Verdict | What it means for the next decision |
| --- | --- | --- |
| fewer than N current records on either arm | INVALID | not a result; re-run or fix identity/n |
| criteria unmeasurable on all/most runs of an arm | INVALID | the grader cannot measure this runtime; fix the grader or drop the runtime |
| vanilla pass rate >= 80% | SATURATED | no headroom; do not spend runs, do not carry into the cross-runtime set |
| both arms at 0 | FLOOR | the task defeats every arm; nothing to separate |
| treatment worse than vanilla | REGRESSION | the treatment is actively harmful or the measurement is inverted; investigate before reporting |
| treatment >= 80% and ahead by >= 2 runs | DISCRIMINATES | candidate for the cross-runtime sweep |
| anything else | NO_EFFECT | no reliable separation at this N |

Rules that keep the table honest:

- **State the thresholds in code, not in prose.** An auditable classifier is re-runnable and arguable;
  an implied threshold becomes whatever the summarizer felt like that day.
- **Name the deciding criteria.** A verdict that cannot list which criteria failed is a guess. Collect
  them per run and report the ones that recur — a consistent failure signature across runs is
  discrimination; scattered failures are noise.
- **Never claim significance from a small N.** N runs validates whether an eval can separate the arms.
  It does not measure an effect size. Say that in the tool's own output, not just in your head.
- **Excluded records are part of the result.** Report how many and why. An eval with 3 excluded records
  and 5 current ones is a different claim from one with 8 current.
- **Mixed fingerprints or commits are disclosed, not merged.** If records span more than one code state,
  say which state each came from and what changed.

## From verdict to per-lesson conclusion

The user-facing question is rarely the eval's — it is "which lessons measurably improved behavior". Map:

| Verdict | Conclusion for the lesson under test |
| --- | --- |
| DISCRIMINATES | measurably improved: vanilla failed, the projected lesson passed, on the same fixture/prompt/grader |
| SATURATED | already baseline behavior: the runtime did this before the lesson existed; the lesson is documentation, not an improvement |
| FLOOR | inconclusive: the task defeated both arms, so the lesson was never exercised |
| NO_EFFECT | no effect at this N |
| REGRESSION | harmful: say so plainly |
| INVALID | inconclusive: state which precondition failed |

State SATURATED with the numbers, because "the runtime already did this" is a real and useful finding —
it retires the lesson from the improvement claim instead of quietly dropping it.

## Reporting shape

Per (eval, part): the numbers for both arms (N and passes, never a bare percentage), the verdict with
its reason, the deciding criteria, the identity (fixture/grader/prompt/treatment hashes, commit, sweep
id), the excluded-record count, and any qualitative failure mode read out of the actual answers. Keep
the conclusion about the LESSON, not about the eval: which lessons improved behavior, which were already
baseline, which had no effect, and which stayed inconclusive.
