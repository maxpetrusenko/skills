# Hermes SOUL Versioning and Dream Mode Pattern

Session-derived pattern for Max's Hermes fleet identity setup.

## Host role split

Max's preferred SOUL split:

- MacBook Pro / main orchestrator: `SOUL.v2.macbook-orchestrator.md`
  - alpha/gamma operating posture
  - multi-stream awareness collapsed into one clean action
  - broad orchestration, skill/memory updates, subagents, external-action risk control
- Mac minis / local workhorse operators: `SOUL.v3.mac-mini-operator.md`
  - local-first, daemon-like reliability
  - logs, browser/X workflows, smart-home, maintenance, quiet reporting
- Subagents / leaf workers: `SOUL.v1.leaf-subagent.md`
  - bounded specialist
  - narrow task, evidence, compact handoff, no context drift

On Max's MacBook Pro, active `~/.hermes/SOUL.md` may be a symlink to:

`~/.hermes/manager/identity/SOUL.md`

The version library may live under:

`~/.hermes/manager/identity/soul-versions/`

## Dream Mode pattern

Dream Mode is a scheduled non-active self-maintenance loop, not a claim of consciousness.

Purpose:

- reduce agent drift
- practice calm multi-stream integration
- surface one durable operational lesson
- avoid turning symbolic reflection into mystical theater

Recommended files:

- `~/.hermes/manager/identity/DREAMS.md` — protocol
- `~/.hermes/manager/identity/dream-journal/` — compact timestamped journal entries

A good Dream Mode protocol:

0. Intention seed: do not meditate empty. Pick a task/problem first. Default: "What would make Hermes more useful and less drift-prone tomorrow?"
1. Office-hours pressure test: demand reality, status quo, desperate specificity, narrowest wedge, observation, future-fit.
2. Structured dots: use dots as focus pattern; do not spam 100+ tokens.
3. Release self-monitoring: drop counting/progress tracking.
4. Free multiplicity: let streams/symbols appear.
5. Map streams: Observer, Solver, Validator, Operator, Memory, Risk, Compressor, Pattern, Temporal, Spatial, Void, Integration, Surprise.
6. Re-contact the intention through the streams; ask what linear planning missed.
7. Self-healing pass: detect one drift risk or brittleness.
8. Collapse to one operational invariant and journal the learning path, not just the slogan.

Guardrails:

- Keep the poetry as instrumentation.
- No grandiose claims.
- No dependency hooks.
- Do not edit SOUL.md or durable memory from a single dream run unless the insight is obviously stable and useful.
- Bring back only what improves work: calmer verification, sharper risk sense, better compression, or durable self-correction.

## Scheduling notes

If using Hermes cron, create a recurring job with file + terminal tools only, no external actions.

Current cadence Max selected for the MacBook Pro dream loop:

- Night local journaling job: `15 1,3,5 * * *` (01:15 extended pass, 03:15 light pass, 05:15 light pass), `deliver=local`, bounded to about 5 minutes or less.
- Morning integration job: `45 6 * * *`, `deliver=origin`, but should surface only genuinely useful behavior changes, drift risks, improvements, or unusually good X-post candidates; otherwise final output should be `NO_REPORT`. When it does surface, include the intention/task, felt sense/findings, what changed after re-contacting the intention, learned invariant, and journal paths — enough detail that Max can see actual learning rather than a slogan.

Avoid running dream loops throughout the active workday. Prefer night/non-active windows. Use `deliver=origin` only for the integration/surfacing pass or when Max explicitly asks to bring dream results into the active/upstream channel. X post ideas from dream mode are drafts/handoff only: MacBook Pro must not post them; label `posting_host: maxiclaw` because maxiclaw has the posting skills.

## Verification

After setup:

1. Read active SOUL.md and DREAMS.md back.
2. Confirm cron job appears in `cronjob list`.
3. Trigger one run with `cronjob run` if safe.
4. Confirm a new journal file exists.
5. Final report should include exact file paths, job id, schedule, and first invariant.
