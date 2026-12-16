# X bookmark evidence bank — Hermes write_file risks + Codex goals — 2026-05-12

Context: Overnight X bookmark learning run reviewed two actionable bookmarks:

- David Ondrej: `https://x.com/DavidOndrej1/status/2053797625346892261` — broad claim that Hermes Agent wipes entire files for small edits.
- Dan McAteer / quoted jxnlco: `https://x.com/daniel_mac8/status/2053896200005271594` — use Codex `/goal`, and have Codex write its own goal.

## Source-first findings

### Hermes file-wipe complaint

Primary local/source evidence checked:

- `tools/file_operations.py`: `write_file()` is a full-file replacement by design (`cat > <path>` with provided content). It is appropriate for new/whole-file writes, not small edits.
- `tools/file_operations.py`: `patch_replace()` reads current content, applies `fuzzy_find_and_replace()`, writes the resulting full content, then re-reads and verifies intended content landed.
- `agent/file_safety.py`: write-deny paths/prefixes cover common sensitive paths and optionally `HERMES_WRITE_SAFE_ROOT`, but file safety is not the same as edit-size safety.

GitHub evidence checked:

- `NousResearch/hermes-agent#14276` — config wipe guard on YAML parse failure; later saves could otherwise write defaults and destroy custom config.
- `NousResearch/hermes-agent#14275` — TUI config save preservation; raw YAML save could strip env-var templates/comments.
- `NousResearch/hermes-agent#19798` — `read_file` line-number prefixes can be persisted if the model copies read output into `write_file`.
- `NousResearch/hermes-agent#20849` — architecture report involving context loss and truncation-overwrites during complex workflows.
- `NousResearch/hermes-agent#20782` — Windows/ATLAS OS `write_file` empty-file failure.
- `NousResearch/hermes-agent#14072`, `#15981` — control-plane/credential write protection gaps.

Operational lesson:

- Do **not** patch skills or production code from a broad X claim alone.
- In Hermes coding/research reports, phrase this narrowly: `write_file` replaces whole files; for small edits use `patch`/V4A patch and verify diffs. There are real adjacent issues around config saves, read_file line-number pollution, and truncation-overwrite workflows, but the broad tweet wording was not independently proven.
- A future code improvement worth considering: make `write_file` frictionful/warn-y for existing nontrivial files unless the model explicitly states it is replacing the whole file; preserve `patch` as the preferred edit path.

### Codex `/goal` / model-authored goal workflow

Primary evidence checked:

- `openai/codex#18075` — added constrained model-facing goal tools (`get_goal`, `create_goal`, `update_goal`) behind the goals feature flag.
- `openai/codex#18076` — added core runtime behavior for active goals: continuation turns, idle-state handling, budgets, interruptions/resume semantics.
- `openai/codex#20536` — `/goal` exists locally but docs/help discovery lagged.
- npm metadata for `@openai/codex`: latest `0.130.0` at the time of the run.
- Local non-invasive trial: `codex --version` returned `codex-cli 0.130.0`; top-level help showed model/sandbox/approval flags but not `/goal`.

Operational lesson:

- The goal workflow is source-backed and useful, but top-level help may not advertise it.
- Safe pattern for Hermes→Codex builder experiments:
  1. Hermes writes a crisp task brief and asks Codex to draft a bounded objective.
  2. Set that objective via `/goal`/goal flow.
  3. Run Codex in a disposable worktree/sandbox with normal approval settings.
  4. Hermes orchestrates/monitors; Codex pursues the builder goal.
- Do not use `--dangerously-bypass-approvals-and-sandbox` unless an external sandbox exists and the user explicitly approved it.

## Report artifacts from the run

- Per-run report path: `/Users/maxpetrusenko/.hermes/reports/x-bookmark-overnight/run-20260512-003319.md`
- Ledger row appended: `/Users/maxpetrusenko/.hermes/state/x-bookmark-overnight/ledger.jsonl`
