# Agent-Orchestration Challenges — Source Bank

Condensed knowledge bank from LANE 3 (challenge/context) research for the Hermes Agent review article (medium-automation pipeline, X post 2066883577141428563, research date 2026-08-14). All claims verified in opened page body text (see `lane3-notes.md` in the article's research dir for full quotes). Reuse for any article/analysis on agent orchestration, multi-agent research agents, or "orchestration vs model quality."

Thesis being challenged: nested orchestration (orchestrator sub-agents spawning leaf agents) makes research/analyst agents dramatically better; better orchestration beats better models alone.

## Challenge sources (6)

| Source | What it establishes (key claims) |
|---|---|
| arXiv:2503.13657 — "Why Do Multi-Agent LLM Systems Fail?" (MAST, UC Berkeley, v3 Oct 2025) | First Multi-Agent System Failure Taxonomy: 14 failure modes, 3 categories (system design issues, inter-agent misalignment, task verification), kappa 0.88, from 1600+ annotated traces across 7 MAS frameworks. Abstract: "performance gains on popular benchmarks are often minimal." |
| Towards Data Science — "The Multi-Agent Trap" (Kaushik Rajan, Mar 14 2026) | 0.95^20 = 35.8% → "agents that succeed 19 out of 20 times... a system that fails nearly two-thirds of the time." 10k-token single-agent workflow = 35k tokens across 4 agents (3.5x). Coordination gains plateau beyond 4 agents. Gartner: 40%+ of agentic AI projects canceled. |
| Zartis — "The Compounding Errors Problem" (Mar 16 2026) | Wand.ai production data: 1% per-token error rate → 87% cumulative failure by token 200. 0.85^10 = 20% end-to-end. "Compounding is multiplicative... no amount of model improvement fully solves the structural problem." Cites arXiv:2509.09677 (Illusion of Diminishing Returns) on self-conditioning error feedback. |
| Augment Code — "AI Agent Loop Token Costs" (Apr 6 2026, upd Jun 18) | 95% per-step reliability → 60% e2e over 10 steps; retries ≈ 40% more tokens than perfect system. Subagent isolation ~40% fewer tokens in benchmarks. "Single-agent approach remains cheaper for longer chains." |
| Redis — "Why Multi-Agent LLM Systems Fail & How to Fix Them" (Apr 22 2026) | Error compounding across stages surfaces as hallucinations/ambiguity/drift. Architecture + coordination are the most common culprits: "Model capability is rarely the root cause." Coordination tokens crowd out task capacity. |
| Google DeepMind — DeepSearchQA (arXiv:2601.20975, Jan 28 2026) | 900-prompt deep-research benchmark, 17 fields, causal-chain tasks. o3 Deep Research Fully Correct 44.24%, Fully Incorrect 20.09%; o4-mini Fully Correct 40.36%, Fully Incorrect 24.19% — "rapid degradation in the ability to maintain coherent long-horizon search strategies." Failure modes: premature stopping (under-retrieval) + hedging. |

## Support / complicating sources (4)

| Source | What it establishes |
|---|---|
| Anthropic Engineering — "How we built our multi-agent research system" (Jun 13 2025) | Multi-agent beat single-agent Claude Opus 4 by 90.2% on internal eval. Honest caveat: "Multi-agent systems work mainly because they help spend enough tokens." Failure modes: premature continuation, verbose queries, wrong tools, duplicate work/gaps without detailed delegation prompts. |
| OpenRouter — "Surpassing Frontier Performance with Fusion" (Jun 12 2026) | Panel+judge mixture-of-agents on DRACO deep-research benchmark (arXiv:2602.11685): Fable 5 + GPT-5.5 fused 69.0% vs Fable 5 alone 65.3%; budget panel (Gemini 3 Flash, Kimi K2.6, DeepSeek V4 Pro) within 1% of Fable 5 at 50% cost; self-fusion lifts Opus 4.8 58.8 → 65.5. Vendor-reported numbers. |
| TrueFoundry — "The Fable 5 & Mythos 5 Ban" (Jul 30 2026) | Jun 13 2026: Anthropic disabled Fable 5 + Mythos 5 globally — US Dept of Commerce export-control directive (foreign-national access bar); restored ~Jul 1 2026. Multi-provider gateways stayed up; single-provider dependence = single point of failure. Corroborated by PCMag (Jun 24) and explainx.ai (ban lifted Jul 1). |
| PRNewswire — "SuperAI Singapore 2026 Sells Out" (Jun 9 2026) | 10,000 attendees, Marina Bay Sands, Singapore AI Week Jun 8-14 2026; 150+ speakers (Srinivasan, Tegmark, Evans, Ramine Tinati/DeepMind); theme: AI "from research frontier to real-world deployment." |

## Article-facing synthesis (what a thesis-supporting article must concede)

1. Nested orchestration is not free: token multipliers (3.5x, TDS), retry taxes (~40%, Augment), coordination-context crowding (Redis).
2. Deep chains amplify reliability in both directions — without verification gates, compounding errors swamp gains (MAST category iii = task verification; cross-pollination/verification is the differentiating mitigation to highlight).
3. Frontier research agents fail outright ~20% on long-horizon benchmarks (DeepSearchQA) — "dramatically better" needs baseline-quantified framing.
4. Orchestration is a design space, not a depth contest: flat parallel panels (OpenRouter Fusion, incl. cheap open models) reach frontier-level deep-research performance — nested hierarchy is one valid point, not the only one.
5. Model access is a policy variable (Fable 5 ban Jun 13 2026) — provider-agnostic orchestration is a resilience hedge; this actually supports "orchestration > model" in an unintended way.

## Strongest challenge quotes (drop-in)

- "no amount of model improvement fully solves the structural problem" — Zartis
- "performance gains on popular benchmarks are often minimal" — MAST abstract
- "o3 Deep Research Fully Correct 44.24%... Fully Incorrect 20.09%" — DeepSearchQA
- "Multi-agent systems work mainly because they help spend enough tokens" — Anthropic
- "a 10-step sequential agent with 95% per-step reliability spends approximately 40% more tokens on retries" — Augment Code
