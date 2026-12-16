# Free-Stack Deep Research Tool Diagnostics — 2026-08-05

Session detail behind the SKILL.md table. All verified by actually running each tool on
Max's Mac (16 GiB, macOS, Python 3.13, DeepSeek API, free search stack). Test query was
"top 5 ebikes under $500/$1000/$2000 with specs + sources"; artifacts went to
/tmp/dr-test-bikes/ then copied to ~/Desktop/Projects/deep-research-test-results/bikes/.

## STORM (stanford-oval/storm) — WORKING (best)

Install: `git clone --depth 1`, `python3 -m venv venv && source venv/bin/activate && pip install -e .`, `pip install duckduckgo_search`.

Patches in `knowledge_storm/rm.py`:
1. `backend="api"` → `backend="auto"` (deprecated warning otherwise).
2. Replace `dsp.giveup_hdlr` usage with a custom handler — the DSP handler accesses
   `.message` on `DuckDuckGoSearchException` which lacks it → AttributeError after 8
   retries. Add a try/except that swallows the exception type properly.

Runner shape (works — positional args!):
```python
from knowledge_storm import STORMWikiRunnerArguments, STORMWikiRunner, STORMWikiLMConfigs
from knowledge_storm.lm import DeepSeekModel
from knowledge_storm.rm import DuckDuckGoSearchRM
lm_configs = STORMWikiLMConfigs()
lm_configs.set_conv_simulator_lm(DeepSeekModel(model="deepseek-chat", max_tokens=500, api_key=KEY, api_base="https://api.deepseek.com", temperature=1.0, top_p=0.9))
# ...set_question_asker_lm / set_outline_gen_lm / set_article_gen_lm / set_article_polish_lm
engine_args = STORMWikiRunnerArguments(output_dir=..., max_conv_turn=2, max_perspective=2, search_top_k=3, max_thread_num=3)
rm = DuckDuckGoSearchRM(k=3, safe_search="On", region="us-en")
runner = STORMWikiRunner(engine_args, lm_configs, rm)   # positional, NOT keyword
runner.run(topic=TOPIC, do_research=True, do_generate_outline=True, do_generate_article=True, do_polish_article=False, remove_duplicate=False)
```

Result: real DDG search, real article. Caveats: STORM truncates its own output dir name to
38 chars (glob for `**/storm_gen_article.txt`), no URLs file emitted when DDG is the RM,
article cells can be truncated when article-gen max_tokens is low (700 → cut rows).

## open_deep_research (langchain-ai) — RUNS but SEARCHLESS

Install: `git clone --depth 1`, `pip install -e .`.

Config via `configurable` dict (works — see runner pattern):
- `research_model`/`summarization_model`/`compression_model`/`final_report_model` = `deepseek:deepseek-chat`
- `GET_API_KEYS_FROM_CONFIG: True` + `apiKeys: {"DEEPSEEK_API_KEY": ...}` — the `deepseek:`
  langchain-native prefix does NOT read env vars for the key.
- `search_api: "none"` — the SearchAPI enum in src/open_deep_research/configuration.py is
  exactly ANTHROPIC / OPENAI / TAVILY / NONE. No DuckDuckGo, no Firecrawl. "NONE" exists
  for MCP-only setups; without an MCP search server the run is searchless.

Patches needed:
1. `create_deep_researcher()` returns an already-compiled graph — do NOT call `.compile()` again.
2. Do NOT use `openai:` prefix + OPENAI_BASE_URL for DeepSeek: the tool requests
   `json_schema` response_format, which DeepSeek rejects with
   "This response_format type is unavailable now". The `deepseek:` prefix avoids that path.

Result: 25k-char structured report, but search=none → report content is parametric model
knowledge and HALLUCINATED provider support (claimed DDG/Brave/Perplexity/Firecrawl —
false per the enum). Treat every claim from a searchless run as unverified.

## gpt-researcher (assafelovic) v0.14.7 — FRAGILE/BROKEN on this stack

The full diagnostic trail (each found by reading installed source, not docs):
1. `gpt_researcher/actions/query_processing.py` missing `from typing import Any, List` → NameError.
2. No `python -m gpt_researcher` entrypoint in a clone (no __main__.py) — use
   `python cli.py "<query>" --report_type ...` or a custom asyncio runner around `GPTResearcher`.
3. Env vars renamed: `FAST_LLM` / `SMART_LLM` / `STRATEGIC_LLM` (NOT FAST_MODEL/SMART_MODEL),
   values are `provider:model` e.g. `deepseek:deepseek-chat`.
4. The `deepseek` provider reads `DEEPSEEK_API_KEY` env var (NOT OPENAI_API_KEY) —
   `KeyError: 'DEEPSEEK_API_KEY'` in llm_provider/generic/base.py:253.
5. `EMBEDDING='huggingface:all-MiniLM-L6-v2'` (provider:model format; EMBEDDING_PROVIDER deprecated).
6. `RETRIEVER=duckduckgo` needs `pip install duckduckgo_search` (imports `from ddgs import DDGS`);
   without it the retriever silently returns empty.
7. THE SILENT KILLER: `report_source` MUST be the enum string `"web"`.
   Passing `"web_search"` matches NO branch in conduct_research → research_data stays []
   → report says "No sources were retrieved" with ZERO errors. This burned 5 attempts.
8. Even fully configured, the run segfaults (exit 139) in the embedding/multiprocessing
   context-retrieval step after successfully finding + scraping sources.

Verdict: pin an older version (the one that produced the original ebike tables) or disable
the embedding step if a future session needs gpt-researcher.

## DeepWiki (deepwiki.com)

Cloud, free, repo-docs only. Replace github.com → deepwiki.com in any public repo URL.
JS SPA — curl gets a "Loading..." shell; use the browser tool to read content. Good for
repo comprehension (architecture, code-entity maps, benchmarks), cannot do topic research.

## Independent audit (ChatGPT Pro) of the drafts — the source-quality lesson

STORM article scored 3/10, ODR report 2/10. Recurring failures:
- Prices from stale shopping-guide blogs (Specialized Turbo Vado 3.0 $1,950 vs actual $2,999.99;
  Gazelle Medeo T9 $1,999 vs ~$3,899 CAD; Aventon Soltera $949 vs Soltera 2.5 $1,199)
- Discontinued/old-gen models presented as current (RadMission, RadCity 5 Plus sold out,
  Ride1Up Roadster V2 → V3, Velotric Discover 1 → Discover 2, Lectric XPremium → XP4/XPeak 2.0)
- Specs blended across generations (Trek Dual Sport+ 2: Hyena rear hub 250Wh, NOT Bosch 400Wh;
  Ride1Up LMT'D claimed both Gates belt AND Shimano derailleur — contradictory; Prodigy V2 =
  Brose mid-drive, not Bafang M420)
- Class definitions wrong (Class 3 = pedal-assist to 28 mph; throttle is not the marker)
- Bracketed citations with no bibliography; URLs ≠ verification
- Budget tier needs safety filtering (UL 2849 / UL 2271, replacement-battery availability,
  brakes, warranty, recall history), not just specs

The fix is the verification-layer pipeline in SKILL.md: draft → verify vs manufacturer
pages → filter → publish with per-row sources.
