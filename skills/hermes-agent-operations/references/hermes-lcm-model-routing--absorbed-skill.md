# Absorbed skill: hermes-lcm-model-routing

Original active skill package: `software-development/hermes-lcm-model-routing`. Archived package will be under `.archive/umbrella-pass-20260604-163916/software-development/hermes-lcm-model-routing`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `hermes-lcm-model-routing--` prefix when present.

Support files re-homed:

---

---
name: hermes-lcm-model-routing
description: "Explain or adjust this Hermes setup's LCM context engine and model routing: GPT-5.5 default, NVIDIA-hosted MiniMax fallback, direct MiniMax fallback, compression behavior, memory behavior, and fallback decision logic."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, lcm, context, compression, memory, models, nvidia, minimax, gpt-5.5, fallback]
---

# Hermes LCM Model Routing

Use this when the user asks how "the Hermes LCM/model setup" works, why LCM is default, what model is primary, what backup model is used, or how compression, memory, and fallback routing interact.

## Current intent

Default runtime:
1. Main model: `openai-codex` with `gpt-5.5`.
2. Context engine: `lcm`, provided by the `hermes-lcm` plugin.
3. First fallback: NVIDIA NIM using `minimaxai/minimax-m2.7`.
4. Second fallback: direct MiniMax using `MiniMax-M2.7`.

If the user says "MiniMax M2.6", verify availability first. As of the setup pass on 2026-05-03, local catalog and NVIDIA docs showed MiniMax M2.7 and M2.5, not M2.6.

## Short explanation to give

Keep it short:

Hermes runs GPT-5.5 first. LCM is the default context engine, so instead of replacing old context with only a flat summary, it stores the transcript and builds retrievable summaries. If GPT-5.5 or OpenAI Codex routing fails, Hermes tries NVIDIA-hosted MiniMax next, then direct MiniMax. Built-in compression is still available as the fallback context strategy if LCM is disabled or fails to load.

## Compression algorithms

Explain these as the current stack, not as universal theory:

1. Built-in compressor: summarizes older active-context messages into a smaller prompt block. Fast and simple, but details may be lossy inside the active window.
2. LCM leaf compaction: persists raw messages, summarizes chunks, and keeps source links so the agent can drill back into compacted history.
3. LCM DAG condensation: merges lower-level summaries into higher-level summaries, with escalation from detailed summary to bullets to deterministic truncation when a chunk will not fit.

## Memory algorithms

Separate memory from context:

1. Built-in memory: small curated `memory` and user-profile facts injected into the prompt.
2. External memory provider: optional plugin backend if `memory.provider` is set.
3. Session search / LCM recall: retrieval over prior session or compacted current-session data; use this when the user asks about earlier chat details.

## LCM algorithms

When asked for LCM specifics:

1. Immutable store: every message is persisted in the plugin database.
2. Hierarchical DAG: compacted chunks become summaries with parent/source lineage.
3. Retrieval tools: `lcm_grep`, `lcm_describe`, `lcm_expand`, `lcm_expand_query`, `lcm_status`, and `lcm_doctor` let the agent inspect compacted context.

## Fallback logic

For model failures:

1. Try the configured main model.
2. On provider/model/rate-limit failure, try the next configured fallback provider in order.
3. Keep the context engine stable across fallback; call the context engine's model update path when Hermes does so.

For context failures:

1. Use `context.engine: lcm` when the `hermes-lcm` plugin is enabled and loaded.
2. If LCM is unavailable, Hermes can fall back to the built-in compressor.
3. For disputed earlier details, try LCM retrieval first, then session search.

## Research/update rule

Before changing model slugs, use web search and Reddit first, then prefer primary provider docs:

1. Search current NVIDIA NIM model docs/catalog for available MiniMax slugs.
2. Search Reddit for Hermes-specific provider issues, rate limits, or endpoint routing.
3. Check local Hermes catalogs and config before editing.

Never paste or preserve raw API keys in answers. If a key appeared in chat, treat it as compromised and recommend rotation.
