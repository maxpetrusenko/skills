# Voice + style cheatsheet

The split Max enforces: CLI replies are telegraph, articles and commits are normal grammar. Burned one turn rediscovering this; never again.

## CLI replies (Telegram, terminal, agent chat)

- Drop filler. "burned X, fix in skill" not "I made a mistake here and I am going to fix it now in the skill"
- Noun-phrases ok. "claude engine dead 401, credit=0" not "the Claude subagent engine is currently returning 401 errors and we have 0 credits remaining"
- No greetings like "Great question" or "I'd be happy to help" — just answer
- No emojis
- No em dashes (`—`) — replace with `.` or rephrase as two sentences
- Bullets and tables are fine; full sentences not required
- "thinking out loud" reasoning in `<details>` blocks if helpful

## Article body (medium-automation/articles/<slug>/article.md)

- Normal grammar. Complete sentences. Contractions ok.
- **No em dashes (`—`) in article text.** This is a hard AGENTS.md rule that catches everyone once. Replace with `.` or comma or restructure as two sentences. The FRAMEWORK.md examples violate this and are wrong — follow AGENTS.md.
- No emojis in headings or body
- H1 = article title. Optional H2 subtitle. H2/H3 sections. `***` between major sections.
- Bold key takeaways, not whole sentences
- Tables for any comparison or structured data
- Numbered lists for steps; bullets for non-sequential items
- Blockquotes for direct quotes from sources
- Code blocks for config / commands / logs

## Overview.md frontmatter

YAML frontmatter top of file:
```yaml
---
title: "Article title"
source: text | x_article_recap | youtube_transcript | research
source_url: <canonical>
tags: [list]
rating: 11/10
seo_keyword: "primary keyword"
url_slug: "kebab-case-slug"
images: 0
published: false
mode: chat
workflow_phase_0_evidence: completed
...
iterations: 1
final_score: pending
---
```

## Evidence.json shape (recap)

```json
{
  "source": "Human-readable source description (e.g., 'Recap of 0xJeff X Article 2066882780286550016, grounded in Hermes Agent v0.16.0 docs')",
  "evidence": [
    {
      "type": "direct_quote|fact|statistic|capability|technical_detail|pattern",
      "content": "Verbatim quote or close paraphrase",
      "source": "Exact source — tweet ID, doc URL, release note path",
      "credibility": "Primary source | Verifiable metric | Established credibility"
    }
  ]
}
```

15+ entries typical. Every claim in article maps to ≥1 entry.

## Common mistakes

- Using "— em dash" anywhere in article body → caught by validate-before-publish.js
- Generic "experts say" / "studies show" without named entities → FRAMEWORK.md flags this as GEO failure
- Wall-of-prose with no tables / bullets → AEO/AEO scan fails
- Missing Direct Answer block right after H1 → LLM citation failure
- "Source URL: null" in overview.md → evidence.json should be the canonical source
- Skip rate-v6 step → article gets marked incomplete

## Hero image conventions

- `img-hero.png` is the generated hero
- Uploaded via `scripts/upload-to-imgur.js`, then inlined as `![Image](https://i.imgur.com/<hash>.png)` at top of article.md
- If image generation fails, use a placeholder URL and add to next-steps in overview.md — don't block the article