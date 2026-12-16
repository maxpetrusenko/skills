# clawdbot article as a structural template (SUPERSEDED status note added 2026-09-04)

`articles/clawdbot-first-ai-agent-that-works/` scored 11/10 in the medium-automation pipeline's internal rubric, but it only earned 535 real Medium views — mid-tier, not a proven top performer. It is about our own tooling (an AI agent product), the exact topic class flagged as a low-view default in "Universal-Stakes Source Selection" in SKILL.md; it worked because of the first-person-experiment frame carrying real personal risk (shell access to Max's own Mac), not because insider-tooling topics generally work. **Item 3 below ("Direct Answer block") is DEAD — SKILL.md's Story-First Drafting Contract now bans "Direct answer:" opener blocks in all lanes.** Use this file for the named-entities/counter-intuitive-reframe/decision-matrix techniques only; do not add a Direct Answer block, and see `references/top-performers-as-templates.md` for the actual highest-view articles (7.4K, 5.6K, 3.3K, 3.2K) before treating this as "the gold template."

Annotated breakdown of what made it work — use as one structural reference among several, not the default template.

## File layout

```
articles/clawdbot-first-ai-agent-that-works/
  article.md          # v3 final, the canonical version
  article-v1.md       # 8.4/10 — strong concept, missing personal story
  article-v2.md       # 10.2/10 — added first-person, more formatting
  article-v3.md       # 11/10 — sharpened insights, "Agency is binary" framing
  article-v4.md       # intermediate
  evidence.json       # 7 entries
  overview.md         # YAML frontmatter + iteration history
  img-hero.png        # generated hero
```

## What clawdbot article.md does right

1. **Opening uses H1 + image + first-person action** — "Three weeks ago, I installed Clawdbot... and gave it shell-level access to my MacBook." First-person experiment frame is the hook.
2. **Direct quote from primary source** — Documentation warning: *"Running an AI agent with shell access on your machine is… spicy. There is no perfectly secure setup."* Sets credibility fast.
3. **Direct Answer block** — 2-sentence snippet-ready paragraph right after first H2. This is what LLMs cite.
4. **Named entities throughout** — Peter Steinberger, PSPDFKit, 9,000+ GitHub stars, $400-500 Mac Mini, 9:47 AM, specific threat model quotes. No "experts say."
5. **Code/config blocks** — YAML permission config example, log output example. Makes the abstract concrete.
6. **Bold key insights** — **"AI that tells you things is software. AI that does things for you is labor."** Sentences designed for share/screenshot.
7. **Counter-intuitive reframings** — "Agency is binary", "The limitation wasn't intelligence. The limitation was access." Punchy reframe beats exposition.
8. **Old Way vs New Way tables** — implicit comparison without naming it.
9. **Decision matrix + 4-step checklist** at the end. Actionable CTA without feeling like a sales pitch.
10. **Disclaimer optional** — only for financial/medical/legal domains.

## What it explicitly validates (from overview.md)

- Non-obvious opening (dramatic confession)
- 6+ concrete specifics (9K stars, 9:47 AM, $400-500 Mac Mini, Peter Steinberger, etc.)
- Counter-intuitive angle ("Agency is binary")
- Personal vulnerability (first-person experiment throughout)
- 2+ "Aha!" moments ("Trust not tech", "Agency is binary")
- Specific actionable CTA (decision matrix + 4-step checklist)
- Zero AI tells (natural voice, sentence variance)
- 3-persona share test (Expert, Newbie, Skeptic all pass)
- Exceptional formatting (32+ bold, 12 H2s, 4 tables)

## What my hermes-analyst-10x-better article adopted

- First-person frame: "I had the same reaction as most of them: skepticism"
- Direct Quote from source: 0xJeff's tweet preview verbatim
- Direct Answer block right after first H2
- 6-feature comparison table
- 3 deep-dive sections (nested orchestrator, async sub-agent, agent profiles)
- Counter-intuitive reframe: "The 10x is structural, not benchmark-based"
- Honest gaps section (3 things source didn't address)
- Bold key takeaways
- Specific named entities (v0.16.0, depth-2 cap, 9 image models, 10 TTS providers)
- Actionable CTA at end (install + docs + GitHub)

## Iteration pattern from clawdbot

The 4-version history shows the pipeline in action:

| v | Score | What changed |
|---|-------|--------------|
| v1 | 8.4/10 | Strong concept, missing personal story |
| v2 | 10.2/10 | Added first-person experiment, more formatting |
| v3 | 11/10 | Sharpened insights, "Agency is binary" framing, decision matrix |

Each iteration is saved separately — `article-v1.md`, `article-v2.md`, etc. — so you can diff between versions and learn what added value. **Do not delete intermediate versions** until article is published. The audit trail matters.

## Reuse this template for

- Any AI tool launch recap (replaces clawdbot use case → hermes)
- Any "I installed X and here's what happened" first-person experiment
- Any product release with multiple named features (table format works)
- Any tutorial where the reader needs a code/config example