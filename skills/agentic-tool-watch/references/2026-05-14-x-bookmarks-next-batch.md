# 2026-05-14 X bookmarks next batch

Run root: `/Users/maxpetrusenko/.hermes/state/agentic-tool-watch/runs/20260514-203033-xbookmarks-next`

This run applied Max's corrected bookmark-learning loop:

- tree-first categorization
- parallel subagent lanes
- safe on/off trials
- official/vendor weighting
- security/privacy lane
- vertical Hermes/gstack issue/PR preference over tool sprawl

## Artifacts

- `evaluation-ledger.md` — synthesized verdicts and next actions.
- `tree/README.md` — Obsidian-style category tree.
- `agent-hermes-review.md` — Hermes/gstack verticalization lane.
- `security-privacy-review.md` — Wiretrap, data broker removal, X anti-spam, Next.js, npm supply chain.
- `official-skills-review.md` — Google official Agent Skills review; cloned and validated 13 official Google Cloud skills.
- `ml-research-review.md` — TiDAR, Nested Learning/HOPE, Nous Token Superposition Training, Mac local-LLM anecdote.
- `issue-drafts/` — local draft issues only; nothing posted publicly.

## Key durable decisions

1. Core behavior belongs partly in Hermes code, not only this skill.
   - Added local `DELEGATION_GUIDANCE` to Hermes prompt building so broad/multi-track tasks nudge subagent use and structured tracking whenever `delegate_task` is available.
   - Test passed: `7 passed` for prompt/delegate focused tests.

2. Google `google/skills` is strategically important.
   - Official Google org, Apache-2.0, active, 13 cloud skills.
   - Prefer optional skill-pack issue/import over global always-on install.

3. Security items must be separated.
   - Wiretrap: watch only; no third-party reverse-engineering trials.
   - Data broker removal: useful but consent/PII-heavy.
   - Next.js/npm: create inventory/hardening issues.

4. Research hype gets caveated capture, not installs.
   - TiDAR, Nested Learning/HOPE, and Nous TST are real but not immediate local tools.

5. Issue/PR verticalization wins.
   - Drafted Hermes issue ideas for interrupt controls, skill doctor, Google skill pack, private-git memory, phone control, Codex runtime docs.
   - Drafted gstack issue idea for verification/coverage ratchet.
