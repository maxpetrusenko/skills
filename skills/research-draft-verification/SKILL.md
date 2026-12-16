---
name: research-draft-verification
description: "Verify LLM/STORM research drafts against live ground truth."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [research, verification, fact-checking, STORM, ground-truth, pricing]
    category: research
    related_skills: [verification-before-completion, grounded-citations, deep-research, web-search-stack]
---

# Research Draft Verification

Verify an AI/LLM-generated research draft (STORM article, deep-research report, comparison
writeup) against **live ground truth** and emit a `VERIFIED-<topic>.md` artifact. Used
heavily by multi-topic verification harnesses where one subagent verifies each topic draft.

## Core Rules (hard)

1. **Never invent.** Any fact you cannot confirm from a fetched source is marked
   `UNVERIFIED` — never filled in from memory or plausible guessing.
2. **Dead/sunset entities are disqualified — always.** A dead tool never appears in the
   ranked table, not even as "rank —". It goes in a separate `Disqualified` section with
   evidence and its successor (if any).
3. **Official vendor pricing pages only.** Blog prices, review-site prices, or
   memory-prices are NOT ground truth. Fetch the vendor's own pricing page.
4. **Evidence before claims.** Every row in the verified table carries a `Source` column
   (the vendor URL you actually fetched).

## Workflow

1. **Read the draft fully** (read_file, paginate if >100KB). Do not skim.
2. **Extract every ranked/recommended entity** — the ranked table, comparison matrix, and
   any tool named as a recommendation. List them.
3. **For each entity, verify:**
   - **Alive/dead**: fetch the vendor domain. `ERR_NAME_NOT_RESOLVED` / DNS failure =
     dead. 404 on a subpage is NOT death — check the root domain and other URLs first.
   - **Current pricing** from the official pricing page (USD, per-user/month, billing
     cadence). Note free tier existence and its limits.
   - **Key feature claims** cross-checked (solo-friendliness, free-tier caps, platform).
   - **Category correctness**: is the entity even the right kind of thing? STORM drafts
     hallucinate category membership (e.g., an outdoor-gear brand or a state 529 plan
     listed as "project management tools").
4. **Classify each entity:**
   - Alive + on-topic → ranked row.
   - Alive but wrong category → Disqualified (not dead — wrong category).
   - Dead/sunset → Disqualified with evidence + successor name + successor price.
   - Unverifiable (pricing page 404s, product reorganized, no page reachable) → keep the
     row but mark the specific field `UNVERIFIED`; never invent a price.
5. **Write the VERIFIED artifact** as markdown (see Format).
6. **Confirm the file exists on disk** (ls or the write result) BEFORE reporting success.

## Artifact Format

```markdown
# VERIFIED: <Title>
Verification Date: YYYY-MM-DD
Source: <path to storm draft>
Ground Truth Method: official vendor pages fetched via browser

## Verified Ranked Table
| Rank | Tool | Price (USD) | Key Features | Free Tier | Availability | Source |
|------|------|-------------|--------------|-----------|--------------|--------|
| 1 | Tool | $0 / $X/user/mo | ... | Free: ... | ✅ Alive | vendor.com/pricing |

## Disqualified
### ❌ ToolName
- Reason: dead/sunset OR not-the-right-category
- Evidence: <what you actually observed, e.g. DNS error, URL>
- Successor: <name + price> or N/A

## Draft Quality Scorecard
| Dimension | Raw Draft | Verified Result | Notes |
... (pricing accuracy, free tier, alive/dead, classification, relevance, ranking)

Overall: Raw Draft N/10 — Verified N/10
```

## Tool-Fallback Pattern

- Search scripts/APIs may be absent or rate-limited. **Direct browser navigation to
  known official URLs is the most reliable path**: `https://<vendor>.com/pricing`.
- If one fetch tool errors (MCP unreachable, stealth fetch failing), switch tools
  (browser_navigate ↔ scrapling) — do NOT retry the same failing call in a loop.
- Batch independent fetches in parallel (multiple browser_navigate calls per turn).

## Verifying a Consumer-AI Chat Summary

An assistant-chat research dump (AI Mode answer, "deep research" reply) has a different
failure shape from a STORM draft: the prose is confident, the links look real, and the
numbers are invented. Same contract — every URL and every figure is a claim.

1. **Link-check every URL before repeating it, in a batch.** A dump invents domains and
   misnames repos (`vendor.io`/`vendor.ai` returning 502 while the real site is `vendor.dev`;
   a GitHub repo name that 404s because the real one carries a suffix).
2. **Check the exact host as written, not a pattern-matched path.** One product line can be
   published on two tenants of the same platform (public `x.skilljar.com` vs partner
   `x-partners.skilljar.com`) where the advanced SKU 404s on the public host — that split is
   evidence about access gating, not a broken link.
3. **Fetch the primary artifact instead of paraphrasing the summary** — vendor exam guides,
   spec PDFs, and policy PDFs are usually public even behind a login-walled catalogue.
4. **Deliver a claim → evidence → verdict table, plus what stays unverified and the single
   action that would settle it.** Keep unverifiable vendor claims in the artifact, marked
   unofficial, rather than deleting them.

