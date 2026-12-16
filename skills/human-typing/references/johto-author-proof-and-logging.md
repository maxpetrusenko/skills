# Johto Author Proof, Notion Values Lint, and AI Detection Log

Companion reference to `human-typing/SKILL.md`. Covers Johto Author-stage proof artifacts, Notion Values lint, and the per-prompt AI Detection log.

## Author-Stage Proof (Hard Gate)

A claim of `human-typing` on a Notion Value or Studio field requires Author-stage proof; without it `johto-notion-value` refuses the write (exit 4). After drafting via `human-typing-v2` + `unslop` (one edit pass max), record both proof stages on the FINAL text:

```bash
johto-skill-proof unslop <run-page-id> "<Step>" <before.txt> <after.txt>   # unslop.diff, lints after.txt
johto-skill-proof author <run-page-id> "<Step>" <after.txt>                # author.json, sha256 of final text
johto-notion-value <run-page-id> "<Step>" <after.txt> --skills "human-typing;unslop;golden" --feedback "..." --why "..."
```

- Artifacts live in `~/.local/state/johto-skill-proof/<run>/<step-slug>/` and bind to run + step + text hash. Any later text edit requires re-running both proof stages.
- Enter stage (typing into Studio/lanes) is separate and never counts as Author proof. Proof is recorded on the Steps row (`Skill proof`) and in the `V<n>` log.

## Notion Values Lint

- Guard script: `~/.claude/hooks/johto_steps_values_guard.py` (flags em/en dashes, curly quotes, AI-tell words, log shorthand, over-length).
- CLI: `python3 ~/.claude/hooks/johto_steps_values_guard.py <run-id>` prints `[unslop: ...]` per Value.
- Warn-only correlational lint (`g.wording_warnings` via `soft_warnings`) prints WARN lines on `johto-notion-value`, `johto-studio-approve`, and `johto-unslop-check` without blocking.

## Per-Prompt Feedback Record & AI Detection Log

One Notion record per submitted field version in the `"AI Detection log"` DB (`https://app.notion.com/p/41e272b5679781449019fd08cb0f8756`, data source `41e272b5-6797-813d-8fb2-000b02c8d6f3`). Do not create a second DB.

- The `johto-capcheck` hook on uniclaw logs AutoQC `"AI Detection"` results (read-only, never triggers AutoQC) and fills `Text`, `Verdict`, and feature columns. Fill remaining columns from the run:
  - `Text` (with `Text SHA`, `Text Exact`): exact submitted text, never a cleaned copy.
  - `Original Text`: first version Max gave or approved (carried on every row of that field, never overwritten).
  - `Action`, `Domain`, `Style`, `Slot`: task type and slot (e.g., `"Understand/Assess, Enterprise, Interactive"`).
  - `Verdict` (`flagged` / `passed` / `dispute`), `Verdict History`, `AutoQC Detail`, `QC Feedback` (verbatim reviewer/AutoQC words).
  - `Revision` (`0`, `1`, `2`...), `Origin` (`max-original` / `max-approved-edit` / `agent-edit`), `Edits Made` (exact spans changed + who asked), `Revision History` (`rev, Text SHA, verdict` lines), `Dedupe Key` (`task id + field + revision`).
- Keep every version and its QC result. Never delete or overwrite an earlier row.
- Stats CLI: `johto-aiflag-stats` (uniclaw `~/.agent-fleet/bin/`, pro `~/.local/bin/`) prints flagged vs passed feature rates.

## Legacy Golden References

- Notion Golden pass: `https://app.notion.com/p/Golden-pass-High-level-task-goal-Alembic-SQLite-batch-417272b56797816c85e6ea97eda22634`
- Local golden examples: `~/.claude/skills/johto-task-flow/golden.md` (voice reference only, not a fact template).
