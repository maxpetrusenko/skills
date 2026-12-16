# HTML Effectiveness Patterns for Agent Design Artifacts

Source: https://thariqs.github.io/html-effectiveness/
Captured from session work on 2026-05-10.

Use this as a compact reference when Max asks for presearch, design flows, SVGs, implementation plans, component review, or dense handoff artifacts.

## Core lesson

Use self-contained HTML instead of a markdown wall when the work is spatial, comparative, interactive, visual, or intended to round-trip back into the agent.

HTML is not just prettier prose. It enables:

- side-by-side option comparison
- token swatches and component contact sheets
- inline SVG diagrams and flowcharts
- timelines, state machines, route maps, and dependency graphs
- clickable prototypes, animation sandboxes, and live controls
- copy/export panels for markdown, JSON, prompts, diffs, or task lists

## High-value artifact classes

1. Exploration and planning
   - Three code/design approaches side by side.
   - Visual design directions rendered live.
   - Implementation plans with timeline, data-flow diagram, inline mockups, risky code, and risk table.

2. Design
   - Living design system: colors, type, spacing, radius, shadows as copyable swatches.
   - Component variants: every size/state/intent in one contact sheet.

3. Prototyping
   - Animation sandbox with duration/easing controls.
   - Clickable flow with enough fidelity to feel the interaction.

4. Diagrams and SVGs
   - Inline SVG figure sheet: tweak/copy figures one by one.
   - Annotated flowchart: click steps to reveal commands, timings, failure paths.

5. Research and learning
   - TL;DR box, collapsible request-path steps, tabbed snippets, FAQ, glossary.
   - Interactive concept model when the topic benefits from manipulation.

6. Reports and editors
   - Weekly status / incident timeline with charts and follow-up checklist.
   - Throwaway editor with export button, e.g. triage board, feature flag editor, prompt tuner.

## Default presearch/design-flow shape

For Max, create `docs/presearch-<topic>-flow.html` or equivalent with:

- above-fold verdict: recommended wedge, biggest risk, next decision
- actual product loop, including operator/payment/notification/escalation paths when relevant
- inline SVG or CSS architecture/state/data-flow diagram
- option board for unsettled design direction
- component/screen contact sheet when UI is involved
- implementation sequence timeline
- risk table
- copy/export handoff panel

Keep markdown as a pointer/index only unless explicitly requested.

## Wiki continuity

If this pattern is used in a durable way, update the LLM Wiki pages:

- `[[html-effectiveness-demo-gallery-2026-05-10]]`
- `[[presearch-design-flow-artifacts]]`
- `[[visual-explanation-artifacts]]`
