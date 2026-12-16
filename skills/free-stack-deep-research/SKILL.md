---
name: free-stack-deep-research
description: Use when choosing/running free-stack deep-research agents.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [deep-research, gpt-researcher, storm, deepwiki, research-tools, free-stack, github-repo-research]
    related_skills: [web-search-stack, multi-lane-research-orchestration, research-automation-workflows]
---

# Free-Stack Deep Research

## When to Use

- Max asks to deep-research a topic or a GitHub repository and wants an agent/tool to do it.
- Comparing deep-research agents ("which one works free?").
- Running gpt-researcher / STORM / open_deep_research / DeepWiki on this machine.

## Hard Constraints (free stack)

- NO paid search APIs: Firecrawl and Tavily are banned on this machine. Search = DuckDuckGo (RETRIEVER=duckduckgo, or scrapling) + 3 rotating grandfathered Brave keys (`~/.hermes/scripts/brave-key`, auto-handled by search.sh).
- LLM = DeepSeek API: `export DEEPSEEK_API_KEY=$(grep '^DEEPSEEK_API_KEY=' ~/.hermes/.env | cut -d= -f2-)` — NEVER print the key; `OPENAI_BASE_URL=https://api.deepseek.com`; model `deepseek-chat` (fallback `deepseek-reasoner`).
- Google SERP is hard-blocked from this IP — never attempt it.

## Verified Tool Matrix (tested Aug 2026 on free stack)

| Tool | Verdict | Notes |
|---|---|---|
| DeepWiki (deepwiki.com) | ✅ best zero-setup repo recon | Swap github.com → deepwiki.com; free, no signup; JS SPA → use browser, not curl; check "Last indexed" date for staleness |
| gpt-researcher (assafelovic) | ✅ works with correct env vars | See **gpt-researcher Setup Notes** below for env vars and one-time patches |

## gpt-researcher Setup Notes (free stack)

### Env vars (critical — wrong names silently fall through to defaults)

```
export RETRIEVER=duckduckgo
export OPENAI_API_KEY=$(grep '^DEEPSEEK_API_KEY=' ~/.hermes/.env | cut -d= -f2-)
export OPENAI_BASE_URL=https://api.deepseek.com
# CORRECT names (NOT FAST_MODEL/SMART_MODEL):
export FAST_LLM=deepseek:deepseek-chat
export SMART_LLM=deepseek:deepseek-chat
export EMBEDDING_PROVIDER=huggingface   # needs: pip install langchain-huggingface sentence-transformers
```

- **Env var names**: Use `FAST_LLM`/`SMART_LLM` (not `FAST_MODEL`/`SMART_MODEL`). The config reads `FAST_LLM` with format `provider:model` (e.g. `deepseek:deepseek-chat`). Wrong names silently fall through to the default `openai:gpt-5.4`, which then fails against DeepSeek API.
- **Embedding**: HuggingFace provider downloads `all-MiniLM-L6-v2` on first run (~103 lightweight layers, fast). Fallback: set `EMBEDDING_PROVIDER=ollama` with a local Ollama embedding model to avoid network.

### One-time source patches (apply before first run)

1. **Missing typing import** — `gpt_researcher/actions/query_processing.py`:
   ```python
   # Add at top, after "import json_repair":
   from typing import Any, List
   ```
   Error: `NameError: name 'Any' is not defined`.

2. **No `__main__.py`** — cannot run `python -m gpt_researcher`. Use `python cli.py` directly, or write a custom runner (see `references/`).

### Output path

- `cli.py` has NO `--output_file` flag. It writes to `outputs/<sanitized_title>.md`.
- To write a specific path, use the Python API directly:
  ```python
  import asyncio
  import sys; sys.path.insert(0, "/tmp/dr-test-gptresearcher")
  from gpt_researcher import GPTResearcher
  asyncio.run(GPTResearcher(query="...", report_type="research_report").write_report())
  ```

### CLI invocation (if not using Python API)
```bash
cd <repo>
python cli.py "<query>" --report_type research_report --no-pdf --no-docx
# output → outputs/<sanitized_title>.md
```

## STORM Setup Notes (free stack — verified Aug 2026)

### Install + Config

```bash
mkdir -p /tmp/dr-test-storm && cd /tmp/dr-test-storm
git clone --depth 1 https://github.com/stanford-oval/storm.git .
python3 -m venv venv && source venv/bin/activate
pip install --quiet -e .
pip install --quiet duckduckgo_search   # DuckDuckGoSearchRM not bundled
```

Set `DEEPSEEK_API_KEY` from env without printing:
```bash
export DEEPSEEK_API_KEY=$(grep '^DEEPSEEK_API_KEY=' ~/.hermes/.env | cut -d= -f2-)
```

