---
name: openclaw-parity-for-hermes
description: Compare OpenClaw features against Hermes and implement the highest-value parity steps first. Use when a user asks whether Hermes can match OpenClaw capabilities like identity, soul, dreaming, active memory, cron wakeups, or self-healing.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [openclaw, hermes, parity, identity, soul, memory, cron, self-healing]
---

# OpenClaw parity for Hermes

Use this skill when the user asks things like:
- "Can Hermes do what OpenClaw does?"
- "Does Hermes have identity / soul / memory / dream mode / self-healing?"
- "What OpenClaw features should we copy into Hermes first?"
- "Set Hermes up more like OpenClaw"

## Goal

Produce a grounded parity map first, then implement the smallest high-leverage parity step immediately.

## Relevant OpenClaw concepts to check

From OpenClaw public docs/repo, the features most worth comparing are:
- `IDENTITY.md` — explicit assistant identity record
- `SOUL.md` — explicit voice/personality layer injected into normal sessions
- `MEMORY.md` plus daily memory files
- `DREAMS.md` plus dreaming / consolidation sweeps
- active-memory prepass before main replies
- cron wakeups / scheduled isolated runs
- health / daemon / channel monitoring
- bounded self-healing or restart-oriented maintenance

## Hermes parity baseline

Start from this default comparison:

### Already strong in Hermes
- Persistent memory: yes
- Session recall / history search: yes
- Skills as procedural memory: yes
- Cron jobs / autonomous wakeups: yes
- Messaging delivery (including Telegram alerts): yes
- Profiles / personas: partial equivalent to identity

### Partial in Hermes
- Explicit `IDENTITY.md` concept: partial, but easy to add as a file-backed identity artifact at `~/.hermes/IDENTITY.md`
- Explicit `SOUL.md` concept: mostly present already — Hermes supports a real primary `SOUL.md` at `~/.hermes/SOUL.md`, and it should be treated as the durable voice layer rather than emulating it elsewhere
- Dream diary artifact like `DREAMS.md`: partial unless created manually
- Self-heal / watchdog layer: partial unless explicitly scheduled
- Active-memory pre-reply recall pass: partial / not first-class in the OpenClaw sense

## Field-tested implementation notes

When doing OpenClaw-style parity on a real Hermes instance, the highest-value first pass is:
- create `~/.hermes/IDENTITY.md` as a stable identity artifact
- upgrade `~/.hermes/SOUL.md` from placeholder text into the actual durable voice/personality file
- create `~/.hermes/DREAMS.md` as a human-readable dream diary / continuity log
- update the nightly dream cron to append short diary entries into `~/.hermes/DREAMS.md`
- add a separate self-heal sweep cron that inspects cron failures and recent sessions, performs at most one bounded safe repair per issue category, and only sends Telegram notifications when something important failed or was repaired

Useful concrete cron pattern:
- dream mode around `15 2 * * *`
- self-heal sweep around `45 2 * * *`

Recommended self-heal sweep behavior:
- inspect cron jobs for failed, paused, or delivery-error states
- inspect recent sessions for interrupted or repeated failures
- check basic runtime health if relevant
- do at most one safe repair per issue category
- avoid recursive cron creation or risky external actions
- notify Telegram only on meaningful issues/fixes, otherwise stay quiet

Field-tested safe repair example:
- If logs show repeated `Session summarization failed ... 429` for `session_search` auxiliary summarization, first inspect `auxiliary.session_search` in `~/.hermes/config.yaml`, verify an alternate provider/model with a tiny real Hermes/auxiliary call if considering a switch, and prefer the smallest bounded mitigation first: reduce `auxiliary.session_search.max_concurrency` to `1` with `hermes config set auxiliary.session_search.max_concurrency 1`. Only switch providers (for example to MiniMax) if 429s persist after the concurrency reduction.

## Best parity order

When the user wants Hermes to feel more like OpenClaw, prefer this order:
1. `IDENTITY.md` equivalent
2. `SOUL.md` equivalent
3. `DREAMS.md` or dream-diary style review artifact
4. self-heal / maintenance sweep cron
5. active-memory style pre-reply recall layer

Why this order:
- identity + soul give the fastest subjective improvement
- dreams + self-heal improve continuity/autonomy
- active-memory is more invasive and should come later

