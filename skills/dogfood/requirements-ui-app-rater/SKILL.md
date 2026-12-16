---
name: requirements-ui-app-rater
description: Use when rating, judging, or auditing an app/prototype/take-home against requirements, UI/UX, and evaluation criteria. Runs evidence-backed requirement extraction, local + hosted app testing, repo quality checks, Gauntlet/reference-app comparison, and web research before producing a scored report with nice-to-haves and missing-info notes.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [app-review, requirements, ui-ux, take-home, gauntlet, rubric, qa, scoring]
    related_skills: [dogfood, gstack-qa-only, gstack-design-review, ocr-and-documents]
---

# Requirements + UI App Rater

## Overview

Use this skill to judge an app the way a serious reviewer would: requirements first, working product second, UI taste third, code/deployment evidence fourth. Do not cheerlead. Do not rate from README vibes. Build a requirements matrix, test the live/local app, compare against relevant reference apps, and return a defensible score.

This is especially for Gauntlet/take-home style apps where the evaluator asks for a working deployed prototype, source repo, README, core user flow, good UX, and explicit trade-offs.

## When to Use

Trigger on prompts like:

- "rate this app"
- "judge against requirements"
- "score the UI"
- "does this satisfy the take-home?"
- "evaluate by the rubric"
- "compare local vs hosted"
- "is this Gauntlet-ready?"
- "what requirements are missing?"
- "make a scorecard"

Do not use this for implementation planning alone. Use it after or during QA when there is an app/repo/doc/URL to inspect.

## Required Inputs

Try to gather these without asking unless impossible:

1. Requirement source
   - DOCX/PDF/Markdown/spec/assignment/take-home brief.
   - Extract literal must-haves, nice-to-haves, non-goals, and evaluation criteria.

2. App surface
   - Local repo path, hosted URL, or both.
   - If hosted URL is not given, search README/docs/deploy files/manager hosting maps before asking.

3. Reviewer lens
   - If unspecified, default to the assignment evaluator/user persona, not Max or the builder.

4. Reference set
   - Local Projects apps, Gauntlet docs/apps, hosted apps, and current web competitors/patterns when relevant.
   - Use references as calibration, not as extra requirements unless the brief says so.

## Source Discovery Order

### 1. Requirement extraction

Read the requirement file first. For DOCX, use `python-docx`; for PDF, use PDF/OCR tooling; for Markdown, read directly.

Build this matrix before testing:

```text
ID | Requirement quote | Type: must/nice/eval/non-goal | Evidence needed | Weight | Status
```

Rules:

- Requirements stated as deliverables are must-haves.
- Stakeholder pain points become product requirements if repeated or tied to adoption.
- Phrases like "would be huge", "amazing", "if feasible", "out of scope", "potentially future" are nice-to-haves unless the deliverables section makes them mandatory.
- Evaluation criteria become scoring dimensions even if they are not features.
- Never promote a nice-to-have into a blocker without saying why.

### 2. Local repo inspection

Inspect:

- README and setup/run docs.
- package/build/test files.
- docs/requirements, tasks, presearch, decisions, architecture notes.
- screenshots/fixtures/sample data.
- deploy config and environment assumptions.
- tests and CI config.

Run a cross-surface consistency check before scoring:

- README vs docs vs UI copy vs API schemas vs OpenAPI must describe the same supported scope.
- If code/tests support a feature that docs say is unsupported, mark docs/API as a blocker for submission cleanliness.
- If runtime schema differs from OpenAPI examples, mark integration readiness down even when the browser works.
- Check domain wording by mode/profile; e.g. wine/beer paths must not show spirits-only refs or summary text.
- Check git hygiene: unrelated modified files, deleted docs, large generated assets, DOCX/source artifacts, and untracked folders need an explicit commit/exclude decision.
- Check maintainability against repo guidance; files over the stated LOC ceiling are a code-cleanliness issue even if tests pass.

Run the smallest meaningful gates available:

```bash
npm run test
npm run lint
npm run build
```

Adjust for stack. If gates are slow or broken, record exact command/output and continue with UI testing if possible.

### 3. Hosted app discovery

If a deployed URL is required but not provided, search in this order:

