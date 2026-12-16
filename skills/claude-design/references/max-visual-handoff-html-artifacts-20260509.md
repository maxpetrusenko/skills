# Max visual handoff HTML artifacts (2026-05-09)

## Source signal

Max pointed to Thariq/@trq212's X post: `https://x.com/trq212/status/2052809885763747935` and asked Hermes to use that pattern for explanations.

Core lesson from the post:
- Markdown walls are low-read-rate for agent output beyond ~100 lines.
- HTML artifacts are higher-density: layout, tables, SVG, color, diagrams, interactions, code snippets, images, sliders, and export/copy buttons.
- HTML handoffs are easier to share by URL and easier to attach to tickets/wiki pages.
- Best uses: implementation plans, research reports, PR/code review explainers, design explorations, ticket triage, incident/status reports, and custom editing interfaces.

## Max-specific operating rule

For Max-facing completed work or non-trivial findings:
1. Finish and verify the work first.
2. If the explanation would become a long text block, create a dense self-contained HTML artifact instead.
3. Put it somewhere durable/shareable when useful: project docs, wiki, ticket artifact folder, Google Drive knowledgebase, or temporary hosted URL.
4. Final reply should be tiny: verdict + artifact path/URL + caveat.

## Artifact trigger

Create an HTML artifact when the handoff includes any of:
- more than five meaningful bullets
- tradeoffs/options
- architecture/workflow/data flow
- research with sources/confidence
- code review/diff explanation
- completed-work proof, verification, paths, and next actions

Do not create one for trivial status, one-line answers, or raw command output.

## Proven example from session

Created artifact:
`/Users/maxpetrusenko/Google Drive/My Drive/knowledgebase/artifacts/html-artifacts-for-agent-explanations.html`

Wiki notes created:
- `/Users/maxpetrusenko/Desktop/Projects/max/living-knowledgebase/wiki/sources/html-artifacts-for-agent-explanations-2026-05-09.md`
- `/Users/maxpetrusenko/Desktop/Projects/max/living-knowledgebase/wiki/concepts/visual-explanation-artifacts.md`

Verification used:
- HTML parser feed succeeded.
- Opened file URL in browser.
- Browser console had no JS errors.

## Prompt pattern

```text
Make a dense HTML artifact, not a markdown wall.
Use visual structure: cards, flow, matrix, proof strip.
End with copyable next action.
If work is complete: include file paths, verification, risk, and URL/ticket attachment target.
```