## Recommended workflow

### 0. If the user asks to change OpenClaw's default model
This is configuration work, not just parity comparison. Act directly, then verify with a real inference call.

Workflow:
- Inspect first:
  ```bash
  openclaw --no-color config get agents.defaults.model.primary
  openclaw --no-color infer model auth status
  openclaw --no-color infer model list --json
  ```
- Back up `~/.openclaw/openclaw.json` before editing.
- Set `agents.defaults.model.primary` to the requested provider/model and preserve the old primary as the first fallback unless the user explicitly wants it removed.
- If using Codex OAuth models, `openai-codex/<model>` can work through the local model runner even when `infer model inspect` only recognizes the built-in catalog. The authoritative verification is a real run:
  ```bash
  openclaw --no-color infer model run --local --prompt 'Reply exactly OK' --json
  ```
- On remote macOS hosts where `openclaw` exists under `~/.openclaw/bin/openclaw` but fails with `env: node: No such file or directory`, export OpenClaw's bundled Node before verifying skills/models:
  ```bash
  export PATH="$HOME/.openclaw/tools/node-v22.22.0/bin:$HOME/.openclaw/tools/node/bin:$HOME/.openclaw/bin:$PATH"
  ~/.openclaw/bin/openclaw --no-color skills info <skill-name>
  ```
- Model overrides can be blocked by the agent allowlist even when the model exists, e.g. `Error: Model override "openai-codex/gpt-5.5" is not allowed for agent "main"`. In that case inspect/update the agent model allowlist/defaults before treating the provider/model as unavailable.
- Restart the OpenClaw gateway if it is running:
  ```bash
  openclaw --no-color gateway status
  openclaw --no-color gateway restart
  ```
- Verify final state:
  ```bash
  openclaw --no-color config validate
  openclaw --no-color config get agents.defaults.model.primary
  openclaw --no-color infer model run --local --prompt 'Reply exactly OK' --json
  ```

Field-tested note: On Max's machine, `openai-codex/gpt-5.5` was accepted as the default and passed a local smoke test returning `OK`, even though `infer model inspect --model openai-codex/gpt-5.5` reported `Model not found`. Do not let catalog inspection alone override a successful local model run. Detailed session note: `references/openclaw-gpt55-default-model.md`.

### 1. Load context first
Use relevant existing Hermes skills first:
- `hermes-agent`
- `lossless-context-for-hermes-and-openclaw`
- `task-preflight-and-live-research`

### 1a. If the user asks to set up OpenClaw-style identity files
This is the class of tasks where the user wants agent identity/personality/local-tooling artifacts (`SOUL.md`, `IDENTITY.md`, `TOOLS.md`) created, tuned, moved, or checked for Hermes/OpenClaw support.

Workflow:
- Inspect the workspace root, `HERMES_HOME` (usually `~/.hermes`), and any existing `AGENTS.md`, `.hermes.md`, `SOUL.md`, `IDENTITY.md`, `TOOLS.md`, or equivalent agent files before writing.
- If docs are referenced, use browser/gstack/manual research paths first when Firecrawl/web extraction has already hit credit/quota issues. Do not repeatedly retry Firecrawl after a credit failure.
- For Hermes core, place the live voice/personality layer at `~/.hermes/SOUL.md` or `$HERMES_HOME/SOUL.md`; Hermes loads `SOUL.md` only from `HERMES_HOME`, not from the project/workspace root.
- `IDENTITY.md` and `TOOLS.md` are useful Hermes-home durable artifacts and Honcho/OpenClaw-style seed files, but Hermes core does not currently auto-inject them into every prompt. If they need prompt weight, fold the important parts into `SOUL.md`, memory, or a project context file, or explicitly patch Hermes to load them.
- For project instructions in Hermes, use supported context files: `.hermes.md` / `HERMES.md`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, or `.cursor/rules/*.mdc`.
- Keep `SOUL.md` short, behavioral, and voice-focused: stance, drives, boundaries, tone, continuity. Avoid changelogs, security-policy dumps, and fake backstory.
- Keep `IDENTITY.md` as compact metadata plus operating identity: name, aliases, creature/type, vibe, emoji/avatar, relationship to the user.
- Keep `TOOLS.md` for local setup facts only: paths, device nicknames, CLIs, host aliases, profiles, delivery quirks, secret-store pointers. Do not paste secrets.
- Verify files after writing/moving and explicitly tell the user if `SOUL.md` changed.

