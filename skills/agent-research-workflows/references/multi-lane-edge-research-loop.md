# Multi-Lane Edge Research Loop

Session captured: 2026-05-03
Reason: Max corrected generic task orchestration: non-trivial workflows/questions should use web browsing and source-diverse subagents to find edge/deeper knowledge, then review sources, sharpen the question, add complexity, simplify, and update durable knowledge stores.

## Trigger

Use this reference when a task is non-trivial, fast-moving, strategic, technical, or likely to benefit from current external knowledge.

Skip or downgrade only when:
- the task is purely local/offline/private;
- the answer is a tiny stable lookup;
- time-critical execution matters more than edge discovery;
- Max explicitly says not to research.

## Core Loop

```text
intent -> LCM/local recall -> sharper question -> parallel source lanes -> source review -> loop if weak -> complexity pass -> synthesis -> verification -> durable learning
```

Search is not just evidence collection. Search should improve the question.

## Required Lanes for Medium+ Research

Run independent source lanes when useful, normally one focused model + one primary tool per lane:

1. Official / primary sources
   - Docs, changelogs, standards, papers, vendor engineering posts.
   - Ask: What is canonical? What changed recently? What limits/caveats/policy matter?

2. GitHub / code reality
   - Repos, issues, PRs, releases, examples, package registries.
   - Ask: Is it maintained? What bugs/workarounds/examples reveal reality beyond docs?

3. Reddit / forums / HN
   - Practitioner complaints, failure modes, workarounds, tradeoffs.
   - Treat as signal, not authoritative fact.

4. X / public-current signal
   - Fresh expert debate, announcements, weak signals.
   - Public X may block; fall back to authenticated browser lane, snippets, blogs, HN, GitHub discussions, or skip with caveat.

5. General web
   - High-quality explainers, benchmarks, case studies, expert blogs.
   - Filter aggressively for SEO sludge.

6. Experimental 20% lane
   - About one in five eligible workflows, or when default search feels stale, try a new/different tool or search style: Playwright MCP, Stagehand, browser-use, crawl4ai, GPT Researcher, STORM, GraphRAG, Ragas/DeepEval-style checking, etc.
   - Compare relevance, source quality, extraction cleanliness, latency, reliability, and token cost before promoting.

## Source Card

```yaml
source_card:
  lane: official | github | reddit | x | web | experimental
  url: string
  title: string
  date_or_recency: string
  source_quality: primary | high | medium | weak-signal | blocked
  claim_supported: string
  quote_or_evidence: string
  caveats: string
  next_question: string
```

## Source Review Gate

A reviewer must ask sharper questions after seeing sources:

- Which claims have primary sources?
- Which are only anecdotal?
- Which sources disagree, and why?
- Are sources recent enough for this domain?
- Did we find edge knowledge or only generic consensus?
- What better question exists now that evidence is visible?
- Would a domain expert consider this source set strong or embarrassing?

Pass only when:
- primary/official sources were checked when applicable;
- key claims have independent support;
- uncertainty and contradictions are explicit;
- fact, interpretation, anecdote, and speculation are separated;
- at least one edge insight was found, or no credible edge was found after a real attempt.

Loop back if:
- sources are shallow;
- no primary source backs a technical/factual claim;
- source diversity is missing;
- no query variants were tried;
- the answer feels elegant too early.

## Complexity Before Simplification

Before writing the final answer, deliberately add:
- edge cases;
- contradictions;
- failure modes;
- second-order effects;
- scale/time/budget/stack variants;
- strongest opposing recommendation.

Then simplify into decision rules, a filesystem tree, ranked options, or a concise answer.

## Model / Tool Ledger

For ticketed or durable work, record:

```yaml
step_id:
model:
provider:
role: coordinator | search_lane | source_reviewer | complexity_reviewer | synthesizer | coder | verifier
primary_tool:
why_this_lane:
cheaper_or_faster_alt_considered:
sources_used:
estimated_tokens:
estimated_ram:
latency:
```

## Resource Notes From 2026-05-03 Inspection

- Main orchestrator observed: `gpt-5.5` via `openai-codex`.
- LCM active locally.
- Main Hermes Python process observed around 119 MB RSS.
- Browser/Chrome renderer processes often 80-270 MB each; browser-heavy lanes can add 0.6-1.5+ GB.
- Recent child/subagent sessions often ranged ~100k to 1M+ total tokens including cache reads depending lane size.
- A 4-lane research fanout can reach hundreds of thousands to multiple millions of total tokens including cache reads.
- Disk pressure matters: during the captured run, critically low disk caused `No space left on device` errors and browser/temp failures.

## Durable Updates

After every material step, update the right layer:
- ticket/continuity: operational state and progress;
- manager: local workflow/runbook policy;
- wiki/GBrain: reusable synthesis and source maps;
- skill/reference: reusable procedure or session-specific technique;
- memory: only stable preferences/environment facts.

Do not dump transient task logs into memory.
