# Free-Stack Deep Research Trial — 2026-08-05

## Shared test query (repo-research domain)

"Analyze the GitHub repository langchain-ai/open_deep_research. Explain its architecture and how it performs multi-step deep research (planner, writer, sub-research units), what search and extraction providers it supports (Firecrawl, Tavily, DuckDuckGo, etc.), setup and cost requirements, and give a clear verdict on whether it can be run effectively on a free local stack using the DeepSeek API and DuckDuckGo search instead of paid services. List concrete strengths and weaknesses."

Test subject chosen because the repo was previously trialed as "weakest" but is now actively maintained (pushed 2026-08-05).

## DeepWiki actual output (verified 2026-08-05)

URL: https://www.deepwiki.com/langchain-ai/open_deep_research — generated wiki, 20+ sections:
Overview, Getting Started, System Architecture, Deep Research Agent Workflow, State Management, Configuration System, Tool Integration and Utilities, Agent Prompts, Legacy Implementations, Usage Guide, Configuration Options, Model Selection and Search APIs, MCP Server Integration, Deployment Options, Evaluation, Benchmarks, Dev Guide, Dependencies, Testing/CI.

Key verified findings from DeepWiki:
- Architecture: LangGraph; supervisor subgraph + parallel Researcher subgraphs; entry `deep_researcher` in src/open_deep_research/deep_researcher.py; state types in state.py (AgentState, SupervisorState, ResearcherState).
- LLM: any `init_chat_model()` string — OpenAI, Anthropic, Google, Groq, DeepSeek, Ollama, OpenRouter. Four model roles: summarization_model, research_model, compression_model, final_report_model.
- SearchAPI enum: TAVILY (default, needs key), OPENAI native web search, ANTHROPIC native web search, NONE (MCP-only). **No DuckDuckGo** — the free-stack blocker.
- Benchmarks (Deep Research Bench RACE): GPT-5 0.4943, Claude Sonnet 4 0.4401, default gpt-4.1 0.4309; summarization gpt-4.1-mini.
- Citations style: real files + line ranges ("README.md 1-20").
- Caveat: "Last indexed: 27 February 2026" — ~5 months behind the Aug 5 push.

## gpt-researcher bug + fix (recurring)

`NameError: name 'Any' is not defined` in gpt_researcher/actions/query_processing.py (also `List` needed). Fix: add `from typing import Any, List` at top of file. Free-stack env: RETRIEVER=duckduckgo, OPENAI_BASE_URL=https://api.deepseek.com, FAST_MODEL/SMART_MODEL=deepseek-chat.

## Earlier topic-research trial results (context, prior session)

- gpt-researcher: 2 runs, ~$0.58, ~10 sources each, produced exact Rank/Brand/Price/Specs/Source tables; refused $2k tier honestly when evidence thin.
- Stanford STORM: 130 URLs, 56 citations, 42.5k-char Wikipedia-style article by price tier; no tables; needed BraveRM patches (description vs extra_snippets, URL-encoding).
- open_deep_research: 396s run, shallow conclusion ("no reliable top 5 under $1,000" — wrong); DDG rate limits + 3-iteration cap starved it.
- dzhng/deep-research: skipped (Firecrawl-only).
- All three run free on DeepSeek + DDG after the patches above.

## STORM two new bugs fixed (Aug 2026 trial — `/tmp/dr-test-storm/`)

**Bug 1 — DuckDuckGo backend deprecation:**
`duckduckgo_search` v5.x deprecated `backend="api"`; must use `backend="auto"`. Set in `DuckDuckGoSearchRM.__init__` line ~766. Without this: `UserWarning: backend='api' is deprecated` on every request.

**Bug 2 — giveup_hdlr AttributeError (crash after 8 retries):**
`dsp.giveup_hdlr` does `if "rate limits" in details.message` but `DuckDuckGoSearchException` has no `.message` attribute — raises `AttributeError` after max retries. Fix: replace `giveup_hdlr` with custom `_duckduckgo_giveup_hdlr` that uses `getattr(details.exception, 'message', None)` and falls back to `str(exception)`.

Both bugs require patching `knowledge_storm/rm.py` after every `pip install -e .` since the edits are in the installed package, not the source repo.

**STORM actual run results (Aug 2026):**
- Pipeline stages: knowledge curation (65.6s) → outline generation (32.9s) → article generation (65.2s) = 163.7s total
- 18 DuckDuckGo search queries, ~30k prompt + 20k completion tokens on deepseek-chat
- Wikipedia page extraction silently fails (NoneType errors); actual web articles load fine
- Output: `storm_gen_article.txt` at 45,126 chars, inline `[1]`–`[7]` citations, no tables, deep narrative prose
- 3 stages all completed; polishing disabled (`do_polish_article=False`)

## Community source URLs (verified threads, Aug 2026)

Reddit:
- r/SaaS 1kbl1io — Open DeepWiki (AsyncFuncAI/deepwiki-open) as open-source DeepWiki
- r/node 1otk6ob — Davia local repo wiki
- r/LocalLLM 1r77vw8 — af-deep-research (Agent-Field) Ollama swarm, Jina free
- r/LocalLLaMA 1qbc5s5 — GitNexus in-browser code intelligence
- r/ProductivityApps 1mxr4bz — paid vs free codebase tools discussion
- r/ChatGPTPro 1kn0u5h — ChatGPT Deep Research GitHub connector

X:
- @cognition 1915816544480989288 — DeepWiki launch (982K views, free for OSS, 30k+ repos)
- @silasalberti 1915821553465626791 — DeepWiki $300k compute, $12/repo
- @dzhng 1886603396578484630 — dzhng/deep-research ("free o3")
- @LangChainAI 1892645710224622024 — open_deep_research
- @sydneyrunkle 2078485876514889935 — GPT Researcher on LangChain Deep Agents, 2x citations, 7/10 Deep Research Bench
- @OpenAIDevs 1920556386083102844 — GitHub connector; replies pointed to free DeepWiki

## Fleet notes

- /tmp gets cleaned between sessions — deep-research trial installs do NOT persist. Re-clone + venv + patch each time (the test harness section of SKILL.md).
- The "300-800 pages" goal: SearXNG self-hosted is the unlock; free Brave keys 429 under concurrent load.
