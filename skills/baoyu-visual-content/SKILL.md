---
name: baoyu-visual-content
description: "Use when creating Baoyu-style article illustrations, educational comics, knowledge comics, or infographics with consistent Chinese/English visual storytelling, style presets, palettes, panels, and prompt construction."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [baoyu, illustration, comic, infographic, visual-storytelling, prompt-design]
    related_skills: [image-generation, sketch, popular-web-designs]
---

# Baoyu Visual Content

## Overview

This umbrella replaces the narrow `baoyu-article-illustrator`, `baoyu-comic`, and `baoyu-infographic` skills. Those packages had large reference banks and were archived unchanged rather than flattened. Use this skill as the class-level entry point for the whole Baoyu visual-content family.

The common job is not “make one image”; it is to translate an idea, article, biography, tutorial, or dataset into a coherent visual artifact with an explicit content structure, style system, and prompt plan.

## When to Use

- Article hero/editorial illustrations with a consistent style palette.
- Knowledge comics, biography comics, tutorial comics, or educational panels.
- Infographics, structured explainers, comparison charts, timelines, maps, or frameworks.
- Chinese knowledge-content workflows where text density, hierarchy, and visual metaphor matter.
- Any prompt that mentions Baoyu, 知识漫画, 信息图, article illustration, storyboard, panels, or visual explainer.

Do not use for generic one-off mockups where `sketch` or `claude-design` is more appropriate; do not use for raw photo-real image generation without a structured educational/editorial goal.

## Shared Workflow

1. **Classify the artifact.** Choose article illustration, comic, or infographic. If the user asks for “a visual,” infer from the source content: narrative sequence → comic; data/comparison/framework → infographic; single thesis/mood → article illustration.
2. **Extract the message.** Write the one-sentence claim the visual should teach or make memorable.
3. **Choose structure before style.** For comics: panels, character roles, beats. For infographics: layout pattern, sections, hierarchy. For illustrations: metaphor, foreground/background, caption use.
4. **Select a stable style.** Pick style preset, palette, line/shape language, typography density, and cultural tone; keep it consistent across panels/variants.
5. **Construct prompts in layers.** Content → composition → style → constraints → negative constraints. Avoid mixing too many styles in one prompt.
6. **Generate/check/iterate.** Verify legibility, hierarchy, cultural fit, and whether the image teaches the intended idea.

## Article Illustrations

Use for a single visual that accompanies an article or essay. Emphasize metaphor and editorial clarity.

Prompt ingredients:

- Subject and thesis.
- Visual metaphor (e.g., “knowledge graph as a garden”, “LLM context as a crowded desk”).
- Composition: hero object, supporting elements, background complexity.
- Style preset: editorial, flat doodle, magazine, semi-technical diagram, etc.
- Palette and text policy.

Avoid: literal screenshots, too much embedded text, or style mashups that fight the article voice.

## Comics / 知识漫画

Use for multi-panel explanations, biographies, tutorials, or conceptual walkthroughs.

Plan first:

- Audience and reading direction.
- Main character(s) or narrator/device.
- Panel count and each panel's teaching beat.
- Recurring visual motifs.
- Dialogue/caption budget.

Common panel shapes: setup → conflict/confusion → insight → example → takeaway. Keep character identity and palette stable across panels.

## Infographics / 信息图

Use for structured information: comparisons, timelines, process flows, maps, taxonomies, pros/cons, metrics, and frameworks.

Pick the layout before writing the image prompt:

- Timeline / roadmap.
- Matrix / quadrant.
- Radial system / hub-and-spoke.
- Layer cake / stack.
- Funnel / pipeline.
- Before-after comparison.
- Checklist / cards.

Prioritize legibility over ornament. If exact text matters, consider generating an editable HTML/SVG artifact instead of raster text.

## Prompt Skeleton

```text
Create a <artifact type> about <topic> for <audience>.
Core message: <one sentence>.
Structure: <panels/sections/layout>.
Composition: <foreground, background, hierarchy>.
Style: <preset>, <palette>, <line/texture>, <typography policy>.
Tone: <serious/playful/educational/etc.>.
Constraints: keep text minimal and legible, avoid clutter, maintain consistent characters/palette.
Negative constraints: no random labels, no photorealism unless requested, no unreadable dense text.
```

## Common Pitfalls

1. Starting with style presets before deciding the information structure.
2. Asking image models to render too much exact text. Use external layout tools for text-heavy artifacts.
3. Treating comics as a collage of unrelated panels instead of a paced teaching sequence.
4. Mixing multiple visual languages in one prompt.
5. Forgetting that the archived source packages contain deeper style/palette/reference banks if a specialist pass is needed.

## Verification Checklist

- [ ] Artifact class chosen: article illustration, comic, or infographic.
- [ ] Core message is explicit.
- [ ] Structure/layout exists before style prompts.
- [ ] Style/palette are consistent.
- [ ] Text density is feasible for the medium.
- [ ] Final output teaches the intended idea, not just decorates it.
