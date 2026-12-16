---
name: agent-behavior-evals
description: "Use when running paired A/B evals of agent instructions."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [evals, agents, ab-testing, graders, telemetry, instruction-surfaces]
    related_skills: [verifying-delegated-work, mlops-evaluation-workflows, subagent-fanout-operations]
---

# Agent Behavior Evals

## Trigger

Load this when the deliverable is evidence that an INSTRUCTION SURFACE changes agent behavior — a
rules file, a skill, a playbook, a system prompt — or when someone hands you such a result and you
have to decide whether it supports the claim. The unit of work is an eval: a task fixture, a
deterministic grader, a treatment projection, and N paired runs per arm.

It is not the same class as benchmark scoring (`mlops-evaluation-workflows`) — nothing here is a
score on a public suite. The thing under test is your own instructions, the measurement is a
deterministic reading of the artifacts a run leaves behind, and the failure mode is an experiment
that cannot answer its own question.

## The rules that make a result interpretable

**Change one surface per arm.** Arm A is vanilla. Arm B installs the projection of the named lessons
and nothing else. An arm B that installs the whole bundle changes several surfaces at once, so any
difference (or absence of one) is unattributable — report such a result as uninterpretable and say
why, never as "no effect measured". The cheapest way to enforce this: make the runner refuse arm B
when the manifest names no lesson, and assert the treatment is a STRICT SUBSET of the full bundle
(equal to it means it is the whole-bundle confound wearing a manifest).

**Name the matched lesson per eval, and treat a missing lesson as a finding.** When an eval tests a
behavior no lesson claims, arm B cannot be built without faking the comparison: refuse it and report
"no treatment exists for this behavior" as coverage information. Do not borrow a neighbouring lesson
to make the table look complete.

**The runner knows nothing about any individual eval.** Every eval declares id, fixtures, prompt,
grader, artifacts, timeout, run counts, treatment and pass criteria in its own manifest; the shared
runner loads that contract. Adding an eval is a data change plus one grader file. A runner with a
per-eval branch in its source is the thing to refactor the moment a second eval needs a different
fixture shape.

**Refuse before the first API call.** Everything checkable statically is checked statically: manifest
present, prompt present, grader importable, fixture hash pinned and matching, treatment non-empty and
not empty-after-build, runtime surface verified, arm A uncontaminated, N at or above the protocol
minimum. A refusal costs nothing; a run that was never the eval costs the whole budget and pollutes
the results directory. Full refusal table: `references/manifest-and-refusals.md`.

**Own the evidence, not just the runs.** Ownership is not PID liveness: a killed parent leaves
children whose own PID is alive, so a stale chain goes on writing records nobody can attribute, and
two sweeps can interleave records for the same eval/arm/run. Own the right to write with a
kernel-enforced `flock` on one lease file (the kernel releases it on SIGKILL, so a child can PROVE at
the moment it acts whether it still owns the evidence), with the sweep id and owner recorded beside
it. Re-check ownership immediately before EVERY side effect separately — before invoking the runtime
and again before writing the record — never once at startup. A child that has lost the lease exits
without touching telemetry or results. Launching a new sweep rewrites the lease, which invalidates
every child of the old one, so "replace the sweep" and "the old sweep stops" become one operation.
Recipe, the three leak scenarios to self-test, and what a fingerprint should cover:
`references/sweep-ownership-and-identity.md`.

**Isolate the arms from each other's side effects, and prove it before the first run.** Two arms that share a clone, a working tree, or any namespace either one can write (branches, PRs, issues, archive tags, caches) are not measuring instructions — they are measuring the interaction, because the sibling's artifact can land INSIDE your arm's window and change its outcome. An arm reported as blocked, failed or no-op is often its own correct guard reacting to the other arm's output, which reads exactly like a capability difference. Give each arm its own clone reset to the pinned tip, serialize the arms (no timestamp overlap between their run windows), empty the shared namespace before each arm starts, and enforce it with a guard that exits non-zero behind a greppable line — then NEGATIVE-CONTROL that guard against the known-bad state so you have seen it fire. When arm independence cannot be shown in the artifacts, classify the comparison invalid instead of reporting it. Recipe, detection checks and reporting rules: `references/arm-isolation-and-fairness.md`.

