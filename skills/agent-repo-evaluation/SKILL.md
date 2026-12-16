---
name: agent-repo-evaluation
description: Test open-source agent repos with DeepSeek or cheap LLMs.
version: 1.0.0
author: Hermes Agent
license: MIT
---

# Agent Repo Evaluation

Use when a task involves cloning and testing an open-source agent repository end-to-end, producing a written evaluation or report.

## Standard workflow

1. **Clone + inspect** — `git clone --depth 1`, read README, CLAUDE.md, pyproject.toml, and key source files to understand the entry point.
2. **Identify the graph** — many LangGraph-based agents are already compiled at import; note whether the exported symbol is a compiled graph or a builder needing `.compile()`.
3. **Install** — `python3 -m venv venv && source venv/bin/activate && pip install --quiet -e .`
4. **Configure** — set API keys in env or config dict. For DeepSeek: prefer `MODEL = "deepseek:deepseek-chat"` (langchain-deepseek) over `openai:` prefix + base_url. For API key routing, use `GET_API_KEYS_FROM_CONFIG=true` + `apiKeys` dict when the repo's `get_api_key_for_model()` doesn't know the model's prefix.
5. **Find entry point** — look for `run_*.py` in tests/, examples/, or a `run_query.py` pattern.
6. **Write runner script** — invoke the graph via `graph.ainvoke(...)`. Timebox runs at 13 min max for a single query.
7. **Collect report** — find the output file, copy to requested path, verify size + first 30 lines.
8. **Kill on timeout** — use `timeout` or background + process management. Write whatever partial output exists.

## Benchmark-claim verification (pre-trial gate)

When the repo's README claims a benchmark win ("agent X scores N% on GAIA L1 vs Hermes M%"), verify the claim BEFORE running anything: confirm controlled variables (same model/daemon/dataset/budget/timeout across agents), deterministic scoring (no LLM judge in the scoring path), published raw artifacts (traces/matrices/env snapshot), and cross-check companion claims against primary sources (e.g. OpenClaw's repo/docs contained zero GAIA mentions for its quoted 67.2%). Then judge pipeline fit, not leaderboard position. Full checklist + the atomic-agent vs Hermes case: `references/agent-benchmark-claim-verification.md`.

## Key pitfalls

- **Already-compiled graphs**: langchain-ai/open_deep_research exports `deep_researcher` as a compiled object — do NOT call `.compile()` again.
- **DeepSeek + `openai:` prefix fails on structured output**: DeepSeek rejects `json_schema` response_format, only accepts `json_object`. Use `deepseek:deepseek-chat` prefix instead — langchain_deepseek handles this correctly.
- **API key routing for `deepseek:` prefix**: `get_api_key_for_model()` only knows `openai:`, `anthropic:`, `google:`. Pass key via `GET_API_KEYS_FROM_CONFIG=true` + `apiKeys` dict in the configurable config.
- **`SearchAPI.NONE`**: disables web search entirely; agent uses only LLM knowledge.

## Reference

Full runner pattern and error table in `references/langchain-open-deep-research--test-run.md`.
