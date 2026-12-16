# Deep Research Agents — Live Trial on Max's Free Stack (completed 2026-08-04)

Three repos actually installed and run on Max's Mac (Python 3.11 at `/usr/local/bin/python3`,
Node 26) against the e-bike benchmark query. Verdicts are from real runs, not READMEs.
Install root: `/tmp/deep-research-trial/`.

## Bottom line

| Repo | Ran? | Output quality vs benchmark | Cost | Verdict |
|------|------|------------------------------|------|---------|
| assafelovic/gpt-researcher | ✅ full | Best for TABLES: exact top-5-per-category with Rank/Brand/Price/Specs/Source | ~$0.25-0.35/run (DeepSeek) | **USE for structured comparisons** |
| stanford-oval/storm | ✅ full | Deepest narrative (130 URLs, 56 citations, 42.5k chars) but Wikipedia-style, NO tables | cheap (DeepSeek) | **USE for depth**, post-process into table |
| langchain-ai/open_deep_research | ✅ full | Weakest: concluded "no reliable top 5 exists under $1k" (wrong — gpt-researcher found plenty); partial $2k table only | cheap (gpt-4.1-mini) | Skip unless search fixed |
| dzhng/deep-research | ❌ skipped | — | — | Firecrawl-only search (paid) — needs >10 min rework |
| openai/deep-research | ❌ not tried | — | — | Same paid-search pattern; needs OpenAI Responses API |

## 1. gpt-researcher (assafelovic) — the table winner

**Working `.env`** (repo at `/tmp/deep-research-trial/gpt-researcher/`):

```bash
RETRIEVER=duckduckgo              # CRITICAL: Brave 429s under concurrent subagent load
FAST_LLM=deepseek:deepseek-v4-flash
SMART_LLM=deepseek:deepseek-v4-flash
DEEPSEEK_API_KEY=<key>
DEEP_RESEARCH_BREADTH=2           # low for cost; raise for 300-800 page scale
DEEP_RESEARCH_DEPTH=1
SCRAPER=bs                        # BeautifulSoup — no paid Firecrawl
```

**Critical patch before first run** — `gpt_researcher/actions/query_processing.py`:
```python
import json_repair
from typing import Any, List   # ← missing import, crashes with NameError otherwise
```

**Model name**: `deepseek:deepseek-v4-flash` works; `deepseek-chat-v3-5` is rejected by the API.

**Run command**:
```bash
cd /tmp/deep-research-trial/gpt-researcher
/usr/local/bin/python3 cli.py "top 5 ebikes per price category ... as a TABLE" --report_type deep
```
Writes `outputs/<Title>.md` + `.docx` (PDF export fails on this machine — missing libgobject-2.0-0; markdown is the deliverable).

**Verified output**: real tables per price tier; honest "insufficient evidence" row when a tier
lacks sources instead of fabricating. Two runs cost ~$0.58 total. Deep research mode uses
planner + parallel execution agents per sub-query (true multi-lane).

## 2. Stanford STORM — deepest narrative, no tables

**Two real bugs to patch** (both in the installed `knowledge_storm`):

1. `knowledge_storm/rm.py` — `BraveRM.forward()` reads `result.get("extra_snippets", [])`
   which is ALWAYS empty from Brave; the content lives in `description`. Also the query is
   NOT URL-encoded. Patch:
   ```python
   import urllib.parse   # top of file
   # in forward():
   response = requests.get(
       f"https://api.search.brave.com/res/v1/web/search?result_filter=web&q={urllib.parse.quote(query)}",
       headers=headers,
   ).json()
   ...
   for result in results:
       desc = result.get("description") or ""
       extra = result.get("extra_snippets") or []
       snippets = ([desc] if desc else []) + list(extra)
       collected_results.append({"snippets": snippets, "title": ..., "url": ..., "description": desc})
   ```
2. The `DuckDuckGoSearchRM` is ALSO broken on this machine — `ddgs.text()` returns 0 results
   (the duckduckgo_search lib is rate-limited from Max's IP). Use patched BraveRM, not DDG RM.

**Run**: `python3 run_benchmark.py` with DeepSeek LMs + `BraveRM`, `max_conv_turn=3`,
`max_perspective=3`, `search_top_k=5`. Completed in ~151s. The `url_to_info.json` counter
("Sources visited: 2") UNDERCOUNTS — `raw_search_results.json` showed 130 URLs actually searched.

**Output**: `storm_gen_article.txt` — 42.5k chars, 56 distinct numbered citations, organized
by price tier with named models (ESKUTE D200, Funhang, Qlife Hunter under $1k; Aventon Level 3,
Lectric XP4, Movcan V60 Pro under $2k). Wikipedia-style prose, no markdown tables.

## 3. langchain-ai/open_deep_research — ran, weak result

- Install: `pip install open-deep-research` (or clone + `pip install -e .`), `uv` venv.
- Runner pattern: `deep_researcher_builder.compile(checkpointer=MemorySaver())`, config:
  `{"search_api": "duckduckgo", "research_model": "openai:gpt-4.1-mini", ...,
  "max_researcher_iterations": 3}`. Needs `thread_id` in `configurable` or LangGraph errors.
- Completed in ~397s. BUT: 3-iteration cap + DDG rate limits starved it; report concluded
  "no reliable top 5 exists under $1,000" which is simply wrong (gpt-researcher found them).
  Its concurrent "research units" architecture is real; it just needs more iterations and a
  more robust search backend.

## Scale reality (the 300-800 page question)

- None of these hit 300-800 pages at defaults. gpt-researcher scales via breadth/depth config;
  storm scales via `max_conv_turn`/`max_perspective`/`search_top_k`.
- The actual ceiling on this machine is FREE-SEARCH RATE LIMITS, not the agents:
  Brave free key 429s under concurrent subagents; DDG lib rate-limits. A self-hosted
  SearXNG instance (all three repos have native SearXNG retrievers) is the unlock for
  true 300-800 page deep dives without paying.
- The `research.sh` skill already has a free `"deep": true` mode (multiple queries → dedupe →
  scrapling full-page extraction → `<details>` report) as the zero-install alternative.

## Reproduction notes

- Use `/usr/local/bin/python3` for gpt-researcher/storm (has fastapi, dspy, knowledge-storm
  1.1.1). The default `python3` on PATH is the browser-use venv (3.13) — wrong deps.
- Env keys: `set -a; source ~/.hermes/.env; set +a` (OpenAI/Anthropic/Gemini/DeepSeek all present).
- Never print key values in trial output.
