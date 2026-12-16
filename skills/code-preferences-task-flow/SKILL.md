---
name: code-preferences-task-flow
description: Operational runbook for Mercor Code Preferences tasks (Notion DBs, v1..vN versioning, Studio fields, cp-preflight/cp-postrun-check/cp-ai-check/cp-sync, and Studio approval/typing workflow).
---

# Code Preferences Task Flow

## Hard Boundaries
- **Studio drafting & approved entry**: Draft/review Studio text via `human-typing-v2` + `unslop`, run `cp-ai-check`, log to Notion via `cp-sync`, and enter approved text via `human-typing` v1 (real keystrokes, no paste, after Max's explicit approval). Never submit in Studio without Max's explicit approval.
- **No recurring jobs on `pro`**: Recurring Notion syncs/crons run only on `mini` (`~/.agent-fleet/bin/cp_sync.py`). Hooks on `pro` are strictly event-driven.
- **Never overwrite Step `Value` silently**: Log metadata (`AI pass`, `AI findings (count)`, `Skills used`, `Skill proof`) without clobbering approved/existing `Value` text unless explicitly asked.

## Notion Schema IDs (Hub & 6 Project DBs + Shared AI Log)
- Hub page: `431272b5-6797-816f-b326-ed4ef216ce74`
- Rules page: `431272b5-6797-8151-b7f3-d5f774f4070b` | Rules (live): `431272b5-6797-815b-899f-e27f32941143`
- **Code Preferences Tasks**: db `437272b5-6797-81af-8377-ef42a3363c8c` / ds `437272b5-6797-81f0-85a2-000b143dcade`
- **Code Preferences Steps**: db `437272b5-6797-8140-b786-c60425be6c2e` / ds `437272b5-6797-81e0-9ccc-000bb3aaa965`
- **Code Preferences Versions**: db `438272b5-6797-8182-9323-e57f675be31a` / ds `438272b5-6797-817e-b0a2-000b169c8e9a`
- **Code Preferences Issues**: db `438272b5-6797-8196-92ad-c6969b5e40ab` / ds `438272b5-6797-8134-b629-000b7e91a236`
- **Code Preferences Rules**: db `438272b5-6797-8119-9010-e73a3c0aa5dc` / ds `438272b5-6797-81de-beb6-000bc2ed64db`
- **Code Preferences Analytics**: db `438272b5-6797-8179-8c62-f181f90a1a70` / ds `438272b5-6797-81d3-8f7d-000b8df3ee35`
- **AI Detection log** (shared, `Project=Code Preferences`): db `41e272b5-6797-8144-9019-fd08cb0f8756` / ds `41e272b5-6797-813d-8fb2-000b02c8d6f3`

## Versioning (`v1..vN`)
- Every submission attempt or revision gets a `v1..vN` row in **Code Preferences Versions** linked to its Task and its Steps (`Related to Code Preferences Versions (Steps)`).
- Keep prior versions intact for auditability; create `v{N+1}` on rework/return.

## Explicit Studio Fields
1. **`Describe the Repository`**: Concise, factual stack + local setup/run summary. **No markdown links**, no em-dashes, no AI-isms.
2. **`Overall Preference (0–7)`**: Calibrated 0–7 score anchored on verified build/test/runtime behavior and diff quality.
3. **`Explain Your Preference`**: **>=3 sentences** citing concrete code, test, or behavioral differences between candidates; must pass `cp-ai-check`.

## Step Provenance (`Skills used` + `Skill proof`)
- Populate `Skills used` (e.g. `cp-preflight`, `cp-ai-check`, `cp-postrun-check`, `code-preferences-task-flow`) and `Skill proof` (1-line command output/summary) on every Step row.

## Standard CLI Workflow
1. **Preflight**: run `cp-preflight` before starting repo/candidate evaluation.
2. **Post-run**: run `cp-postrun-check` after candidate runs/comparisons to verify artifacts and checks.
3. **AI & format check**: run `cp-ai-check --text "..." --task <id> --field <field> [--log] [--dry]` on every prose field (`repo_description`, `explain_preference`).
4. **Notion sync**: use `cp-sync <subcommand>` (forwards over SSH to `mini` writer) to record tasks, versions, steps, issues, `ai-log`, and `analytics`.
5. **Studio handoff / entry**: present verified drafts to Max for approval, then enter via `human-typing` v1 (real keystrokes, no paste) or let Max type/submit in Mercor Studio.
