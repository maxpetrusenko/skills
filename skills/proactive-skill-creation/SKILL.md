---
name: proactive-skill-creation
description: Use when Max asks for a new Hermes skill, corrects a workflow that should persist, or a completed task reveals a reusable procedure. Research first, plan, implement, update GBrain/wiki/manager, and report back via Telegram or the active upstream.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [skills, research, gbrain, llm-wiki, manager, telegram, self-improvement]
    related_skills: [hermes-agent, hermes-agent-skill-authoring, task-preflight-and-live-research, llm-wiki]
---

# Proactive Skill Creation

## Overview

Use this skill to turn Max's corrections, repeated workflows, and useful task discoveries into durable Hermes skills without making him restate the process.

The required lane is:

1. research before implementation
2. make a short plan
3. implement or patch the skill
4. update durable knowledge stores: GBrain, LLM Wiki, and manager docs when relevant
5. verify the skill can be loaded/validated
6. report the result to Telegram or the active upstream with a short, useful summary

This is not a request for performative planning. Do the work, then report what changed.

## When to Use

Use this skill when:

- Max explicitly says “make a skill”, “add a skill”, “remember this workflow”, or “this is how you should do X”.
- Max corrects an approach and the correction will matter again.
- A task took 5+ tool calls and produced a reusable workflow, script, template, or pitfall.
- A loaded skill was incomplete, stale, or wrong.
- You discover a recurring local machine convention that belongs in a skill rather than memory.
- Max asks for a workflow involving fast-moving tools, agent infra, X/Reddit/HN/GitHub research, or Hermes itself.

Do not create a new skill for one-off task progress, temporary TODOs, raw dumps, or narrow artifacts that fit cleanly as a patch/reference inside an existing umbrella skill.

## Required Research Lane

Before creating or materially changing a skill, run enough research to avoid stale or underfit instructions.

### 1. Local preflight

Load likely relevant skills first, especially:

- `hermes-agent` for Hermes configuration, skills, gateway, CLI, providers, or tools.
- `hermes-agent-skill-authoring` for skill structure and validation.
- `task-preflight-and-live-research` for non-trivial or fast-moving tasks.
- Domain-specific skills for the actual task.

Then run:

```bash
~/.hermes/scripts/skill-preflight "<task / skill being created>"
```

### 2. External search targets

Use a mix of sources appropriate to the domain:

- Official docs first: vendor docs, Hermes docs, repo README, changelog, API reference.
- GitHub: active repositories, issues, examples, recent commits.
- Hacker News / Algolia: recent launch/discussion context.
- Reddit: practical user reports, especially LocalLLaMA, ClaudeAI, ClaudeCode, AI_Agents, Hermes-related subs.
- X: current operator/developer chatter. Prefer headed gstack/browser if context matters; use `bird search` as fallback/verification.
- Browser/gstack: inspect at least one high-signal source directly when current web context matters.

If `web_search` or `web_extract` fails with Firecrawl quota/credit errors, rotate immediately. Do not burn time retrying the same failed backend. Use curl/API/browser/manual research paths and record that fallback.

### 3. GBrain and prior knowledge

Search GBrain before writing:

```bash
gbrain search "<topic / workflow / tool names>"
```

If useful durable findings emerge, update GBrain after implementation:

```bash
gbrain put <short-slug> < /path/to/summary.md
```

## Post-Session Skill Curation

When Max asks to review the conversation/session and update the skill library, assume there is probably something to capture. A no-op pass is suspicious, not neutral.

Use the detailed reference: `references/post-session-skill-curation.md`.

Default priority:

1. Patch a skill loaded or consulted in the session if it covers the learning.
2. Otherwise patch an existing class-level umbrella skill.
3. Otherwise add a support file under an umbrella:
   - `references/` for session evidence, compact research, quirks, transcripts, repro recipes, or external excerpts.
   - `templates/` for starter files meant to be copied and modified.
   - `scripts/` for deterministic probes or repeatable verification/actions.
4. Create a new class-level umbrella only when no existing skill owns the class.

User corrections about style, tone, formatting, legibility, verbosity, workflow, tool choice, or sequence are first-class skill signals. Embed them in the governing `SKILL.md` body, not only in memory. If the user frames the curation request as “be active” or says a no-op is a missed learning opportunity, treat that as an instruction to inspect history/loaded skills and make a small appropriate patch whenever any signal exists.

Prefer umbrella skills plus support files over a long flat list of one-session skills. If a proposed name sounds like today’s incident, do not create it; patch or add a support file instead.

## Plan Before Implementation

Write a short plan in the active session or a temporary plan file before editing skills:

```text
Skill plan
- Existing skill to patch or new skill to create:
- Research sources checked:
- Durable stores to update:
- Verification steps:
- Report target:
```

Choose patch vs new skill deliberately:

- Patch a loaded/relevant skill when the workflow belongs there.
- Add `references/`, `templates/`, or `scripts/` under an umbrella skill when the learning is supporting material.
- Create a new skill only when no existing skill cleanly owns the workflow.

## Implementation Rules

### Local user skill