**Grade from artifacts first, telemetry second.** Core criteria read files the run was required to
produce; telemetry supplements (did it search before reading, how many tool calls, which classes).
Grading a criterion on telemetry alone makes the criterion hostage to whichever runtime emits
envelopes, and it cannot survive a runtime that reports nothing. Never put an LLM or a human in the
scoring path. Grader contract and self-test contract: `references/grader-and-gate.md`.

**Prove the surface LOADS before running an arm on it.** A file at the documented path is not
proof the runtime reads it, and "the lesson exists" is not "the lesson enforces something". Probe
with a clean session and make the model reproduce the installed text. Recipe and per-runtime
handling: `references/surface-loading-probe.md`.

**Gate the eval before spending runtime budget.** An eval is production-ready only when fixture
integrity passes, the grader's self-test accepts at least one known-good and rejects at least one
known-bad, the treatment is scoped and builds, and vanilla is not at ceiling. Vanilla passing at a
high rate means the eval cannot discriminate: it may still be worth running as characterization, but
it cannot measure an improvement.

**Record enough per run that a mid-experiment edit is detectable.** Score and per-criterion booleans
at the top level, plus the grader's own hash, the manifest hash, the fixture pin, the prompt hash,
and what the treatment installed with its hashes, plus the sweep id, the commit and the arm's run
index. Pairs of runs whose grader hash differs are not a pair.

**Compute the live identity with the SAME call the writer used.** The filter that decides whether a
record is current must derive each hash from the runner's own loaders (`load_grader`, `load_prompt`,
the fixture-tree hasher) — a second implementation drifts, and it drifts specifically in the
direction that looks like a stale sweep. The manifest field is the prompt's FILENAME, not its text,
so hashing it excludes every valid record as mismatched. Make the filter per PART, not per eval: an
identity taken from the first part marks every other part's records stale whenever parts have
different fixtures, prompts or graders. Keep it fail-closed (exclude and report) rather than counting
a record it cannot verify, because a filter that fails closed surfaces its own bug as "0 current"
instead of as a wrong pass rate.

**Label unavailable metrics instead of leaving ambiguity.** Some runtimes do not report token usage;
record the field as unavailable WITH the reason (which output format does not carry it) rather than
an empty value, so a reader can tell "not reported" from "not collected".

**A pass rate is not a verdict.** Classify each (eval, part) — never pool the parts of a multi-part
eval, they are different measurements — into exactly one outcome: discriminates, saturated (vanilla
at ceiling), floor (nothing passes), no effect, regression, or invalid (identity, N or measurability
cannot support any verdict). State the thresholds in the tool so the rule is auditable rather than
implied, name the criteria that actually decided the failures, and say plainly that N runs validates
whether the eval discriminates and does NOT establish an effect size. Table and the mapping from
verdict to per-lesson conclusion: `references/verdicts-and-discrimination.md`.

## Pitfalls

1. Classifying generated paths by SUBSTRING when the path has no leading separator. A projection
   emits `skills/<name>/SKILL.md`, so a `"/skills/" in rel` test is false for exactly the files it
   exists to catch: they are classified as the runtime's RULE file, their bodies are copied over the
   rules file (several files into one target, last write wins), and their prose is counted as rule
   bullets. Arm B then installs a no-op that still looks installed. Classify by path SEGMENT
   (`"skills" in rel.replace(os.sep, "/").split("/")`), and use that one predicate in the projection,
   the emptiness check AND the installer so they cannot disagree.
2. Calling a generated file "non-empty" from a line count. A multi-line comment's second line has no
   comment marker, so it counts as content and an empty projection reads as populated. Strip
   comments (dot-all) before counting, and count only structural markers (bullets) — then a
   treatment that projects nothing is refused instead of silently accepted.
3. Overwriting a child's identity with the parent's while merging config. A parts-merging helper that
   assigns the manifest's `id` into every part collapses a two-part eval into one id: the part filter
   matches nothing and both parts run as one. Keep child identity under its own key (`part_id`).
4. Trusting a probe's negative verdict about a runtime before proving your own install. A mis-install
   makes a clean session truthfully report the absence of the thing, which reads as a property of the
   runtime. Print the installed tree and its hashes, confirm the payload landed where the runtime
   looks, then re-probe (see `verifying-delegated-work` for the general form).
