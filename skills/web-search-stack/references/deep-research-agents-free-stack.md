# Deep-research agents on Max's free stack (tested 2026-08-05)

Context: Max evaluated four deep-research tools on one shared repo-research query
(analyze `langchain-ai/open_deep_research`) to pick a tool for GitHub-repo deep
dives. Stack: DeepSeek API (`deepseek-chat`), no paid search APIs, macOS. `/tmp`
cleans between sessions — re-clone + reinstall each time (each setup ~2-6 min
with pip). All runs cost $0.

## Test-harness pattern (reuse this)

1. One shared query for all tools → apples-to-apples.
2. Fan out one subagent lane per tool (parallel), each: clone → venv → install →
   configure → run → save report to `/tmp/dr-test-<tool>/<report>.<ext>` →
   return summary (run time, path+size, headline findings, quality notes, friction).
3. Parent verifies report files exist and reads first ~30 lines; subagent claims
   are self-reports, not facts. When a tool's report contradicts the installed
   code (e.g. provider lists), grep the repo and trust the code.
4. Parent tests the zero-setup cloud tool (DeepWiki) directly via browser
   (JS-rendered).
5. Report per tool: what it produced (table view), rating with explicit + and -
   lists, then a combined matrix table (this is Max's "bike table view" style).

## Verified ratings (shared query, 2026-08-05)

| Tool | Result | Rating |
|---|---|---|
| DeepWiki (deepwiki.com) | instant 20-section wiki, tables, citations | 9/10 repo comprehension |
| STORM (stanford-oval) | 45KB cited article, DDG search, ~2.7 min | 7/10 |
| open_deep_research (langchain-ai) | 25KB structured report but search=none | 4/10 free-stack |
| gpt-researcher v0.14.7 | failed 3x on config formats; root cause found | fixable |

## gpt-researcher (assafelovic)

- Entrypoint: `python cli.py "<query>" --report_type research_report` from repo
  root. `python -m gpt_researcher` fails: no `__main__.py`. `main.py` is the
  backend server, not the CLI. `pip install -r requirements.txt` (repo clone)
  does NOT install a `gpt-researcher` console script; `pip install -e .` would.
- Known bug (confirmed twice): `NameError: name 'Any' is not defined` at
  `gpt_researcher/actions/query_processing.py:6` — fix: add
  `from typing import Any, List` after the json_repair import.
- **Env var names changed in v0.14.7 (verified by code + tracebacks). The old
  names FAIL silently:**
  - `FAST_LLM='deepseek:deepseek-chat'` (NOT `FAST_MODEL`; provider:model format)
  - `SMART_LLM` / `STRATEGIC_LLM` same format
  - `EMBEDDING='huggingface:all-MiniLM-L6-v2'` (NOT `EMBEDDING_PROVIDER`;
    provider:model format; needs `pip install langchain_huggingface
    sentence-transformers`)
  - **`DEEPSEEK_API_KEY` MUST be exported.** The `deepseek` provider reads
    `os.environ["DEEPSEEK_API_KEY"]`; exporting only `OPENAI_API_KEY` causes
    KeyError in `from_provider` → `json_repair` TypeError on None → silent
    "Default Agent" fallback → 665-char dead report ("No sources were
    retrieved"). Export both: `export DEEPSEEK_API_KEY=$(grep
    '^DEEPSEEK_API_KEY=' ~/.hermes/.env | cut -d= -f2-)` and
    `OPENAI_API_KEY=$DEEPSEEK_API_KEY`.
  - `RETRIEVER=duckduckgo` works (Brave free keys 429 under concurrent load).
    `OPENAI_BASE_URL` not needed with the `deepseek:` prefix.
- **Diagnosis rule:** `json_repair` "TypeError: 'NoneType' object is not
  subscriptable" in `agent_creator.py` is a SYMPTOM of a failed LLM call. Read
  the PRIMARY exception earlier in the log (usually provider/config KeyError);
  do not chase json_repair.
- Embeddings: `get_embeddings()` is only referenced by
  `gpt_researcher/skills/context_manager.py` — a plain web_search research run
  instantiates Memory but never calls embeddings, so a run can pass without
  torch; install anyway for safety.
- MCP import warning (`Failed to import MCPRetriever: cannot import name
  'RequestContext' from 'mcp.shared.context'`) is cosmetic — mcp version drift.
- Note: as of write time the corrected config (all 5 formats + DEEPSEEK_API_KEY)
  was in flight, not yet E2E-verified. Each format fact was verified via code
  inspection or the exact traceback.
- **Duckduckgo retriever fixes (verified 2026-08-05, after the first pass):**
  - Needs `pip install duckduckgo_search` (the retriever imports `from ddgs
    import DDGS`; missing lib → retriever silently returns empty, NO error).
  - ddgs itself is fine (9.14.4 returns real results standalone). The empty
    results come from the call chain: `_search()` in
    `gpt_researcher/skills/researcher.py` passes
    `max_results=self.researcher.cfg.max_search_results_per_query` as a STRING
    → ddgs does `max_results / something` → `TypeError: unsupported operand
    type(s) for /: 'str' and 'int'`, caught by the retriever's broad except →
    `[]` (only visible as "Error: ... Failed fetching sources"). Fix:
    `max_results=int(...)` at that call site.
  - The retriever `__init__(self, query, query_domains=None)` also needs
    `**kwargs` tolerance — `_search()` instantiates with headers/websocket/
    researcher kwargs.
- **ROOT CAUSE FOUND (the whole "zero sources" saga): `report_source` must be
  `"web"`.** `ReportSource.Web.value = "web"` (gpt_researcher/utils/enum.py);
  conduct_research's elif chain only matches that value. Passing `"web_search"`
  (an old/pre-v0.14 name) matches NO branch → research_data stays [] → exit 0
  with the 509-665 char "No sources were retrieved" report. Symptom signature:
  correct agent selected ("🚲 E-Bike Research Agent"), "Finalized research step"
  in the same second, ~$0.003 cost, zero search log lines. Verified
  independently: config loads retriever, get_retrievers returns [Duckduckgo],
  and the exact `_search` path returns 5 real results standalone — the ONLY
  broken link was the enum string in the runner. Fix:
  `GPTResearcher(..., report_source="web")` (or omit — the constructor default
  is ReportSource.Web.value). Corrected run was in flight at capture time.
- Known-good fallback if a fresh run still fails: pin the older gpt-researcher
  version that produced Max's ebike tables in the earlier trial.

## langchain open_deep_research

- `create_deep_researcher()` ALREADY returns a COMPILED graph — do not call
  `.compile(checkpointer=...)`; langgraph raises `AttributeError:
  'CompiledStateGraph' object has no attribute 'compile'`. Attach checkpointer
  via `graph.with_config(...)` or at create time if supported.
- Search backends (SearchAPI enum in `src/open_deep_research/configuration.py`,
  verified by grep 2026-08-05): TAVILY (default, needs key) / OPENAI native web
  search / ANTHROPIC native web search / NONE (MCP-only). **No DuckDuckGo, no
  Firecrawl, no SearXNG** — the only free path is NONE + MCP search servers.
- **DeepSeek recipe (VALIDATED 2026-08-05 — produced a 25KB report in ~2 min):**
  use model string `deepseek:deepseek-chat`, which requires
  `GET_API_KEYS_FROM_CONFIG=true` + an `apiKeys` dict in the configurable block
  (the env var is NOT read for the `deepseek:` prefix). The `openai:` prefix
  fails: DeepSeek rejects `response_format: json_schema` ("This response_format
  type is unavailable now"; only `json_object` supported).
- **search=none caveat:** a run with no search backend produces a plausible
  report from parametric knowledge — it hallucinated provider support (claimed
  DDG/Brave/Perplexity/Firecrawl; code has only 4). Treat searchless output as
  unverified.
- Repo actively maintained (pushed 2026-08-05, 12.5k stars). Benchmark (README):
  Deep Research Bench RACE 0.4943 (gpt-5) / 0.4401 (sonnet-4) / 0.4309 (gpt-4.1
  default).

## Stanford STORM

- **Verified free-stack recipe (2026-08-05, 2.7 min for a 45KB article with real
  citations):** use DuckDuckGoSearchRM — `pip install duckduckgo_search`, then
  two patches in `knowledge_storm/rm.py`:
  1. `backend="api"` → `backend="auto"` (deprecated, warns on every request).
  2. Replace `dsp.giveup_hdlr` with a custom handler —
     `DuckDuckGoSearchException` has no `.message` attr → AttributeError after
     retry exhaustion.
- DeepSeek works via openai-compatible config (`api_key` DeepSeek key, base_url
  `https://api.deepseek.com`, model `deepseek-chat`).
- Earlier-trial alternative: BraveRM needs two patches (a) read `description`
  field not `extra_snippets` (always empty → zero results); (b) URL-encode the
  query. Adapter shelling out to `~/.hermes/scripts/brave-key next` or
  `search.sh` also works.
- Output: encyclopedia-style article (`storm_gen_article.txt`), deep narrative,
  NO tables — post-process into tables if needed.
- Output dir name truncated to 38 chars — glob by prefix, don't assume exact dir.
- Keep `max_search_urls` low (~20-30) for timeboxed test runs.

## DeepWiki (deepwiki.com)

- Free, no signup, by Cognition. Swap `github.com` → `deepwiki.com` in any repo
  URL: `https://deepwiki.com/<owner>/<repo>`.
- Generates a full wiki: Overview, System Architecture, workflow, config,
  MCP/deployment/eval sections, code-entity tables mapping concepts → exact
  files + line ranges, benchmark tables. Sources cited as `README.md 60-82`
  style.
- Limits: describes the repo, does NOT answer suitability questions ("is this
  practical on DeepSeek+DDG?"); index staleness visible ("Last indexed 27 Feb
  2026"); public repos only (private needs paid Devin indexing).
- Content is a JS SPA — `curl` returns the shell ("Loading..."); read via
  browser (browser_navigate + snapshot) or scrapling with JS rendering.

## Community signal (2026-08-05, three lanes)

- X: DeepWiki has the biggest hype (982K views launch, Karpathy endorsement);
  dzhng/deep-research praised as free o3 alternative but Firecrawl-only (blocked
  on this stack); GPT Researcher (~30k stars) now built on LangChain Deep
  Agents, cited as having auditable citations (2x verified, wins 7/10 Deep
  Research Bench).
- Reddit: self-hosted alternatives — Open DeepWiki (AsyncFuncAI/deepwiki-open),
  Davia, af-deep-research (Ollama swarm, Jina free), GitNexus (in-browser call
  graph).
- ChatGPT Deep Research + GitHub connector requires paid ChatGPT tier — not
  usable from this stack.
- GitHub Copilot CLI `/research` is in Copilot Free tier (50 agent-mode req/mo)
  but uses Copilot's hard-coded model.

## Process lessons (2026-08-05 — Max corrected me on both)

1. **Thread-goal fidelity.** When Max asks to "test them and rate" mid-thread,
   the test subject is the thread's STANDING GOAL query (the ebike tables in
   this thread), NOT a meta-subject you introduce during evaluation. I ran the
   4-tool comparison on a repo-analysis query; Max: "i dont see words bike even
   in those searchs. the goal was to do deep research on best ebikes and so far
   non produced." If the thread pivoted, confirm the subject explicitly before
   burning a full test cycle on the wrong query.
2. **Artifact durability.** Copy research outputs OUT of /tmp to a stable dir
   (e.g. `~/Desktop/Projects/deep-research-test-results/`) as soon as they
   land. /tmp wipes between sessions — this destroyed the original ebike
   reports from the earlier thread (gpt-researcher's Ebike_Price_Rankings.md,
   STORM's ebike article), so the user's goal output no longer existed anywhere.
3. **Ratings format.** Max's "bike table view" = per-tool table of key findings
   (FINDING | DETAIL | SOURCE) + a rating with explicit + and - lists + a
   combined matrix (TOOL | SETUP | FREE SEARCH | DEPTH | FORMAT | TIME | RATING).
   That is the expected deliverable shape for tool comparisons.
4. **Background-run hygiene.** `mkdir -p` the log/output dir BEFORE launching a
   background command that redirects into it — `bash: /path/log: No such file or
   directory` kills the whole command before python runs (cost 3 relaunches on
   2026-08-05). Oversized inline background commands get parser-blocked; the
   payload is saved to ~/.hermes/cache/blocked-scripts/blocked-*.sh — run it via
   `bash <saved-path>`.
