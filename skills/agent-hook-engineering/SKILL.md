---
name: agent-hook-engineering
description: Use when wiring, auditing, or normalizing agent CLI hooks.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hooks, normalization, hermes, claude-code, codex, instrumentation, observability]
    related_skills: [hermes-agent-operations, coding-agent-delegation, secret-handling-in-terminal-pipelines]
---

# Agent Hook Engineering (Hermes / Claude Code / Codex)

Hooks are the only deterministic, model-independent record of what an agent actually did — every tool call, every
session boundary. Treat them as a data pipeline: inventory the surfaces that exist, decide control vs telemetry per
event, normalize once at the boundary into one envelope, then prove it with fixtures. Verified event/payload
inventory for Hermes, Claude Code and Codex (paths, payload keys, timeouts, exit-code contracts, normalization
taxonomy, envelope shape): `references/hook-payload-surfaces.md`.

## Procedure

1. **Inventory the real surfaces before designing anything.** Dump what is wired on THIS machine:
   `cat ~/.claude/settings.json`, `hermes hooks list` (add `hermes hooks test <event>` to validate names),
   `grep -n -A4 '^hooks:' ~/.hermes/config.yaml`, `cat $CODEX_HOME/hooks.json` (the Codex surface that actually fires) and `grep -n 'notify'
   ~/.codex/config.toml` (the legacy turn callback), plus any plugin `hooks/hooks.json`. For each: path -> event
   -> matcher -> timeout -> blocking/not. A hook that is present in
   config but not approved (Codex `[hooks.state]`, Hermes allowlist) silently never runs — check approval state,
   not just presence.
2. **Classify each event: control or observer.** Control events (pre-tool, prompt-submit, stop-gate) can block or
   rewrite and must be cheap, deterministic and fail-safe. Observer events (post-tool, session start/end, stream
   deltas) are where real work goes — they may be slow if the runtime queues them, but they still must not block
   the token path.
3. **Two-lane rule: a normalizer never changes what the model sees.** Emit to a sink; never rewrite `tool_input`
   or tool output inline (rewriting mutates the bytes that actually run and invalidates the approval the user
   gave). Redaction is the exception, and it stays its own hook.
4. **Normalize at the boundary, keep the raw beside it.** One envelope per event with `schema_version` and
   `normalizer_version`; the raw payload is retained for replay. Normalization is lossy by design — the raw is the
   only debug trail.
5. **Budget latency per event, and measure it.** A blocking hook that is slow or late is recorded as a FAILED tool
   call (Hermes `pre_tool_call` is `fail_closed`), so it is worse than no hook. Time the script before blaming the
   runner, and never put a network call on a blocking event.
6. **Fixtures first, then wiring.** Capture one real payload per event per system into a fixtures dir, build the
   normalizer against them with a `--self-check` mode that runs both directions (known-good payloads normalize,
   secrets/edge shapes are classified), and only then register the hook.
7. **Make the result legible to others.** A normalization layer is also content: the before/after pairs (raw tool
   output vs canonical field) are the article/slide asset that explains why the layer exists. Ship the table with
   the code.

## Hard rules

- Unknown shape -> most restrictive classification + `normalizer_version`. Never crash, never silently pass.
- Never drop the raw value; never store a pre-redaction value after redacting one.
- Width/type discipline: integers for tokens/cost (`cost_micro_usd`), never float sums; nulls over fake zeros.
- Timestamps are stamped on receipt with `ts_source: receipt|payload`; assume every runtime's own clock fields are
  TZ-less, local, or absent.
- Prefer the runtime's own telemetry for what it already emits (Codex `[otel]`, Claude Code's OTLP export) and
  keep hooks for lifecycle and decision events; parse a payload field only when no native export carries it.
- Wired is a canary claim, not a config claim: a runtime counts as wired only when a unique nonce injected through a real invocation emerges from the canonical sink. Env leaks, nonce-only scoping and scratch-path evidence are handled in `agent-hook-instrumentation` → `references/hook-pipeline-and-canary.md`.
- One verb vocabulary across systems: `Bash|terminal|shell` is one tool, `read_file|Read` is one tool. Keep
  `tool_raw`.

## Pitfalls

1. **Designing from memory.** Every agent CLI has moved its hook surface repeatedly; payload keys, approval
   semantics and event names differ per version. Read the local config and the installed source/docs, then write.
2. **Assuming a hook is running because it is configured.** Codex plugin hooks need an approved `[hooks.state]`
   entry; Hermes shell hooks need allowlisting and re-validation after the script's mtime changes. A silent no-op
   hook looks exactly like a quiet day.
3. **Putting normalization on a blocking event.** The cost is paid by the user's tool call, and a timeout fails the
   call. Normalize on the observer side and keep blocking hooks to guards and refusals.
4. **Trusting a field that does not exist in one system.** Claude Code hook payloads carry no timestamp and no
 token/model usage; Hermes carries no timestamp; Codex `notify` is turn-granular only. Recomputed across 19
 captured payloads (6 Claude / 7 Codex / 6 Hermes): ZERO time-like top-level keys in 19/19, and only five keys
 are shared by all three (`cwd`, `hook_event_name`, `session_id`, `tool_input`, `tool_name`). Anything you need must be
   derived, stamped on receipt, or read from the transcript/runtime elsewhere — verify per system before promising
   a metric.
5. **Redaction applied in one lane only.** If one CLI has a redacting post-tool hook and the others do not, the
   normalized sink becomes the leak (paths, tokens, secrets). Audit redaction coverage as part of the envelope and
   record which rules fired.
6. **Letting the normalizer's naming drift from the guard's.** Guards and normalizers that each match tool names
   independently (a matcher regex here, a tool-name map there) drift apart and stop agreeing on what a tool is.
   Feed both from one shared tool-verb table.
7. **Scratch dir as the only home for the plan and its evidence.** Scratch is pruned; put the plan, the surface
   survey and any second-model review in a durable project directory and index them from a README.

 8. **Keying a normalizer on one discriminator field.** A runtime can emit more than one payload dialect from the
 same binary: Codex's modern hook events carry `hook_event_name`, while its legacy `notify` callback speaks
 kebab-case (`thread-id`, `input-messages`, `last-assistant-message`) and has no such field — a normalizer that
 branches on the event name silently drops every legacy event, as 0 rows and no error. Enumerate dialects by
 CAPTURING payloads, never from a spec or a docs table, then dispatch on what you can prove (discriminator
 present, else field shape), and keep the unknown dialect verbatim instead of discarding it.

 9. **Spending the blocking budget on your interpreter's own startup.** A python hook costs ~20-25ms before any of
 your code runs, which is most of a 50ms pre-tool budget — the time goes to process spawn, not to your logic, and
 an overrun is recorded as a FAILED tool call (worse than no hook). Keep blocking hooks to a shell-only
 stamp-and-append (or a write to a unix socket) and let an async worker do parsing, normalization and redaction
 off the control path.

 ## Support files

- `references/hook-payload-surfaces.md` — verified per-system event names, payload keys, exit-code/blocking
  contracts, approval semantics, the normalization taxonomy in priority order, the canonical envelope, and the
  hard rules a normalizer must respect.