### Two mandatory patches to `knowledge_storm/rm.py`

**Patch 1 — Deprecated DuckDuckGo backend (required every install):**

The `backend="api"` setting is deprecated; the current `duckduckgo_search` package requires `"auto"`:
```
# Line ~766 in knowledge_storm/rm.py — DuckDuckGoSearchRM.__init__
- self.duck_duck_go_backend = "api"
+ self.duck_duck_go_backend = "auto"
```

**Patch 2 — DuckDuckGoSearchException crashes dsp's giveup_hdlr (required every install):**

The `dsp.giveup_hdlr` accesses `.message` on exceptions to check for rate-limit strings, but `DuckDuckGoSearchException` has no `.message` attribute — causing `AttributeError` after 8 retries exhaust.

Add a custom giveup handler near the top of `rm.py` (after the `from dsp import backoff_hdlr` line):
```python
# After: from dsp import backoff_hdlr
def _duckduckgo_giveup_hdlr(details):
    """Custom giveup handler that safely accesses details.message."""
    msg = getattr(details.exception, 'message', None)
    if msg is None:
        msg = str(details.exception)
    if "rate limits" in msg:
        return False
    return True
```

Then in `DuckDuckGoSearchRM.request()` (line ~803), change the decorator:
```
- giveup=giveup_hdlr,
+ giveup=_duckduckgo_giveup_hdlr,
```

**Patch 3 — Empty SERP crash (rate-limit resilience, required every install):**

When DDG returns zero results (rate-limited or empty SERP), `prepare_table_for_retrieval` encodes an empty list and `retrieve_information` calls `cosine_similarity` on a 1D empty array → `ValueError: Expected 2D array, got 1D array instead: array=[]` in `knowledge_storm/storm_wiki/modules/storm_dataclass.py`.

Guard both spots in `storm_dataclass.py`:
```python
# In prepare_table_for_retrieval, replace:
#   self.encoded_snippets = self.encoder.encode(self.collected_snippets)
# with:
        if not self.collected_snippets:
            self.encoded_snippets = np.zeros((0, 384))
        else:
            self.encoded_snippets = self.encoder.encode(self.collected_snippets)

# In retrieve_information, after the str->list coercion, add:
        if len(self.encoded_snippets) == 0:
            return []
```
`generate_section` already handles an empty `collected_info` (writes from outline alone), so this makes runs rate-limit-tolerant.

### STORM Python runner (working pattern)

```python
# /tmp/dr-test-storm/run_test.py
import os, re, logging, time
from knowledge_storm import STORMWikiRunnerArguments, STORMWikiRunner, STORMWikiLMConfigs
from knowledge_storm.lm import DeepSeekModel
from knowledge_storm.rm import DuckDuckGoSearchRM

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
TOPIC = "your query here"
OUTPUT_DIR = "/tmp/dr-test-storm/results"

lm_configs = STORMWikiLMConfigs()
model_name = "deepseek-chat"
dkw = {"api_key": DEEPSEEK_API_KEY, "api_base": "https://api.deepseek.com", "temperature": 1.0, "top_p": 0.9}
for attr, max_tokens in [("conv_simulator",500),("question_asker",500),("outline_gen",400),("article_gen",700),("article_polish",4000)]:
    lm = DeepSeekModel(model=model_name, max_tokens=max_tokens, **dkw)
    getattr(lm_configs, f"set_{attr}_lm")(lm)

engine_args = STORMWikiRunnerArguments(
    output_dir=OUTPUT_DIR, max_conv_turn=2, max_perspective=2,
    search_top_k=3, max_thread_num=3,
)
rm = DuckDuckGoSearchRM(k=engine_args.search_top_k, safe_search="On", region="us-en")
runner = STORMWikiRunner(engine_args, lm_configs, rm)

start = time.time()
runner.run(topic=TOPIC, do_research=True, do_generate_outline=True,
           do_generate_article=True, do_polish_article=False, remove_duplicate=False)
runner.post_run()
runner.summary()
print(f"Total: {time.time()-start:.1f}s")

# Article at: OUTPUT_DIR/<sanitized_topic>/storm_gen_article.txt
# Sanitized name is truncated at 100 chars; use glob to find:
import glob
candidates = glob.glob(f"{OUTPUT_DIR}/**/storm_gen_article.txt", recursive=True)
```

### Output location — filename truncation gotcha

STORM truncates output dir names at 100 chars. If your topic is long, glob for the article rather than hardcoding the path:
```python
import glob
candidates = glob.glob(f"{OUTPUT_DIR}/**/storm_gen_article.txt", recursive=True)
```

