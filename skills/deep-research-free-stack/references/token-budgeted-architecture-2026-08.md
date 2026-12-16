# Token-Budgeted Modular Deep-Research Architecture (2026-08-06)

Condensed from `~/Desktop/Projects/deep-research-test-results/improve-pipeline/` — research lanes: `context-sharding.md` (architecture + cost), `oss-repos-100k.md` (14-repo survey), `websearch-options.md` (20-option catalog), `pushback-context.md` (adversarial verdict). Full plan: `IMPROVE-PLAN.md`.

## Why 100k tokens per agent (evidence)

- **Lost in the Middle** (Liu et al, NAACL 2024): facts in the middle third of a 20-doc context lose ~15-25% accuracy. Position-1 items ~90%; middle items ~65-75%.
- **Needle-in-a-Haystack** (Kamradt): degradation is monotonic through the middle; multi-needle synthesis <50% accuracy at 32k+ tokens.
- **RULER** (Rubin et al): effective context is often 30-50% shorter than the nominal window.
- **Bottom line**: monolithic 200-500k research pipelines are architecturally unsound for multi-hop synthesis. 100k stays within the usable attention band for DeepSeek V3/R1 (128k nominal).

## Recommended pipeline (5 stages, compact JSON state)

```
Stage 1 PLAN      budget 90k   input: query (~170t)      output: outline + claim headers (~2.4k)
Stage 2 RETRIEVE  budget 95k   input: query+outline      output: evidence log + claims (~14k)
Stage 3 EVAL      budget 100k  input: claims+evidence    output: verdicts + gaps (~8.8k)
  └─ if confidence < threshold → LOOP BACK to Stage 2 with gap query
Stage 4 GROUND    budget 120k  input: verdicts+gaps      output: grounded section drafts (~20k)
Stage 5 WRITE     budget 100k  input: drafts+claims      output: final report (~15k)
```

State schema (serialized JSON, token estimates):
- Query: query_text + constraints + audience ≈ 170t
- Outline: section titles + per-section questions + known gaps ≈ 400t
- Claim-Source Table: claims[{id, text, url, title, reliability, evidence_strength, stance}] — 20 claims ≈ 4-6k
- Evidence Log: retrieved chunks with relevance scores ≈ 3-8k
- Gaps/Verdicts: unanswered questions + contradictions + confidence ≈ 1.5k
- Drafts: per-section markdown with cited claim ids ≈ 8-15k

## Budget flex rules

| Stage | Default | Flex | Why |
|---|---|---|---|
| Plan | 100k | 60-70k DOWN | lightest stage, query+outline only |
| Retrieve | 100k | — | I/O heavy, scales with sources |
| Eval | 100k | 80k DOWN | works on claim summaries, not full evidence |
| Ground | 100k | 120-150k UP | needs ALL artifacts simultaneously; truncation here = hallucination |
| Write | 100k | 120k UP for >8k-word reports | cross-referencing citations |

NEVER exceed 150k — attention quality degrades past this regardless of model.

## Cost model (DeepSeek pricing)

- DeepSeek V3: ~$0.27/M input, ~$1.10/M output. R1: ~$0.55/M input, ~$2.19/M output.
- 5×100k modular (R1, 80k in + 15k out per stage) ≈ **$0.39/run**.
- Monolithic 500k (needs GPT-4o-class model, 200k cap): ≈ **$1.28/run** (3.3x more) AND suffers lost-in-the-middle.
- Iteration loops multiply cost — budget 1-2 gap-fill loops.

## No OSS repo does this (survey of 14)

All are one-shot pipelines (STORM, open-deep-research), unbounded agentic loops (gpt-researcher, OWL), or general frameworks (LangGraph, smolagents, CrewAI). None enforces a per-task token budget with compact state passing. Closest:
- **dzhng/deep-research** (19.5k stars, MIT): per-result `trimPrompt(25k chars)` + `learnings[]` string list + `ResearchProgress` state. Best approximation, Firecrawl-backed.
- **LangGraph** (143k stars, MIT): per-node state dict + manual truncation edges. The right scaffold; enforcement is DIY.
- **Letta/MemGPT** (letta-code): memory block paging ≈ virtual context. Conceptually closest but overkill for bounded single-query research.
- **smolagents** (28.7k stars): `TokenUsage` tracking built in; lightweight base for a from-scratch build.

Conclusion: build our own modular pipeline (LangGraph-style node/state discipline on DeepSeek). That's the differentiator — nobody ships it.

## Websearch options (tiered)

FREE NOW (deploy today):
- **Jina Reader** r.jina.ai + s.jina.ai — URL extraction + SERP with citations; 10M free tokens, 500 RPM reader / 100 RPM SERP. Best free grounding upgrade: raw URL → LLM-ready markdown with source attribution.
- **SearXNG** self-hosted — metasearch over 274 engines; VPS $5-20/mo; free per query; adds source diversity.
- **Brave Search** free tier — 2,000 queries/month; clean SERPs.
- **Wikipedia API** — structured encyclopedic facts with inline citations; free fallback.

PAID-LOW (needs Max approval):
- Tavily Search $0.008/q (1k free credits; best citation quality per dollar); Tavily Deep Research $0.12-2.00/q (agentic).
- Exa Search $0.007/q (neural SERP, $10 free credits/mo).
- Linkup Search $0.005/q (4k free queries on signup; SOC 2).

PAID-HIGH (needs Max approval + budget):
- Perplexity Sonar Deep Research $0.50-2.00+/q complex; best-in-class citations.
- OpenAI Deep Research API $1-5/q (o3-deep-research; $10/M in, $40/M out + $10/1k tool calls).
- Gemini Deep Research API $0.50-3/q (Interactions API, background mode, grounding fee).
- Firecrawl: BANNED on Max's machine — never use.

## Adversarial validation pattern

When Max asks to "push back" on a proposed design/premise, run a dedicated adversarial research lane explicitly instructed NOT to confirm the premise — hunt counter-evidence (leader's opposite bet, benchmark data, cost/latency modeling, handoff information-loss), then reach a balanced verdict. The 100k premise survived adversarial review; Google's 1M-2M context bet and agent-handoff loss were the counter-arguments tested. Use this pattern before locking architecture decisions.
