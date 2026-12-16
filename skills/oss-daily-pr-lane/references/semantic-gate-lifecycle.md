# Semantic gate lifecycle: code finding vs context omission vs infra

Runner-side gate: `oss-pr-semantic-enforce.mjs` (`enforcePrSemanticGate` / `enforceSemanticForPr`). Reviewer:
`oss-pr-semantic-review.mjs` (`classifySemanticFailure`, `gateVerdict`). Packet: `oss-pr-review-packet.mjs`.
Runner/expansion: `oss-pr-review-run.mjs`. Policy: `oss-pr-semantic-lifecycle.mjs`. Lane glue:
`hermes-oss-pr-daily.mjs` (`runSemanticRepairPass`, `verifyPr`, `classifyBlockedRepairAction`).

## 1. Four failure classes — only one is about the code

| class | triggers | meaning |
|---|---|---|
| `CODE_FINDING` | P1/P2 findings with a complete packet | real defect in our diff |
| `CONTEXT_INCOMPLETE` | `required omission`, body-cap, missing symbol/range, truncation, NEED_CONTEXT, `expand_failed` | the reviewer never saw the code |
| `POLICY_FAILURE` | reviewer crash, malformed reviewer output, nonce mismatch, review cap, provider violation | reviewer/infra problem |
| `EXTERNAL_CONSTRAINT` | head moved, PR closed/merged, fetch/network/git failure | environment problem |

Rules:

- **Never draft** (`gh pr ready --undo`) for anything but `CODE_FINDING` (sole exception: genuine `provider_violation`).
- **Never repair** on a non-code class. A context omission's "findings" are `deferredFindings`, not findings.
- Ledger row shapes: `status: context_incomplete|policy_failure|external_constraint`, plus `draftSkipped` explaining
  why public readiness was left alone; `CODE_FINDING` keeps the historical `status: semantic_gate_failed` + draft.
- A class-less `semantic_gate_failed` row is a LEGACY pre-taxonomy row: read it as non-code (`watch`), or a reviewer
  crash gets mistaken for a code defect and launches a bogus repair.

## 2. Exactly one bounded expansion round

- The packet's own bounded `path:line-range` omissions (within `EXPANSION_BUDGET`) are fetched BEFORE the first
  review; the expanded packet goes to a FRESH reviewer process and the first pass is discarded (it ran blind).
- A reviewer NEED_CONTEXT request is honoured the same way, but only for `path:symbol` / `path:line-range`.
  Unbounded, non-file, or malformed requests land in `unresolved` -> gate stays `CONTEXT_INCOMPLETE` (escalate).
- `expandPacket` refuses a second expansion (`expand_failed`) by design: spend the one round on the deterministic
  range, never on a second reviewer guess. No persistent reviewer conversation, no repo dump, no silent truncation.
- An omission is `resolved:true` only when its exact range was actually added; the gate ignores resolved omissions
  and counts unresolved ones.

## 3. Post-PR failure enters the repair loop

An existing PR is not a reason to stop: `recoveryDecision launched=false` / `pr_detected` is only correct when the
reviewer supplied no actionable defect. `runSemanticRepairPass(repoConfig, prUrl, gate, origin)`:

1. `semanticAction` decides (repair / root-cause repair / escalate) from the fingerprint + occurrence count.
2. Fresh PR-head worktree via `prepareReviewFixWorkspace`; `semanticRepairPrompt` carries the gate findings.
3. Agent repairs the same branch; lane pushes with `gitAuthPushArgs(workspace.pushUrl, HEAD:<headRef>)`.
4. Remote head verified with `git ls-remote` (a local push that reports success is not proof).
5. `enforceSemanticForPr(..., "semantic-repair")` re-gates fresh; the run blocks only if that still fails.

## 4. Loop breaker

`semanticFingerprint` + `recurrenceOf` over `oss-pr-daily/semantic-repair-attempts.jsonl`, with SEPARATE categories
`semantic_code_finding` vs `semantic_context_omission` so a context omission never counts as a recurrence of a code
finding. Occurrence 1 normal repair, 2 root-cause repair with expanded evidence, 3+ stop -> `REPEATED_ISSUE_LOOP`
(`watch`, owner repo-policy). Never a third blind retry.

## 5. Proof, both arms

- `node test-semantic-lifecycle.mjs` — fixture repo whose changed symbol is 932 lines so a `--max-body-lines 400` cap
  drops exactly `src/commands/jobs.ts:1520-2051`; replays the recorded A2 verdict through the real pipeline:
  legacy gate -> FINDINGS -> draft; new gate -> expansion -> exact range -> fresh review -> PASS. Also covers
  line-range requests, unbounded/malformed requests, a genuinely bad implementation, PR-already-exists repair and the
  loop breaker. 60 assertions.
- `hermes-oss-pr-daily.mjs --self-test-semantic-lifecycle` (runs the same file, exit-code + summary JSON).
- Deploy proof: `shasum -a 256` must match between the tested local copies and `mini:~/.agent-fleet/bin/`.
- Backup before deploy: `~/.agent-fleet/bin/.bak-semantic-lifecycle/<file>.pre`.
