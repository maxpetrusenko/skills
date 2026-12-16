---
name: autoresearch-llm-wiki-loop
description: Run a lightweight autoresearch loop that web-searches, captures raw results, and updates a Karpathy-style LLM wiki with what worked and what didn't.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [autoresearch, llm-wiki, research, continuity, web-search, duckduckgo]
    category: software-development
    related_skills: [llm-wiki, hermes-continuity-logging, task-preflight-and-live-research]
---

# Autoresearch LLM Wiki Loop

Use this when the user wants a repeatable research loop that:
- searches the web
- stores raw findings
- maintains a Karpathy-style markdown wiki
- records what worked and what didn't after each run

## When this skill activates

Use it when the user asks for any of these:
- "make the llm wiki required after web searching"
- "update the wiki with what worked and what didn't"
- "set up an autoresearch loop"
- "keep research learnings in a persistent wiki"

## Current implementation on this machine

Primary script:
- `~/.hermes/scripts/autoresearch_llm_wiki.py`

Default wiki path:
- `~/wiki`
- can be overridden with `WIKI_PATH`

The script does four useful things in one pass:
1. initializes the wiki if missing
2. runs a web search
3. writes a raw source file plus a query page
4. updates concept pages that track the loop and operational learnings

## Commands

Initialize the wiki:
```bash
python3 ~/.hermes/scripts/autoresearch_llm_wiki.py init
```

Run one research cycle:
```bash
python3 ~/.hermes/scripts/autoresearch_llm_wiki.py run \
  --query "Karpathy autoresearch loop" \
  --worked "DuckDuckGo HTML fallback search returned parseable results" \
  --failed "Firecrawl credits were exhausted"
```

Use multiple `--worked` and `--failed` flags when needed:
```bash
python3 ~/.hermes/scripts/autoresearch_llm_wiki.py run \
  --query "latest MCP browser auth workflows" \
  --worked "Search results produced relevant GitHub repos" \
  --worked "Wiki pages updated cleanly" \
  --failed "Vendor docs were blocked behind login" \
  --failed "One source had SSL issues in this environment"
```

## Files created/updated per run

The loop updates these wiki areas:
- `~/wiki/raw/articles/YYYY-MM-DD-<query>.md`
- `~/wiki/queries/YYYY-MM-DD-<query>.md`
- `~/wiki/concepts/autoresearch-loop.md`
- `~/wiki/concepts/research-ops-log.md`
- `~/wiki/index.md`
- `~/wiki/log.md`

## Expected wiki structure

The script initializes a minimal Karpathy-style wiki:
- `SCHEMA.md`
- `index.md`
- `log.md`
- `raw/articles/`
- `raw/papers/`
- `raw/transcripts/`
- `raw/assets/`
- `entities/`
- `concepts/`
- `comparisons/`
- `queries/`

## Working method that proved useful

When normal web tooling is degraded, keep the loop alive instead of stopping:
1. try the normal web tooling first if available
2. if provider-backed search/extract is blocked or out of credits, fall back to the local script
3. capture the fallback itself in `What worked` / `What didn't`
4. keep the wiki updated even when retrieval is imperfect

This matters because the user explicitly wanted the wiki updated after web searching, not a plan or a dead end.

## Verification

After setup or changes:
1. compile the script
```bash
python3 -m py_compile ~/.hermes/scripts/autoresearch_llm_wiki.py
```
2. initialize the wiki
```bash
python3 ~/.hermes/scripts/autoresearch_llm_wiki.py init
```
3. run one smoke-test query
```bash
python3 ~/.hermes/scripts/autoresearch_llm_wiki.py run --query "Karpathy autoresearch loop" --worked "smoke test ran" --failed "none"
```
4. read these files to confirm the run landed:
- `~/wiki/index.md`
- latest file under `~/wiki/queries/`
- `~/wiki/concepts/autoresearch-loop.md`
- `~/wiki/concepts/research-ops-log.md`
- `~/wiki/log.md`

## Pitfalls

- Do not rely only on provider-backed `web_search` / `web_extract` if the environment has quota or credit issues.
- The point is not just searching; the point is preserving the operational learnings in the wiki after each search cycle.
- Record failures explicitly. They are part of the loop state.
- If `WIKI_PATH` is unset, the script defaults to `~/wiki`; don’t assume a different location.
- On this machine, direct HTTP fetches may require SSL-verification bypass in fallback paths because of a self-signed chain in the environment.

## Good follow-up

If the user wants this on autopilot, wire the script into cron and make each run append new `--worked` / `--failed` observations from the current cycle.