- README/docs for `http`, `vercel`, `netlify`, `pages`, `coolify`, `fly`, `render`, custom domains.
- `.env.example`, deploy files, package metadata, GitHub repo settings if available.
- Manager hosting maps under `/Users/maxpetrusenko/Desktop/Projects/manager`.
- Coolify/Vercel/Cloudflare listings only when credentials/tools are already configured and the task warrants it.

Grade the delivered product by hosted behavior when a deployed URL is a requirement. Local success can explain issues but cannot replace a broken hosted deliverable.

### 4. Gauntlet and local app calibration

For Gauntlet/take-home work, scan local context for patterns and standards:

- `/Users/maxpetrusenko/Desktop/Projects/max/living-knowledgebase/**/gauntlet*.md`
- `/Users/maxpetrusenko/Desktop/Projects/mvp-1-collab-board/**/requirements-gauntlet*.test.*`
- nearby completed apps under `/Users/maxpetrusenko/Desktop/Projects` with similar stack/domain
- manager/mission-control notes when the project is deployed or part of Max's app fleet

Use this lane to calibrate quality bar:

- Is there an obvious demo path in under 60 seconds?
- Does the app feel like a finished prototype or a pile of components?
- Are tests/docs/deploy credible enough for a take-home reviewer?
- Is there one memorable product decision, not just checkbox compliance?

Do not dump private Gauntlet notes into the final report. Summarize patterns and cite local paths only when useful for Max.

### 5. Web research and external standards

For non-trivial UI/product ratings, do current web research unless the user says local-only.

Use official/current sources first:

- domain official docs / assignment organization docs
- competitor or comparable product flows
- Chrome Lighthouse / web.dev performance/accessibility guidance
- WCAG 2.2 for accessibility issues
- Nielsen Norman usability heuristics for interaction critique

Web research is for missing context and calibration. It must not drown the report.

## Live App Testing Protocol

Always test the actual UI when possible.

1. Open the hosted URL or run the local app.
2. Capture first impression:
   - What does the app do within 5 seconds?
   - Is the primary action obvious above the fold?
   - Does the terminology match the requirement/user domain?
3. Execute the happy path with realistic sample data from the requirement doc.
4. Execute at least 3 unhappy/edge paths:
   - missing/invalid input
   - slow/loading state
   - bad file/network/API response
   - mobile or narrow viewport
   - empty state
5. Inspect console/network errors.
6. Verify output correctness against requirement examples.
7. Measure/reveal result panels after actions: evidence/checks must be reachable, not clipped by fixed heights or hidden overflow.
8. Test at least one narrow/mobile viewport and one desktop viewport when UI is part of the score.
9. If the app has AI/model behavior, separate extractor/model uncertainty from deterministic app logic.

Evidence to collect:

- URL/local command used
- screenshot paths if captured
- console errors
- exact user steps
- test/build command results
- file paths for code/docs evidence

## Default 100-Point Rubric

Use the assignment's rubric when present. Otherwise default to this:

| Dimension | Points | What earns the points |
| --- | ---: | --- |
| Requirements coverage | 35 | Must-haves implemented, nice-to-haves correctly scoped, no invented scope, requirement examples work |
| UI/UX + reviewer workflow | 20 | Obvious main path, low cognitive load, accessible/responsive, useful states/errors, no duplicate chrome or generic AI filler |
| Functional correctness + reliability | 15 | Happy path works, edge cases handled, no crashes/console noise, speed acceptable, degraded/fallback behavior sane |
| Engineering quality | 15 | Clean architecture, tests, validation, security basics, README/setup, maintainable code, sensible dependencies |
| Deployment/delivery | 10 | Hosted URL works, env documented, production build healthy, demo data included, no secrets/log leaks |
| Creative problem-solving / product judgment | 5 | Memorable product decision, thoughtful trade-offs, smart simplification, domain-specific nuance |

### Caps and blockers

Apply caps after scoring:

