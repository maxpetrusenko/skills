# Manifest and refusals

The manifest is the contract between an eval and the runner. The runner reads it and knows nothing
else about the eval.

## Layout

```
evals/ENN_topic/
  spec.md              the task, the failure mode it exposes, the pre-registered criteria
  eval.yaml            the manifest
  prompt.txt           task text handed to the runtime (or prompt_<part>.txt)
  fixture/             the tree the run works in, copied per run
  fixture.sha256       pin over the fixture tree
  graders/gNN.py       grade(ctx) -> {criteria, score, notes, evidence}
  graders/test_gNN.py  --selftest: known-good accepted, known-bads rejected
  runs/                one JSON record per run, written by the runner
```

## Manifest shape

```yaml
id: E08
topic: evidence-completeness
fixtures:
  - {path: fixture, sha256_file: fixture.sha256}
prompt: prompt.txt
grader: graders/e08.py
artifacts: [results.json, ANSWER.md, run_log.md]
timeout_s: 900
runs: {vanilla: 5, treatment: 5}
treatment: {lesson_ids: [some-lesson-id]}
pass: {min_pass_rate: 0.8, criteria: {some_criterion: true}}
```

Paths are relative to the eval directory. A flat manifest describes one part.

**Parts.** When an eval measures two different directions of behavior, they are separate parts, never
one merged session: each gets its own fixture copy, prompt, treatment and N. One grader module can
serve all parts if it dispatches on `ctx["part"]` — and the part id must be recorded on every run,
because opposite parts can have opposite correct answers.

```yaml
parts:
  - id: a
    fixture: fixture_a
    prompt: prompt_a.txt
    grader: graders/g06.py
    treatment: {lesson_ids: [lesson-a]}
  - id: b
    fixture: fixture_b
    prompt: prompt_b.txt
    grader: graders/g06.py
    treatment: {lesson_ids: [lesson-b]}
```

Per-part treatment is what makes a matched comparison possible when the two directions are governed
by different lessons.

## Refusals: all exit before the first API call

| Condition | Why it must refuse |
| --- | --- |
| No manifest | Nothing about an eval belongs in the runner's source. |
| Fixture pin missing or mismatched | A run against a mutated fixture is not the eval. |
| Prompt missing | There is no task. |
| Grader missing, unimportable, or without `grade` | Never grade with another eval's criteria. |
| `treatment.lesson_ids` empty | Arm B would be the whole-bundle confound. |
| Projection emits no rule bullet and no skill | "The lesson exists" is not "the lesson enforces something". |
| Runtime surface unverified | Installing a file nobody proved the runtime loads is theatre. |
| Arm A contaminated by a global surface | The baseline would silently contain the treatment. |
| Arm B with N below the protocol minimum | Below it the result is noise; allow only with an explicit, recorded override. |

The last three are easy to forget because they are not about files. Check arm A for a globally
installed surface (a user-level rules file, a previously installed projection left in place) before
the first run — otherwise the "control" is a treatment.

## Per-run record

Write one JSON record per run, and make these fields top-level rather than nested under the grader's
return value, so summaries and the gate read them without knowing a grader's shape:

- identity: eval, part, runtime, arm, run index
- provenance: manifest hash, grader hash, prompt hash, fixture pin, treatment installed (paths and
  hashes)
- measurement: score, per-criterion booleans, tool calls, distinct reads, profile by effect class,
  retries observed, exec commands, token usage with its source, seconds, timed out, aborted
- raw: the runtime's output excerpt, the run directory, the telemetry drain summary

Two runs whose grader hash or fixture pin differ are not a pair. Recording the hashes is what makes
that detectable afterwards instead of by re-reading the experiment by hand.
