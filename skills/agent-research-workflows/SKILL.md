---
name: agent-research-workflows
description: Use when running agent-assisted research loops that combine local skill preflight, live web research, browser retrieval, result capture, bounded retries, knowledge-base updates, and durable lesson preservation.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, preflight, browser, live-research, knowledge-base, agents]
    related_skills: [llm-wiki]
---

> Max local override: Firecrawl is inactive. Use gstack/browser first for live web research. Do not start with Firecrawl-backed `web_search`/`web_extract`; if they surface quota/credit errors, rotate immediately.

# Agent Research Workflows

## Overview

This umbrella covers the class of workflows where Hermes researches before or during execution: local skill preflight, live online research, browser-assisted retrieval, persistent-session browsing, bounded failure handling, and updating a lightweight knowledge base with what worked. It replaces several narrow session-specific skills.

## When to Use

Use when the user asks to:

- do a non-trivial or fast-moving task where local skill coverage may be stale
- run preflight before implementation and decide whether live research is needed
- collect web results and update a Karpathy-style LLM wiki or research notes
- interact with websites using a compliant, bounded browser workflow
- preserve findings from current docs/search into reusable local knowledge

Do not use when the answer is fully contained in local files, a loaded skill, or a simple one-off web lookup.

## Standard Workflow

1. Local preflight: scan/load relevant existing skills and inspect project context.
2. Decide research scope: no live research, quick web lookup, or focused research subagent/background worker. For Max's non-trivial questions/workflows, default to multi-lane live research that can find edge/deeper knowledge rather than only confirming the first framing.
3. Sharpen the question before broad search: identify what the user is really deciding/building/avoiding, what a shallow answer would miss, and what evidence would change the answer.
4. Use gstack/browser first for live web research on Max's machine; Firecrawl is inactive.
5. Use `web_search`/`web_extract` only when clearly useful and not Firecrawl-backed; if Firecrawl/quota/credit errors appear, rotate immediately.
6. For medium+ research, split source discovery into lanes: official/primary sources, GitHub/code/issues, Reddit/forum/HN, X/public-current signal when accessible, general web, and about 20% of the time a bounded experimental agentic-search/browser/retrieval tool.
7. Capture source cards with URL, date/recency, claim supported, evidence quote, quality, caveats, and next question.
8. Run a source-review gate before synthesis. Loop back if sources are shallow, lack primary support, lack diversity/freshness, or if the answer feels elegant too early.
9. Add complexity before simplification: edge cases, contradictions, failure modes, second-order effects, and strongest opposing recommendation.
10. Execute or answer using the reviewed context.
11. Preserve reusable lessons in skills/references/wiki/GBrain/manager, not transient task logs.

## Sub-Workflows

### Task preflight and live research

Use before implementation when the task may depend on current tools, APIs, or existing local skills. Decide scope, optionally spawn a focused research subagent, then preserve proved-useful findings. Original reference: `references/task-preflight-and-live-research.md`.

### Multi-lane edge research loop

Use for Max's non-trivial questions/workflows where live research should find edge/deeper knowledge, not just support the first framing. Split source discovery into official/primary, GitHub/code, Reddit/forum/HN, X/public-current signal, general web, and an occasional experimental tool lane; run a source-review gate that asks sharper follow-up questions before synthesis. Reference: `references/multi-lane-edge-research-loop.md`.

### Autoresearch LLM wiki loop

Use for lightweight repeated loops that web-search, capture raw results, and update a local LLM wiki with what worked and what did not. Original reference: `references/autoresearch-llm-wiki-loop.md`.

### Compliant browser research runner

Use for persistent browser sessions, search-first retrieval, challenge detection, evidence capture, and explicit stop conditions. This is not stealth or bot-evasion; it is robust compliant interaction. Original reference: `references/compliant-browser-research-runner.md`.

### Agent-first marketplace design research

Use when a user asks to think through or design a marketplace/service-booking product where an agent mediates demand, supply, booking, payments, and operations. Inspect local repo/data/docs first, split research into focused lanes, then save an execution brief and update project tasks. Reference: `references/agent-first-marketplace-design-research.md`.

## Browser Policy

- On Max's machine, use gstack/browser first for live web research; Firecrawl is inactive by preference and config.
- Use `web_search`/`web_extract` only if they are clearly better for the task and do not keep retrying Firecrawl.
- Reuse persistent state when appropriate.
- Detect CAPTCHA/challenge/auth pages and stop or switch modes rather than bypassing.
- Capture evidence before exit.
- Send alerts only when a workflow explicitly has an alert contract.

## Verification Checklist

- [ ] Relevant local skills were checked first.
- [ ] Live research scope was justified.
- [ ] Sources or raw results were captured.
- [ ] Browser retries were bounded with stop conditions.
- [ ] Durable findings were saved to an appropriate skill/reference/log.

## Common Pitfalls

1. Doing live research reflexively for stable local tasks.
2. Treating browser challenge handling as evasion. Stop, report, or choose a compliant alternate path.
3. Saving one-off search results as top-level skills instead of support references.
4. Forgetting to execute the actual task after research.
5. Letting one generic web search stand in for source-diverse research on non-trivial asks.
6. Synthesizing before source review. A reviewer should ask better follow-up questions after seeing evidence and loop back when sources are weak.
7. Treating Reddit/X/community discussion as fact. Use it as edge/failure-mode signal unless corroborated by primary, repo, or other reliable evidence.
8. Producing an elegant answer before deliberately adding complexity, contradictions, and failure modes.
9. Trying experimental tools performatively. The 20% lane should compare quality/cost/reliability against the default and only promote repeatable wins.