### Search depth for test runs

- `max_conv_turn=2` (default 3) — reduces research iterations
- `max_perspective=2` (default 3) — fewer question angles
- `search_top_k=3` — 3 results per query (already small)
- Typical run: ~3 min for all three stages combined

### Known limitations on free stack

- Wikipedia page scraping silently fails (10-15 errors of `NoneType has no attribute 'text'` per run) — DuckDuckGo text-only API fetches no HTML content. Actual web articles load fine.
- Output has inline citations (`[1]`, `[2]`...), no tables, deep narrative prose.
- `storm_gen_article_polished.txt` requires `--do_polish_article=True` (disabled by default).
| Stanford STORM (stanford-oval/storm) | ✅ works, ~3 min | Pipelines: knowledge curation → outline → article; output = `storm_gen_article.txt`. See **STORM Setup Notes** below for two mandatory patches + working runner. |
| langchain open_deep_research | ⚠️ officially no DDG | SearchAPI enum = TAVILY / OPENAI / ANTHROPIC / NONE only — needs a search adapter for the free stack; actively maintained |
| dzhng/deep-research | ❌ skip | Firecrawl-only (paid) |
| Alibaba Tongyi DeepResearch | ⚠️ skip unless model-only | Full agent needs Serper + Jina (paid); 30B-A3B needs ~2×A100 locally |
| ChatGPT Deep Research + GitHub connector | ❌ paywall | Plus $20/mo minimum |
| GitHub Copilot CLI /research | ⚠️ | Copilot Free includes CLI + 50 agent-mode requests/mo; hard-coded model, no DeepSeek routing |

## Test Harness (compare tools apples-to-apples)

1. ONE shared query across all tools (same test subject — e.g. one GitHub repo) so results are comparable.
2. Each tool in isolated `/tmp/<tool>/`: `git clone --depth 1 <repo> .` + `python3 -m venv venv && source venv/bin/activate && pip install --quiet -e .` (or requirements.txt).
3. Export DeepSeek key from .env WITHOUT printing (grep + cut, above).
4. Timebox ~13 min/lane; kill and save partial output if exceeded.
5. Write report/article to a file; verify the file exists + capture size + head BEFORE claiming success.
6. Rate each tool: per-tool result table (attribute | detail | source) + explicit + / - bullets. This is Max's "test them and rate" output format — his ebike-table style: tables, not prose walls.

## DeepWiki Usage Notes

- Free, no signup, any public repo. Generates: architecture, code-entity→file tables, benchmarks, config, deployment, eval, CI sections. Citations = real files + line ranges (e.g. "README.md 1-20") — verifiable.
- Describes the repo; does NOT evaluate suitability ("is this practical on DeepSeek+DDG?" needs an agent or human).
- Index can lag months behind hot repos (shows "Last indexed: <date>").
- Private repos require paid Devin indexing.

## Repo Due-Diligence Checklist (native Hermes — no new tool needed)

README/wiki + tests/CI (.github/workflows actually running) + commit frequency (not stars) + open issues/PR backlog + releases/semver + LICENSE + SECURITY.md. Implement with codebase-inspection / github-operations / code-review-expert skills.

## Scale Reality

The 300-800 page ceiling is search-discovery rate limits (free Brave 429s under concurrent subagent load; DDG ok), NOT agent scale. Hermes fan-out for async breadth: delegate_task (3 concurrent, configurable; nesting depth 2 → up to 9 leaves), spawned `hermes` processes / tmux / cron for durable runs, scrapling bulk fetches for hundreds of URLs. Read cost on DeepSeek ≈ $0.30-0.90 for 300-800 pages. Self-hosted SearXNG is the single unlock that removes the discovery wall.

### What would have worked
```
export FAST_LLM=deepseek:deepseek-chat
export SMART_LLM=deepseek:deepseek-chat
export RETRIEVER=duckduckgo
export OPENAI_API_KEY=$(grep '^DEEPSEEK_API_KEY=' ~/.hermes/.env | cut -d= -f2-)
export OPENAI_BASE_URL=https://api.deepseek.com
export EMBEDDING_PROVIDER=huggingface
```

## Community Picks (Aug 2026, verified threads)

- Open DeepWiki (AsyncFuncAI/deepwiki-open) — self-hosted DeepWiki, local models, private repos.
- af-deep-research (Agent-Field) — Ollama parallel swarm, Jina search without API key, repo due-diligence oriented.
- Davia (davialabs/davia) — local editable repo wiki.
- GitNexus — in-browser import/call graph intelligence (early).

Session detail (queries used, DeepWiki's actual output, community thread URLs): `references/2026-08-free-stack-deep-research-trial.md`.
