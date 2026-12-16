# Nightly dream-mode skill curation — 2026-05-21

## Trigger

Use this when a nightly dream/maintenance pass finishes and Max asks to review the conversation and update the skill library, especially with an explicit “be active” instruction.

## Lesson

A nightly report that says “Skills patched: none” can still produce a durable skill-library improvement. The follow-up curation pass should not create narrow one-off skills, but it should look for class-level operational refinements in the governing umbrella skills that were actually loaded.

## Pattern

1. Start from the skills already loaded in the run. For dream mode, likely owners are `hermes-agent-operations`, `cron-scheduler`, `x-social-media-ops`, and `proactive-skill-creation`.
2. Prefer small patches or a concise `references/` note under the governing umbrella over creating a new skill.
3. Capture the durable workflow improvement, not the one-off nightly narrative. Good examples:
   - artifact-first recall remains the default for unattended jobs;
   - exact proof-layer separation for X/browser write lanes;
   - LangSmith quota should degrade to sampling/local-only tracing;
   - Matrix/Telegram delivery failures should be classified separately from cron/action success.
4. If no loaded skill is missing instructions, add a support reference under the umbrella that owns the session class and patch `SKILL.md` with a pointer.
5. Avoid hardening transient environment problems into permanent constraints. Capture fixes or decision rules only.

## Pitfall

Do not answer “Nothing to save” just because the nightly run itself already produced a compact report. The curation task is about improving future runs, and small support-file updates are often the right granularity.