Use `skill_manage(action='create')` for user-local skills under `~/.hermes/skills/`.

Keep the skill class-level, not task-instance-level. Good names:

- `video-understanding`
- `proactive-skill-creation`
- `x-notifications-triage-reply`

Bad names:

- `fix-april-30-video`
- `max-told-me-to-use-reddit`
- `one-off-report-123`

### Existing skill patch

If a relevant skill already exists, patch it immediately:

```python
skill_manage(action='patch', name='<skill>', old_string='...', new_string='...')
```

When adding support files, use allowed skill subdirectories only:

- `references/`
- `templates/`
- `scripts/`
- `assets/`

Then patch `SKILL.md` with a pointer so future agents know the file exists.

### Hermes repo skill

If the user asks for a skill that should ship with Hermes itself, follow `hermes-agent-skill-authoring`: write under the repo skill tree, validate, and commit. Do not use local `skill_manage(action='create')` for in-repo creation.

## Durable Updates

### LLM Wiki

For research-backed skill work, update the LLM Wiki:

1. Read `SCHEMA.md`, `index.md`, and recent `log.md`.
2. Search existing pages before writing.
3. Create or update a `sources/` page for manual/API/browser research.
4. Add or patch `reports/websearch-ledger.md` when research used search-like/manual sources.
5. Let `llm_wiki_ops.py upsert` rebuild index/log where possible.

Typical command:

```bash
python3 ~/.hermes/scripts/llm_wiki_ops.py upsert \
  --type source \
  --title "Manual research: <topic>" \
  --slug "YYYY-MM-DD-manual-<topic>" \
  --body /tmp/<topic>.md \
  --agent hermes \
  --purpose "Research capture for creating/updating Hermes skill <skill>." \
  --confidence medium \
  --tag source --tag research --tag tooling \
  --new --allow-no-links
```

### GBrain

Store the distilled workflow/finding in GBrain using a stable slug:

```bash
gbrain put <skill-or-topic-slug> < /tmp/<topic>.md
gbrain search "<verification query>"
```

### Manager

Update `~/.hermes/manager/` when the workflow affects Hermes operations, reporting, identity, tool conventions, or local machine practice.

Use:

- `~/.hermes/manager/reference/` for durable runbooks/research.
- `~/.hermes/manager/workflows/` for local workflows not yet stable enough to be skills.
- `~/.hermes/manager/tools/TOOLS.md` for short tool facts only.

Do not put secrets in manager docs.

## Reporting Back

After verification, report a short summary.

Preferred shape:

```text
Skill update complete: <skill-name>
- Created/patched: <path>
- Research checked: official docs, GitHub, HN, Reddit, X/bird/browser, GBrain as applicable
- Durable updates: LLM Wiki <page>, GBrain <slug>, manager <path>
- Verification: <what passed>
- Note: <anything still uncertain>
```

If the user asked for Telegram/upstream reporting, send the summary with `send_message` to `telegram` or the specified platform. If direct Telegram fails falsely, use the known fallback path from Hermes gateway/Bot API docs rather than silently dropping the report.

For visual reports, generate a compact screenshot/contact sheet/HTML/SVG only when it adds value; otherwise send a terse text summary. Do not emit `MEDIA:` tags in CLI responses.

## Common Pitfalls

1. Creating a skill from vibes without checking existing skills first. Search and patch before creating.
2. Treating `web_search` failure as research failure. Rotate to GitHub API, HN Algolia, Reddit JSON, browser/gstack, official docs, and X/bird.
3. Saving task progress into memory. Procedures become skills; stable facts become memory; reports/logs capture progress.
4. Forgetting GBrain/wiki/manager. A skill alone is useful, but Max asked for cross-store continuity.
5. Overbuilding. A skill should be compact, class-level, and executable. Put raw transcripts or long research in references/wiki, not the main skill body.
6. Reporting a plan instead of completed changes. The final report should name concrete files/slugs and verification results.
7. Sending noisy Telegram messages. Only send a short actionable completion summary unless Max asked for a visual report.

8. Reporting a no-op after Max explicitly asks for session skill curation. Review loaded skills first and patch at least a pitfall, trigger, or support reference when any signal fired.

9. Creating a narrow standalone skill when the learning is actually a step inside a broader class-level workflow. If Max says "not a separate skill" or points to a larger sequence, consolidate the learning into the umbrella skill and add session detail under `references/`; mark any narrow helper as compatibility/reference-only rather than the owner.

## Verification Checklist

- [ ] Relevant existing skills were loaded and searched.
- [ ] Official docs plus at least one practical source class were checked for non-trivial/fast-moving topics.
- [ ] A patch/new-skill decision was made explicitly.
- [ ] Skill frontmatter validates: `name`, `description`, body, size.
- [ ] Supporting scripts/templates compile or smoke-test when applicable.
- [ ] LLM Wiki was updated or explicitly skipped as unnecessary.
- [ ] GBrain was updated or explicitly skipped as unnecessary.
- [ ] Manager docs were updated when local operational behavior changed.
- [ ] Telegram/upstream report was sent when requested.
- [ ] Final response lists concrete files/slugs changed.
