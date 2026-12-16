# Requirements Compliance Audit Reference

Use this when reviewing an app/repo against a take-home brief, RFP, PRD, or stakeholder notes — especially when the question is "does this pass all requirements?" rather than "is the code clean?"

## Workflow

1. Identify the authoritative requirements first.
   - Read README/docs in the target repo.
   - If Max's local project has a provided DOCX/PDF brief, extract it and treat stakeholder quotes as requirements too.
   - For DOCX, prefer Python `zipfile` + `word/document.xml` or `python-docx`; do not OCR a DOCX.

2. Clone/check out the submitted repo in a scratch directory.
   - Example: `rm -rf /tmp/review-repo && git clone --depth 1 <url> /tmp/review-repo`
   - Capture the checked commit: `git -C /tmp/review-repo rev-parse --short HEAD`.

3. Run automated checks before judging.
   - Backend: install deps in an isolated venv, run tests and lint (`pytest`, `ruff`, etc.).
   - Frontend: `npm ci`, unit tests, type/build.
   - If an accessibility suite exists, run it directly even if not in normal CI: `npx playwright test`.
   - Check GitHub Actions with `gh run list --repo OWNER/REPO --limit 5` when public.

4. Manually map implementation to requirements.
   - Search for core feature wiring, not just component existence. A component with tests but no import/render/call path in the app does not satisfy a UI requirement.
   - Search for forbidden states/terms and persistence/auth constraints where relevant.
   - Verify API endpoints and live deployment if a URL is claimed.

5. Smoke-test the deployed app when possible.
   - For image-upload AI apps, generate a tiny deterministic synthetic fixture with Pillow and POST directly to the live API.
   - Record HTTP status, elapsed seconds, summary fields, and obvious pass/fail outcomes.
   - Keep the fixture simple enough that a failure is attributable to the app, not an ambiguous image.

## Pitfalls

- Do not equate "tests pass" with "requirements pass." Stakeholder details often encode stricter behavior than unit tests.
- Do not let the submitted repo's own PRD override Max's/local authoritative requirements. If both exist, report two verdicts: against Max's target and against the repo's self-claimed PRD.
- Do not count dormant code as delivered. Verify it is reachable from the live UI or documented API path.
- For compliance apps, advisory wording matters: distinguish PASS/FLAG/LOW_CONFIDENCE from FAIL/deny/reject language, and flag UI copy that falsely implies official/government ownership.
- Accessibility failures can be requirement failures when the brief emphasizes non-technical or older users. Run Playwright/axe directly even if unit tests and builds pass.
- If a prompt has examples, grep for leakage language from the PRD ("expected", "correct", "application data") and then interpret carefully: examples may be useful, but expected-answer anchoring can violate blind-extraction intent.

## Dual-source requirement comparison

When auditing a public repo against Max's existing project requirements:

1. Read Max's local source of truth first (`docs/TASKS.md`, PRD/brief, presearch artifact, stakeholder notes). Extract the required contract as a checklist.
2. Read the submitted repo's README/PRD second. Treat it as self-claims, not as the governing requirements unless the user explicitly says so.
3. Produce a matrix mentally, then report the mismatches that matter:
   - `passes both`
   - `passes repo PRD but fails Max target`
   - `fails even repo PRD`
4. This prevents a false positive where a polished reference implementation is "good" but still misses Max's required product shape (for example: missing requirement references, severities, reviewer disposition states, export packet, or a stricter batch cap).

## Output shape

Start with a verdict:

- `Fully passing`, `Mostly passing`, or `Not fully passing`.
- Include repo URL, commit, and authoritative requirements source.
- Separate: what passes, blocking gaps, non-blocking issues, and fix order.
- Cite concrete evidence: command results, file paths, endpoint responses, and direct behavior reproductions.

### Concise failure-only mode

If Max asks for a shorter answer or "1 per requirement it fails," collapse the audit to numbered failures only:

```text
Fails / gaps:
1. <Requirement name>
- Requirement: <one short sentence>
- Status: <one concrete implementation/evidence sentence>
```

Keep passes to one final compressed sentence, or omit them if the ask is strictly failure-only. Do not re-explain the whole audit.

### Checks beyond green CI

For submitted-app compliance audits, do not stop at GitHub's green checks. Also run the repo's advertised local commands when feasible (`make test`, `make lint`, `ruff check`, `npm run build`, `npm run lint`, Playwright/a11y if present). If CI omits a broken local check, report that as a requirements/reviewer-confidence gap: "CI passes, but it does not run X; X currently fails locally."

### Live demo verification notes

When a live demo URL is claimed, fetch `/` and `/health` if present, then run at least one deterministic smoke call against the live API if the interface is discoverable. For latency requirements near a threshold, run the smoke twice when cheap; report variability if one run passes and another exceeds the target.
