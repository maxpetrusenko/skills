---
name: web-design-prototyping
description: "Use when creating or iterating web/design artifacts: one-off HTML mockups, multi-variant sketches, Pretext text-layout demos, DESIGN.md design-token specs, or reusable design-system references."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [creative, web-design, html, prototype, mockup, design-system, pretext]
    related_skills: [claude-design, sketch, popular-web-designs, pretext, design-md]
---

# Web Design Prototyping

## Overview

Use this umbrella for the web-design artifact family: quick sketches, polished single-file HTML, Pretext text-geometry demos, DESIGN.md token specs, and reference-driven design-system mimicry. The prior narrow skills are archived unchanged because they include substantial templates/references that should not be flattened into one markdown file.

The shared class is: turn a design intent into an inspectable artifact with a clear design system, explicit constraints, and visual verification.

## When to Use

- The user asks for a mockup, landing page, prototype, comparison board, or one-off HTML artifact.
- The job is to explore 2-3 design variants before implementation.
- The artifact needs DESIGN.md tokens, color/type/spacing guidelines, or a portable design-system spec.
- The design should borrow patterns from recognizable systems such as Stripe, Linear, Vercel, Apple, Figma, etc.
- The work uses Pretext or text-as-geometry demos rather than ordinary DOM layout.

Do not use for production code changes after a design is already approved; use the relevant project/build skill. Do not use for image-only Baoyu/comic/infographic workflows; use `baoyu-visual-content`.

## Lanes

### One-off polished HTML lane

Use for high-quality self-contained artifacts: landing pages, decks, visual explainers, hero sections, and prototypes. Start from the audience, visual metaphor, layout, typography, palette, motion budget, and delivery surface. Verify in browser/screenshot rather than trusting generated HTML.

Former root: `claude-design`.

### Sketch / variant lane

Use when the user needs options. Produce 2-3 deliberately different directions, label the tradeoffs, and keep each variant light enough to compare. Do not over-invest before feedback.

Former root: `sketch`.

### Design-system reference lane

Use when the user asks for a specific style family or wants “like Stripe/Linear/Vercel/etc.” Choose a reference, extract reusable patterns, and adapt rather than cloning. Keep templates as inspiration, not cargo-cult CSS.

Former root: `popular-web-designs`.

### DESIGN.md token lane

Use when the output should be a durable design-token/design-spec document. Define tokens for color, type, spacing, radii, elevation, motion, components, and accessibility constraints; validate the file shape before handing off.

Former root: `design-md`.

### Pretext / text-geometry lane

Use when the artifact is a browser demo built around @chenglou/pretext, text flow around obstacles, kinetic typography, ASCII-like text geometry, or DOM-free layout experiments.

Former root: `pretext`.

## Common Workflow

1. Classify the lane and delivery surface: browser screenshot, HTML file, DESIGN.md, or comparison board.
2. Name the design system: audience, tone, density, color world, type scale, spacing rhythm, and motion budget.
3. Draft the smallest artifact that can be judged visually.
4. Open/render it and inspect actual layout, not just source.
5. Iterate based on visible issues: hierarchy, spacing, contrast, responsiveness, and content fit.
6. Save final artifact and report exact path/URL/screenshot.

## Common Pitfalls

1. Generating one generic glossy landing page when the user needed contrasting variants.
2. Using exact brand imitation instead of reference-driven adaptation.
3. Shipping HTML without opening it in a browser or checking mobile width.
4. Treating DESIGN.md as prose only; it should encode reusable tokens and component rules.
5. Using Pretext for ordinary layout when CSS would be simpler.

## Verification Checklist

- [ ] Lane selected and named.
- [ ] Design system constraints are explicit.
- [ ] Artifact rendered/validated in its target medium.
- [ ] Responsive/spacing/contrast issues checked.
- [ ] Output path, URL, or screenshot evidence reported.
