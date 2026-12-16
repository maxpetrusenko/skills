# Shared brief — <playbook name> applied to <property A> + <property B>

<!--
Fill this ONCE per fan-out, save it beside the captured source, and point every workstream
agent at it (in the goal AND the context). It exists so no agent needs sibling context and
no two agents can decide the same question differently. Keep it factual: live inventories
and real constraints only, nothing aspirational.
-->

## Source playbook

- Captured verbatim: `<path>/article.txt` (fetched <date> from <url>).
- Vendor result-claims in the source are NOT evidence — no client, URL, baseline or
  attribution method. Use them only as the shape of the claim; never repeat them as proof.

## Properties in scope

### A. <name> — `<https://live-domain>`
- Build/deploy: <static generator + host, or framework + host>. Repo tree: <path>.
- Live URL inventory saved to `<file>.txt` (N URLs, fetched <date>). Notable clusters: <...>.
- Guardrails — HARD, these override any tactic in the playbook:
  - <no personal identity / no prices / no fabricated reviews, ratings, credentials, listings>
  - <never publish a self-ranked "best X in city" page; no city×stage page matrix>
  - <the property's own tone/boundary rules, stated as rules not vibes>
- How a page actually ships here: <the surfaces that must move together + the CI gate>.

### B. <name> — `<https://live-domain>` (same shape as A)

## Known constraint for this run

<e.g. repo trees under ~/Desktop are unreadable from this session's shell: ground plans on
live HTTP + the layout documented above, mark repo-path edits "verify path when Desktop
access is restored", and test the access once rather than assuming.>

## Deliverable contract — every workstream, no exceptions

1. **Principle decoded, grounded.** What it means in current practice, cited (2-5 sources with
   URLs and dates). Separate measured practice from vendor claim. If it is weak or overrated
   for these properties, say so and why — a verdict is part of the deliverable, but NEVER
   instead of the applied plan.
2. **Per-property applied plan.** Titles, slugs, H2/H3 outline, the exact sentences/blocks to
   add or rewrite, JSON-LD implications, internal links, the real repo target, effort (S/M/L),
   and the guardrail check per item. Where the tactic fights a guardrail, the guardrail wins —
   write the compliant version of the win, not the tactic.
3. **Do-not-do list** for this principle on these properties.
4. **Honest measurement.** What would show it worked: GSC generative-AI impressions limits
   (no query dimension), Bing AI Performance, AI-referrer segmentation, and the exact prompts
   to probe ChatGPT/Claude/Gemini/Perplexity. Never invent an "AI revenue" number.
5. **Sources.** Numbered URLs actually fetched, with dates.

## Workstream numbering (fix the filenames up front)

- 01 <slug> … 0N <slug> → `plans/<NN>-<slug>.md`