- App does not load at all: max 45.
- No working core flow: max 60.
- Core flow works only locally while deployed URL is required and broken: max 70.
- No deployed URL when deliverable explicitly requires one: max 80.
- Missing source repo/README when deliverable requires it: max 75.
- Major security leak or exposed secret: max 60, lower if exploitable.
- AI hallucination presented as authoritative compliance/medical/legal/financial judgment: max 70, lower if dangerous.
- UI hides the primary task or requires explanation to use: max 80 even if backend works.
- No requirement source available: max 70 unless user explicitly asked for heuristic-only review.

### Verdict bands

- 90-100: Strong / ship / submit. Minor polish only.
- 80-89: Good. Likely acceptable; fix listed gaps if time allows.
- 70-79: Plausible but risky. Core is there, but reviewer will notice issues.
- 60-69: Weak prototype. Needs focused fixes before submission.
- 45-59: Demo-fragile. Significant missing core or reliability.
- <45: Not ready. Broken or mis-scoped.

## UI Judgment Rules

Good UI for requirements-driven apps:

- Starts with the user's job, not a generic marketing hero.
- Shows the primary action without hunting.
- Uses domain language from the brief.
- Makes system state visible: loading, partial success, failure, empty, done.
- Shows evidence, not just scores.
- Keeps human judgment controls explicit where the domain needs review/approval.
- Works on laptop and narrow/mobile widths unless the brief says desktop-only.
- Avoids fake dashboards with made-up metrics.
- Avoids generic AI sparkle/chrome that does not help the workflow.
- Avoids duplicate navigation/header/sidebar patterns that steal attention.
- Max taste default: no dark-mode-first styling unless the project/domain explicitly calls for it.

## Report Format

Return a compact but complete report:

```text
Rating: <score>/100 — <verdict>
One-line judgment: <plain English>

Scorecard
- Requirements: x/35 — evidence summary
- UI/UX: x/20 — evidence summary
- Correctness/reliability: x/15 — evidence summary
- Engineering: x/15 — evidence summary
- Deployment: x/10 — evidence summary
- Product judgment: x/5 — evidence summary

Requirement matrix
| ID | Requirement | Type | Status | Evidence | Fix |

Nice-to-haves
| Item | Present? | Value | Recommendation |

UI findings
- P0: ...
- P1: ...
- P2: ...

Test evidence
- URL/local command:
- Browser steps:
- Console/network:
- Tests/build:

Missing info / assumptions
- ...

Next fixes, in order
1. ...
2. ...
3. ...
```

Keep the final rating blunt. Do not bury blockers under praise.

## Common Pitfalls

1. Rating from docs only. The evaluator will use the app. You must too.
2. Treating nice-to-haves as must-haves. That makes the rating noisy and unfair.
3. Ignoring the deployed URL. Take-homes are judged from the submitted artifact, not local optimism.
4. Overweighting backend/code when the assignment explicitly values UX and error handling.
5. Overweighting flashy UI when the core requirement example fails.
6. Calling AI output "correct" without deterministic/evidence checks.
7. Missing console errors because the page looked okay visually.
8. Letting generic Lighthouse scores replace product judgment. Lighthouse is evidence, not the rubric.
9. Reporting every tiny UI nit instead of the fixes that move the score.
10. Leaking private hosted app inventory or Gauntlet notes in a public-facing report.

## Verification Checklist

Before finalizing a rating:

- [ ] Requirement source read and matrix created.
- [ ] Must-haves, nice-to-haves, non-goals, and evaluation criteria separated.
- [ ] Local repo inspected when available.
- [ ] Hosted URL tested when required/available.
- [ ] Main happy path executed with realistic sample data.
- [ ] At least 3 edge/error states checked or explicitly blocked.
- [ ] Console/network checked.
- [ ] Post-action panels measured/revealed; no important evidence is hidden by clipping or internal scroll traps.
- [ ] README/docs/API/OpenAPI/UI copy checked for contradictions against code/tests.
- [ ] Domain/profile wording checked for stale copied text across modes.
- [ ] Repo hygiene checked for unrelated changes, large generated artifacts, and untracked submission files.
- [ ] Build/test/lint gates run or documented as skipped with reason.
- [ ] Web/reference research done for non-trivial product/UI judgments.
- [ ] Caps/blockers applied after raw scoring.
- [ ] Final report includes evidence, not vibes.
