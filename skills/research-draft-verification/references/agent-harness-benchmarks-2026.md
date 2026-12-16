# AI Coding Agent Harness Comparison — Ground-Truth Notes (2026-08)

Condensed, sourced reference for verifying a tool-comparison draft that ranks AI
coding agents / harnesses (e.g. Atomic, Hermes, Codex, Conductor). Facts verified
2026-08-26. Keep this as a knowledge bank, not a live truth — re-verify before use.

## The category taxonomy (check this FIRST — it's the #1 error source)

These four are NOT the same kind of tool. Only two are directly comparable.

| Tool | Kind | What it actually is |
|------|------|---------------------|
| Codex (OpenAI) | **coding harness** | agent loop + tool sandbox + threads + compaction + skills/MCP. Same harness powers CLI, macOS app, IDE extension, and web (confirmed by OpenAI "Unlocking the Codex harness" + "Codex as a platform"). |
| Hermes (Nous) | **agent OS / control plane** | cross-session memory, skills, messaging (Telegram), cron, delegation, model switching. Sits ON TOP of models. |
| Conductor (conductor.build) | **workspace orchestrator** | runs parallel Claude Code / Codex / Cursor agents in isolated workspaces (worktrees, branches, PRs). It does NOT write code itself. Disambiguate from conductor.com (a separate AEO/SEO product). |
| Atomic (AtomicBot-ai) | **local-first agent loop** | provider-neutral local execution; its strongest case is cheap/offline/private. |

So: "rate all four on coding quality" is apples-to-oranges. Score Codex vs Atomic on
coding quality; score Hermes on orchestration/memory/automation; score Conductor on
workflow management — never in the same capability column.

## Benchmarks that actually exist (no shared benchmark covers all four)

- **Atomic vs Hermes — GAIA Level 1** (the only direct same-model comparison found):
  Atomic 37/53 (69.8%) vs Hermes 31/53 (58.5%), both using qwen-3.6-35b-a3b
  UD-Q4_K_XL via llama-server, same step budget/timeout/hardware. Source:
  subagentic.ai "Atomic Agent Beats Hermes on GAIA Level 1" — **Atomic's own promo
  post**. GAIA is a general-purpose agent benchmark, NOT software engineering.
  Directional only, not definitive.
- **HarnessBench** (nyosegawa.com) — the closest thing to a real SE harness benchmark.
  Compares **Codex CLI vs Claude Code vs Cursor Agent** on 27 real OSS bug-fix tasks,
  scored by HIDDEN TESTS (not LLM-as-judge), 14 conditions, 378 runs. Codex/GPT-5.5/
  xhigh had the top pass rate 22/27. **Caveat: at 27 tasks the success-rate gaps are
  NOT statistically significant** — need ~160-315 tasks to resolve a 10-point gap.
  Runtime signal was clear: Cursor fast ~3.6 min, Codex xhigh ~10.2 min, Claude Opus
  max ~15.1 min. Composer 2 was more useful on real debugging than expected.
- **Codex harness effect on ARC-AGI-3** (OpenAI "Harness engineering" post): retained
  reasoning + context compaction lifted GPT-5.6 from 13.3% to 38.3% while cutting
  output tokens ~6×. Strong argument that HARNESS DESIGN beats raw model choice.

## Verification rules that emerged

- Local machine-state assertions in a comparison draft (installed versions, a config
  parse error at a file path) are NOT web-verifiable — run them yourself:
  `tool --version`, `command -v tool`, and a YAML parse check with the project venv
  python (system python3 usually lacks `yaml`).
- Vendor self-published benchmark = treat as directional, note the source.
- Hidden-test scoring > LLM-as-judge > single-number vendor leaderboard. With small
  task counts, say the ranking is "not statistically significant."