Full checklist with the exact commands: `references/ai-chat-summary-verification.md`.

## Pitfalls (learned the hard way)

- **STORM drafts are often garbage.** A draft titled "best PM tools for solo founders"
  listed an outdoor-gear brand, an education platform, a peer-lending app, a state 529
  plan, and gaming sites — and ZERO actual PM tools. Trust nothing; re-verify category
  membership for every entity.
- **A pricing-page 404 is not necessarily tool death.** Microsoft reorganized its 365
  site and ALL Project pricing URLs 404'd while the product still exists. Check root
  domain, Learn docs, and resellers; if still nothing, mark the price `UNVERIFIED`
  rather than claiming death or inventing numbers.
- **DNS failure is strong death evidence** (`net::ERR_NAME_NOT_RESOLVED` on the root
  domain). Report the exact error as evidence.
- **A login wall is NOT proof of life.** `mem.ai` returns HTTP 200 with a login wall
  but no public marketing, pricing, or product pages. A login-wall-only domain means the
  consumer-facing product is likely sunsetted or restructured. Treat it like a 404 for
  verification purposes — mark UNVERIFIABLE, not alive.
- **Always check both `getmem.ai` and `mem.ai` variants.** Products often redirect or
  have multiple domains. If one variant is dead and the other is login-wall-only with no
  public content, disqualify.
- **Annual vs monthly pricing is a major error source.** Otter.ai annual Pro shows
  $6.67/mo but monthly is $13.59/mo — nearly 2× different. Always note billing cycle
  explicitly (e.g., "Pro Annual: $6.67/mo ($79.99/yr)" vs "Pro Monthly: $13.59").
  Drafts often report the monthly equivalent of annual prices or vice versa.
- **Dual display pricing (annual toggle) is common.** Fireflies.ai shows annual price
  with a toggle to monthly, which displays a higher number. Fetch the page in annual
  mode (default) and note which. Drafts may report either but label it as "the price."
- **Drafts omit free tiers entirely** — always fetch and record the free-tier limits
  (seats, boards, storage, issue caps); solo-founder rankings hinge on them.
- **Don't rank an alive-but-wrong-category entity** to pad the table. Disqualify it with
  "not the right kind of tool" as the reason.
- **Microsoft Project class note**: legitimate PM tool but no free tier and enterprise
  complexity → disqualified for "solo founders" ranking even though alive.
- **Wayback Machine is a fallback for dead vendor pages** — but only for historical
  context. Do not use archived pricing as current truth. If a pricing page is 404 and
  Wayback has no recent capture (post-2024), mark the price UNVERIFIED.
- **Cookie banners and JS overlays can obscure pricing content.** If initial page capture
  shows no price values, try: (a) dismissing cookie banners, (b) scrolling, (c) checking
  the FAQ section (often below the main pricing table), or (d) switching billing cycle
  tabs (annual/monthly).
- **A comparison draft can assert facts about YOUR machine (installed tool versions,
  a config parse error at a path, "tool X is not installed"). Web search cannot verify
  these — run the local check yourself and never trust a pasted claim about local
  state.** Typical checks: `tool --version`, `command -v tool`, and a YAML parse validate
  with the project venv python (system python3 often lacks `yaml`). These are the
  cheapest and most often-wrong assertions to re-test. Do this BEFORE judging.
- **A vendor self-published benchmark is directional, not load-bearing.** The only
  same-model GAIA comparison (Atomic vs Hermes) came from Atomic's own promo page.
  Note the source and treat it as directional, not the verdict.
- **Prefer benchmarks scored by hidden tests over LLM-as-judge over a single-number
  vendor leaderboard.** With small task counts (<~100), a success-rate gap is not
  statistically significant — say so rather than declaring a winner.
- **In a ranked comparison matrix, confirm every entity is the same KIND of tool
  before trusting relative scores.** Scoring a non-parallel entity on a capability
  metric it doesn't have is apples-to-oranges. E.g. an orchestration layer that
  drives other coding agents does not write code itself, so putting it in a "coding
  quality" column is a category error even though the tool is alive and useful.

## References

- `references/pm-tools-2026-case.md` — worked example: verified table, disqualifications
  (including a dead domain), scorecard, and the exact prices found for Trello, Notion,
  Linear, Todoist, ClickUp, Asana, Basecamp on 2026-08-05.
- `references/ai-note-apps-2026-case.md` — AI note-taking apps verification:
  Mem disqualification (getmem.ai 404 + mem.ai login wall), Otter.ai/Fireflies.ai/Notion
  price corrections, AudioPen free-tier correction. Shows login-wall = not proof of life.
- `references/agent-harness-benchmarks-2026.md` — knowledge bank for verifying a
  comparison of AI coding agents/harnesses (Atomic, Hermes, Codex, Conductor): the
  tool-category taxonomy, which benchmarks actually exist (Atomic-vs-Hermes GAIA,
  HarnessBench, Codex ARC-AGI harness effect), and the verification rules that emerged.
- `references/ai-chat-summary-verification.md` — verifying a consumer-AI chat research dump:
  batch link-checking, host/tenant checks, pulling artifacts out of gated catalogues,
  bot-wall vs dead, and the claim/evidence/verdict artifact shape.