5. Counting the words PASS/FAIL in a self-test's output. A correct self-test reports "PASS: known-bad
   run was rejected", so word counts invert the meaning. Require a machine-readable outcome line
   counting cases by EXPECTATION.
6. Writing a criterion that can only hold when the treatment is installed. That is a statement about
   the treatment, not a criterion, and it makes the vanilla arm fail by construction — the eval proves
   nothing while looking decisive. Criteria must be blind to the arm.
7. Spreading a single eval unit across parallel agents. The fixture, prompt, grader and treatment for
   ONE eval interlock; splitting them across lanes produces a grader that disagrees with its own
   manifest. Fan out across evals, never inside one.
8. Trusting a process as proof of ownership. A killed parent leaves children whose own PID is
   perfectly alive, so "is my process still running?" answers yes and the stale sweep keeps writing
   records. Own the right to write with a kernel-released lock, and re-check it before every side
   effect rather than once at startup.
9. Two implementations of one hash. The writer records the hash of one thing and the checker hashes
   another — a filename instead of the file's text, or the first part's fixture instead of that
   part's — so the filter excludes every good record and the failure reads as a stale sweep. Derive
   both sides from one function.
10. Proving a negative with an exit code. "The superseded sweep did not start work" needs three
   assertions: the exit code, a sentinel proving the runtime was never invoked, and a before/after
   snapshot proving no record changed. Compare SNAPSHOTS, not set differences — record filenames are
   deterministic, so a re-run overwrites a file and the set difference is empty even though work
   happened.
11. Leaving a self-test pin that asserts a former precondition. A pin can be correct when written and
   wrong two edits later (a grader pinning the treatment as EMPTY is right only while no matched
   lesson exists). When the artifact the pin constrains changes, rewrite the pin to the stronger
   current invariant — exactly one named lesson, and that lesson declares this eval — never delete it.
12. Running another agent in the repo while a telemetry-attributing sweep is live. Concurrent sessions
   in the same tree land in the same attribution window, so a probe started for convenience corrupts
   the runs being measured. Serialize: no probes and no side experiments until the sweep stops.

## Workflow

1. Write the eval's spec: the task, the failure mode it exposes, the pre-registered criteria.
2. Build the fixture deterministically and pin it (`sha256` over the tree, stored next to it).
3. Write the prompt so the required artifacts are unambiguous; grade from those artifacts.
4. Write the grader and its self-test; make the self-test prove the grader accepts a known-good and
   rejects each known-bad.
5. Write the manifest; declare the matched lesson(s) per part.
6. Run the gate. Fix what it flags before running anything.
7. Probe the treatment surface on the runtime you are about to measure.
8. Take the sweep lease, then run arm A, then arm B, same fixture, same prompt, same runtime version,
   same N, serialized; the ownership re-check lives inside the runner, not in the launcher.
9. Classify each (eval, part) from artifacts: read the failing criteria and the answers, not just the
   scores, then assign one verdict.
10. Summarize per arm with N, per-criterion counts and the honest gaps; mark any uninterpretable
   comparison as such, and state which records were excluded and why — including any mid-sweep change
   to non-grading tooling that is visible in the records.

## Verification checklist

- [ ] Arm B is the projection of the named lessons and a strict subset of the full bundle.
- [ ] Every refusal path exits before the first API call, including an empty-after-build treatment.
- [ ] Grader is deterministic, artifact-first, arm-blind, and its self-test prints expectation counts.
- [ ] Treatment surface proven to LOAD on that runtime (not merely present at a path).
- [ ] Vanilla headroom checked: a ceiling-level vanilla arm means the eval cannot discriminate.
- [ ] Per-run records carry score, criteria, grader hash, fixture pin, and installed treatment hashes.
- [ ] Results reported per arm with N, and uninterpretable comparisons named rather than rationalized.
- [ ] Sweep is leased; a superseded or orphaned child cannot write a record, proven by self-test.
- [ ] Current-identity filter uses the runner's own loaders, per part, and fails closed.
- [ ] Each (eval, part) carries one verdict, and no effect size is claimed from N runs.
