# Post-session skill curation pattern

Use this when Max asks to review the session and update the skill library.

## Core lesson

A no-op skill-curation pass is suspicious. Max treats most sessions as producing at least one durable skill-library improvement, even if small. If the session included a user correction, a workflow preference, a tool workaround, a patched skill, or a reusable research/implementation pattern, update the skill library immediately. Only answer `Nothing to save.` after actively checking loaded skills/history and finding no signal.

## Target library shape

Prefer class-level umbrella skills with rich `SKILL.md` bodies and support files under:

- `references/` for session evidence, compact research notes, transcripts, quirks, reproduction recipes, and authoritative excerpts.
- `templates/` for starter files meant to be copied and modified.
- `scripts/` for deterministic probes, verification scripts, generators, or repeatable actions.

Avoid one-session-one-skill sprawl. If a proposed skill name only makes sense for today's incident, patch an umbrella or add a support file instead.

## Action priority

0. If the session was compacted, use LCM/session-history retrieval first (`lcm_grep`, `lcm_describe`, `lcm_expand`, or `lcm_expand_query`) so the curation is based on the actual conversation, not only the visible tail.
1. Patch a skill loaded or consulted in the session when it covers the new learning.
2. Patch an existing class-level umbrella skill if no loaded skill fits.
3. Add a support file under an existing umbrella, then patch `SKILL.md` with a pointer to it.
4. Create a new class-level umbrella only when no existing skill owns the class.

## First-class signals

Any of these warrants action:

- User corrected style, tone, formatting, legibility, verbosity, or reporting shape.
- User corrected workflow, order of operations, tool choice, or verification expectations.
- A workaround or tool-usage pattern emerged.
- A loaded skill was incomplete, stale, or missing a pitfall.
- The session produced a reusable class-level method, even if small.

Style/workflow corrections belong in the governing skill body, not only in memory.

## Session example: corrected web-research routing

A good curation pass may update several layers without creating a new narrow skill. In the 2026-05-01 web-research correction, Max clarified that Firecrawl is not default but Hermes search is still allowed as a fallback; serious evaluation must include X, Reddit, GitHub/package metadata, and agentic browser/framework candidates. The right update was to patch loaded umbrella skills (`research-automation-workflows`, `hermes-agent-operations`), add a support reference with the exact policy/candidate list, sync the remote host copy, and index the lesson in the LLM Wiki. No new one-off `firecrawl-correction-2026-05-01` skill was needed.

## Final response shape

Keep the reply short:

```text
Updated skill library:
- Patched: <skill/path>
- Added reference/template/script: <path if any>
- Why: <one-line lesson captured>
- Verification: <what passed>
```

If two skills overlap, mention the overlap so the background curator can consolidate later.
