# Absorbed skill: hermes-context-and-continuity

Original active skill package: `software-development/hermes-context-and-continuity`. Archived package will be under `.archive/umbrella-pass-20260604-163916/software-development/hermes-context-and-continuity`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `hermes-context-and-continuity--` prefix when present.

Support files re-homed:
- `references/hermes-context-and-continuity--openclaw-parity-for-hermes.md`
- `references/hermes-context-and-continuity--lossless-context-for-hermes-and-openclaw.md`
- `references/hermes-context-and-continuity--hermes-lcm-plugin.md`
- `references/hermes-context-and-continuity--hermes-continuity-logging.md`
- `references/hermes-context-and-continuity--matrix-auto-thread-session-continuity.md`
- `references/hermes-context-and-continuity--hermes-daily-reddit-ingestion.md`
- `references/hermes-context-and-continuity--hermes-lcm-model-routing.md`

---

---
name: hermes-context-and-continuity
description: "Use when configuring Hermes/OpenClaw context engines, continuity logs, daily update ingestion, or OpenClaw-style parity features. Umbrella for hermes-lcm activation, lossless context tuning, continuity ledgers, daily Reddit ingestion, and Hermes/OpenClaw feature parity."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, openclaw, context, continuity, lcm, memory]
    related_skills: [hermes-agent, hermes-agent-skill-authoring]
---

# Hermes Context and Continuity

## Overview

Use this umbrella for workflows that improve Hermes' long-running memory, context, and OpenClaw-style continuity. It consolidates narrow setup and session-learning skills into class-level guidance with reference files for exact proven commands.

Core distinction: durable long-term memory is for stable facts and preferences; continuity logs and context engines are for operational history and active-session recall.

## When to Use

- The user asks to configure lossless context, LCM, `hermes-lcm`, or OpenClaw `lossless-claw`.
- The user asks Hermes to retain daily plans, logs, action/outcome ledgers, or weekly rollups.
- The user asks whether Hermes can match OpenClaw identity, soul, dreaming, active memory, cron wakeups, or self-healing.
- The user wants daily Hermes update ingestion, especially r/hermesagent review and smoke-testing.
- The task is about not losing context or preserving operational history without polluting long-term memory.

## Lanes

### Hermes LCM / lossless context activation

Install and enable the `hermes-lcm` plugin, then set the runtime context engine to `lcm`. The important gotcha is that the plugin name and engine name differ: plugin `hermes-lcm`, runtime engine `lcm`. Enabling the plugin alone is not enough.

Legacy details:
- `references/hermes-context-and-continuity--hermes-lcm-plugin.md`
- `references/hermes-context-and-continuity--lossless-context-for-hermes-and-openclaw.md`

### OpenClaw lossless-claw tuning

When comparing or tuning OpenClaw, first verify whether `lossless-claw` is already installed and active. For subagent-heavy workflows, tune context behavior instead of assuming installation is the missing piece.

Legacy details: `references/hermes-context-and-continuity--lossless-context-for-hermes-and-openclaw.md`.

### Continuity logging

Use continuity files for reviewable operational history: daily plans, daily logs, session logs, task logs, short-horizon JSONL action/outcome ledgers, and weekly rollups. Promote only durable lessons to memory or skills.

Legacy details: `references/hermes-context-and-continuity--hermes-continuity-logging.md`.

### Daily Hermes update ingestion

For daily update workflows, fetch r/hermesagent with a browser-like User-Agent, pick one useful current item, smoke-test when feasible, and preserve only durable lessons.

Legacy details: `references/hermes-context-and-continuity--hermes-daily-reddit-ingestion.md`.

### OpenClaw parity for Hermes

When asked whether Hermes can match OpenClaw, produce a grounded parity map first, then implement the smallest high-leverage parity step. Compare identity files, voice/personality layers, active memory, dreams/cron wakeups, and self-healing against current Hermes features.

Legacy details: `references/hermes-context-and-continuity--openclaw-parity-for-hermes.md`.

### Nightly LangSmith/log-pattern dream eval

This machine has the nightly Hermes dream cron job `e4ffc6ee1212` (`nightly-dream-mode`, `15 2 * * *`). It now uses `~/.hermes/legacy-missing-path(scripts/hermes_nightly_log_patterns.py)` as a pre-script.

The script:
- scans recent Hermes logs, sessions, and cron state locally;
- redacts secrets before summarizing;
- writes artifacts under `~/.hermes/state/nightly/log-patterns/`;
- saves a filesystem `gbrain report` plus direct `gbrain put` pages `hermes-log-pattern-analysis-latest` and `hermes-log-pattern-analysis-YYYY-MM-DD`;
- runs safe gbrain dream phases without sync/pull because the discovered brain dir is not git-initialized;
- loads eval/observability keys from Doppler project `hermes-agent` config `dev` when available;
- optionally traces only a sanitized aggregate summary to LangSmith when `LANGSMITH_API_KEY` or `LANGCHAIN_API_KEY` is configured;
- reports LangSmith monthly trace quota exhaustion as a non-fatal status instead of failing the nightly run.

If asked about LangSmith setup/status, verify with:
```bash
~/.hermes/hermes-agent/venv/bin/python - <<'PY'
import importlib.util, os
print('langsmith_package', bool(importlib.util.find_spec('langsmith')))
print('langsmith_key', bool(os.getenv('LANGSMITH_API_KEY') or os.getenv('LANGCHAIN_API_KEY')))
PY
~/.hermes/hermes-agent/venv/bin/python ~/.hermes/legacy-missing-path(scripts/hermes_nightly_log_patterns.py)
```

Do not upload raw logs or raw session transcripts to LangSmith. Only sanitized aggregates from the script are allowed unless Max explicitly approves broader tracing.

## Verification Checklist

- [ ] Checked current Hermes/OpenClaw state before changing config.
- [ ] Preserved existing config when editing YAML.
- [ ] Verified plugin enabled and runtime engine active in a fresh session when required.
- [ ] Stored operational details in continuity logs, not long-term memory.
- [ ] Promoted only durable cross-session lessons to memory/skills.
- [ ] Grounded OpenClaw parity claims in current docs or local state.

## Common Pitfalls

1. **Setting `context.engine: hermes-lcm`.** The correct engine name is `lcm`.
2. **Assuming plugin enablement means runtime activation.** Verify config readback and fresh-session behavior.
3. **Polluting memory with daily noise.** Use continuity logs for transient task history.
4. **Comparing OpenClaw from memory.** Ground parity claims in docs, repos, or local configuration.
5. **Passive daily ingestion.** The daily feed should produce one tested useful item or a clear no-op, not endless scrolling.