### 1b. If the user asks for a manager/control-plane folder
This is the class of tasks where the user wants Hermes identity, local tool notes, skill management notes, and workflow directions organized behind one obvious directory instead of scattered root files.

Recommended pattern:
- Create `~/.hermes/manager/` as the human-manageable control plane.
- Put canonical identity files under `~/.hermes/manager/identity/` (`SOUL.md`, `IDENTITY.md`, README).
- Put canonical local tool notes under `~/.hermes/manager/tools/` (`TOOLS.md`, README). Keep secrets out; point to Doppler/Keychain/project docs.
- Put skill-management notes under `~/.hermes/manager/skills/` and symlink `~/.hermes/manager/skills/installed` to `~/.hermes/skills`. Do not move the real skill directory unless Hermes support changes.
- Add `workflows/`, `reference/`, and `archive/` subfolders for non-skill procedures, stable docs, and prior versions.
- Preserve Hermes compatibility by replacing root copies with symlinks:
  - `~/.hermes/SOUL.md -> manager/identity/SOUL.md` because Hermes core loads this exact root path.
  - `~/.hermes/IDENTITY.md -> manager/identity/IDENTITY.md` for discoverability / OpenClaw-style seeding.
  - `~/.hermes/TOOLS.md -> manager/tools/TOOLS.md` for discoverability, even though Hermes core does not auto-inject it.
- Archive old root copies before replacing them with symlinks.
- Verify with `readlink`, existence checks, and a read of `~/.hermes/SOUL.md` through the symlink.
- Save a compact durable memory noting that this instance uses `~/.hermes/manager` as the control plane.

### 2. Ground claims
If possible, inspect current OpenClaw docs/repo directly before claiming parity status.
Useful public docs/repo paths to inspect include:
- `docs/concepts/soul.md`
- `docs/concepts/memory.md`
- `docs/concepts/dreaming.md`
- `docs/concepts/active-memory.md`
- `docs/automation/cron-jobs.md`
- `docs/cli/health.md`
- `docs/reference/templates/IDENTITY.md`
- `docs/reference/templates/SOUL.md`

### 3. Compare against current Hermes setup
Check what already exists in the user's Hermes environment:
- memory entries
- existing cron jobs
- active plugins like `hermes-lcm`
- messaging targets for alerts
- existing dream / maintenance jobs

### 4. Implement one concrete parity step
Do not stop at comparison if an obvious parity step is safe and useful.
Good first implementations:
- create a nightly dream-mode cron
- create a self-heal / continuity sweep cron
- create file-backed identity/soul artifacts if the user wants them

### 5. Verify
After creating cron-based parity features:
- list cron jobs
- manually trigger once if appropriate
- verify next run time and status

## Proven reusable pattern

A practical OpenClaw-style first pass inside Hermes is:
- nightly dream-mode cron for reflection, idea generation, and skill maintenance
- separate self-heal sweep cron for failed jobs / stuck work / safe bounded recovery
- Telegram notification only when something important fails or is repaired

Example self-heal job behavior:
- inspect cron jobs for failed, paused, or delivery-error states
- inspect recent sessions for interruptions or repeated failures
- perform at most one bounded safe repair per issue category
- avoid recursive cron creation or risky external actions
- notify the user on Telegram only when needed

## Pitfalls

- For safety-sensitive learning work, mirror Max's preferred wording when he corrects it. In the CAPTCHA lane, use “learning”, “defensive research”, “local robustness evaluation”, or “owned/local fixture analysis”; avoid casual “cracking” wording except when quoting an upstream section title or naming a disallowed bypass category.
- Do not claim Hermes lacks cron, memory, or autonomous wakeups — it already has them.
- Do not overstate parity for `IDENTITY.md`, `SOUL.md`, active-memory, or self-healing; these are usually partial and may need explicit setup.
- Do not create recursive maintenance jobs that schedule more jobs.
- Do not let self-heal logic perform risky or broad repairs without clear justification.

## Output style

When reporting parity, be concrete:
- What OpenClaw has
- What Hermes already has
- What Hermes only partially has
- What you implemented now
- What should be copied next

Prefer a short prioritized list over a long essay.
