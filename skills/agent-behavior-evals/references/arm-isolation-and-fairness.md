# Running a paired comparison so the result is interpretable

## When to use

Load this when two arms must be compared on the SAME tasks: an instruction-surface A/B eval, a
cross-platform or cross-agent benchmark (ours vs theirs), or any "is B better than A" question where both
arms produce artifacts. Not needed for a single-arm measurement.

For comparisons where the two arms are different SYSTEMS or different instruction surfaces run on the same
task set (ours vs theirs, vanilla vs treatment): a per-task frozen contract, per-arm clones, serialized
runs, and an explicit list of what was not measured. Applies to instruction-surface A/B evals and to
cross-platform benchmarks; the failure mode it prevents is a clean-looking table produced by a harness that
let one arm see the other.

## 1. Freeze the contract once, per task

One record per task in a manifest: `taskId`, repo, the exact pinned tip SHA, the issue/prompt text, the
grading command, the timeout, the expected outcome class. Hash the manifest before the first run and quote
that hash in the report. Every arm reads the same record — if a task cannot be run identically in both arms
(e.g. it is specific to one repo), do NOT move one arm to a different task to make the table symmetrical;
that changes the measurement.

## 2. Give each arm its own copy of everything the other can write

- Separate clone paths per arm, always distinct, never one arm's worktree nested inside the other's repo.
  Clones must be hard-reset to the pinned tip with every local branch deleted, then
  `rm -rf .worktrees .git/worktrees && git worktree prune` — a copied clone inherits worktree metadata that
  points back into the source repo, and that leak makes "separate clone" a lie.
  Keep the dependency directory (`node_modules`, venv) present in the seed so both arms start equally warm.
- Separate execution identity where the harness allows it, and separate cwd per arm.
- Never let two arms run concurrently. Serialize and record the start/end timestamps of each arm.

## 3. Empty the shared namespace before each arm starts

Repo-level namespaces (open PRs, branches, issues, release/archive tags) are shared even when the clones are
not. Before arm B starts, remove what arm A created — but archive it FIRST so the evidence survives: save the
patch and the provider's own JSON view to disk, create an archive tag naming task + arm + sha, then close/delete.
Restore the archived artifacts afterwards so each arm's deliverable is inspectable at the end. Report what you
closed, deleted and restored; a silently deleted PR is evidence you destroyed.

## 4. Guard it, and prove the guard fires

A guard script that, pre-run, asserts: the two arms' resolved paths differ and neither contains the other; the
clone is a repo at the pinned tip; no worktree points into the sibling's tree; and no open artifact referencing
the task is visible. On violation: non-zero exit plus one greppable line (`ISOLATION-GUARD FAIL: ...`) written to
a log file. Then negative-control it — run it against the state you know is bad and confirm the exit code and
the line. A guard nobody has seen fire is not evidence of isolation.

## 5. Detect contamination from artifacts, not from the summary

- Take each arm's run receipts (start, end, transitions) and every artifact it produced with its own
  creation timestamp from the provider's API, not from the agent's prose.
- A SIBLING artifact whose creation timestamp falls inside this arm's run window is proof of contamination.
- A duplicate-detection block in one arm (`blocked_duplicate`, "already exists", "nothing to do") names the
  sibling's artifact in its own log — read that field before treating the arm as a failed attempt.
- Run the guard both pre- and post-run and keep the log next to the run output.

## 6. Verify each arm's deliverable yourself, at its own head

Re-run the task's grading command on each arm's own artifact in a throwaway detached worktree with
dependencies symlinked from that arm's clone, and save the raw tail next to the result file. Quote the
runner's own totals (pass/fail/expect calls), not a summary of them. If an arm's terminal state is
self-reported by its own reviewer (a gate that flags its own diff), record both: the artifact exists AND the
state the gate assigned — the reviewer's verdict is a claim about the input it saw, so check whether the
input was truncated by the reviewer's own limits before repeating it as a defect.

## 7. Report shape

- Both arms side by side: artifact URL/head/patch size, wall time to artifact (state the convention), the
grading command's totals, terminal state, and the exact evidence file for each figure.
- One row per metric with its provenance: measured / inferred / not measured.
- If a platform never emits a terminal state, say the completion is INFERRED and how you inferred it.
- Do not claim a winner from a single task or from a harness whose isolation you cannot show. "Invalid" is a
  legitimate result of a comparison.
- List explicitly what was NOT measured (other tasks, merge outcome, correctness against a gold
  implementation, token cost when one arm only estimates it, host load).

## 8. Leave the host as you found it

A benchmark stack started for the comparison costs real resources on the user's machine and is usually not
needed between runs; record in the report what you started, what you left running, the measured cost, and the
single command that stops or restarts it. Do not modify production tooling on the machine under test — run a
copy of the lane, never the lane.
