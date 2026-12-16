---
name: token-leak-audit
description: Audit an agent's token cost from its traces and rank leaks (context snowballing, tool output blossoming, reasoning overkill, loop risk). Use for "token audit", "lower token cost", "why is my agent expensive", "context bloat", "agent loop cost".
---

# Token Leak Audit

Read-only audit of agent traces. Output: a ranked list of fixes with estimated tokens saved, effort, risk. Recommend only; do not apply any fix without user approval.

## Four leak areas

1. Context snowballing: every turn re-sends the whole history. Watch peak context, cache hit %, cache breaks (big cache write mid-session), first-turn prefix size.
2. Tool output blossoming: one large result (page, log, diff, directory listing) is re-read on every later turn.
3. Reasoning overkill: an expensive model spends a full-context turn on a trivial step (`ls`, `cat`, `grep`, `sleep`).
4. Infinite-loop risk: identical repeated calls, runs of consecutive tool errors, no turn or token cap.

## Workflow

1. Locate inputs. Traces: Claude Code `~/.claude/projects/<proj>/*.jsonl` (subagents live in `subagents/`), Codex `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`, or any JSONL with `{role, content, model?, usage?, tool_name?, tool_input?}`. Also find the system prompt / CLAUDE.md / AGENTS.md and tool definitions: they are the prefix.
2. Run the audit (pass files or dirs; dirs are scanned recursively for `*.jsonl`):
   `python3 ~/.claude/skills/token-leak-audit/audit.py <paths> [--top 5] [--json] [--break-tokens 10000] [--ctx-threshold 150000] [--big-result 2000] [--trivial-out N]`
3. Read the report: top table is the ranked area exposure; then the per-session table; then per-session offenders (cache breaks, biggest re-read results, duplicates, error runs, trivial expensive turns). The footer states how each number is computed. Exposure is a heuristic, not billing.
4. Inspect top offenders in the raw trace (`sed -n '<line>p'` / `jq`). Confirm cause before blaming: a cache break may be a TTL expiry (idle > 5 min), an edited system prompt, a changed tool list, or compaction. A "duplicate" may be legitimate polling. Report that you checked.
5. Write the ranked fixes: for each, area, evidence (session, turn, numbers), fix, tokens saved estimate (state the formula), effort (S/M/L), risk (what could regress). Order by tokens saved, then effort. Stop there and ask before changing anything.

## Reading the numbers

- Cache reads cost about 0.1x input; cache writes about 1.25x. A session at 95%+ hit is healthy even at 200k context. Large re-read numbers matter most when hit % is low or the cache breaks.
- Context per turn = fresh input + cache read + cache write. Prefix = turn 1 context; a prefix above ~30k means instructions or tool defs are heavy.
- Codex `total_token_usage` can reset mid-file; the audit sums per-call `last_token_usage` instead.
- Claude Code writes one API response over several lines with repeated usage; the audit dedupes by message id.

## Fix patterns (2026)

- Keep a stable cacheable prefix instead of summarizing history. Rewriting early history breaks the prompt cache and costs more than it saves. Put stable content first (system, tools, CLAUDE.md), volatile content last (timestamps, git status); never reorder or edit the tool list mid-session; keep cache TTL in mind (5 min default, 1 h option) for cron/idle gaps.
- Compact only at a clean boundary (task done, new task), not midway through a task.
- Trim tool output at the source, not downstream: html to markdown, diff stat plus relevant hunks, failing-test excerpt only, head/tail with a byte cap, `rg -m`/`--max-count`, paginate listings, return IDs not blobs.
- Move rarely used instructions out of the always-loaded prompt into on-demand skills; prune unused MCP tool definitions.
- Route trivial steering (polling, routing, classification, file existence checks) to a cheap model (Haiku 4.5, DeepSeek flash, local qwen3:8b) or plain code. Reserve the large model for planning and hard edits. Subagents for noisy exploration keep the main context small.
- Loop backstops: max turns, identical-call debouncer (same name + normalized input N times = stop), consecutive-error breaker (3 failures = escalate or abort), token budget per run, lock file for cron so runs never overlap.

## Rules

- Never print secrets: the report truncates tool inputs to 80 chars and redacts common key patterns; keep that when quoting raw traces.
- Malformed lines and unknown shapes are skipped. If a format yields 0 sessions, say so and inspect a sample line instead of guessing.
- Tests: `cd ~/.claude/skills/token-leak-audit && python3 -m unittest discover -s tests`.
