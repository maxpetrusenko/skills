# Hook payload surfaces (Hermes / Claude Code / Codex)

Read off a working setup; treat version numbers as "recheck locally", shapes as durable.

## Hermes

- Config: `~/.hermes/config.yaml` -> `hooks:` maps event -> list of `{command, matcher, timeout, fail_closed}`.
  `hermes hooks list` prints what is active, whether each is allowlisted, and warns when a script's mtime changed
  since approval; `hermes hooks doctor` re-validates; `hermes hooks test <event>` reports the valid event set.
- Events seen configured: `on_session_start`, `subagent_start`, `pre_tool_call`. Others fireable per source/docs:
  `post_tool_call`, `pre_llm_call`, `post_llm_call`, `on_message`, `on_stop`.
- Blocking: only `pre_tool_call`. `matcher` is only meaningful on tool events (`pre_tool_call`, `post_tool_call`) —
  a matcher on any other event is rejected at load.
- stdin JSON for shell hooks:
  `{hook_event_name, tool_name, tool_input, session_id, cwd, profile, extra}`. `tool_input` is the args dict or
  null; any kwarg outside the top-level set (`tool_name`, `args`, `session_id`, `parent_session_id`) is folded into
  `extra`. Key order is wire order.
- Exit code 2 = block, and stderr is the reason handed back to the model. Other exit codes are ignored. Fail-open
  unless `fail_closed: true` is set on the hook.
- **No timestamp in the payload** — stamp wall-clock on receipt if you need it.
- Plugin hooks (in-process, richer than shell hooks): valid names live in `hermes_cli.plugins.VALID_HOOKS`; the docs
  table with exact per-event fields is `<hermes-repo>/website/docs/user-guide/features/hooks.md`. Observer hooks
  there run through bounded per-callback queues (safe to make slow); directive hooks are on the control path.
- A blocking hook that times out or is still running when the next call arrives is recorded as a FAILED tool call.

## Claude Code

- Config: `~/.claude/settings.json` -> `hooks.<Event>` -> `[{matcher, hooks: [{type: "command", command, timeout,
  async?}]}]`. `matcher` is a regex over tool names; `.*` = every tool. Plugin/skill hooks use the same shape with
  `${CLAUDE_PLUGIN_ROOT}` in the command.
- Events: SessionStart, Setup, InstructionsLoaded, UserPromptSubmit, UserPromptExpansion, MessageDisplay,
  PreToolUse, PermissionRequest, PostToolUse, PostToolUseFailure, Notification, SubagentStart, SubagentStop, Stop,
  PreCompact, SessionEnd (30+ total, per docs).
- stdin JSON common fields: `session_id`, `transcript_path`, `cwd`, `permission_mode`, `hook_event_name`. Tool
  events add `tool_name`, `tool_input`, `tool_use_id`, and PostToolUse adds `tool_response`. There is **no
  timestamp** and **no model/token usage** anywhere in the hook payload.
- Output contract: exit 0 = silent/allow; exit 2 = block with stderr as the reason; or exit 0 with a single JSON
  object on stdout: `{continue, stopReason, suppressOutput, decision, reason, hookSpecificOutput: {hookEventName,
  ...}}`. `additionalContext`, `systemMessage`, `initialUserMessage` and plain stdout are each capped at 10,000
  characters; past the cap the text is replaced by a session file path plus a ~2k preview and the model is not told
  to read it — keep anything that must always be seen under the cap.
- Hooks run with no controlling terminal: return escape sequences in the `terminalSequence` field, never write to
  `/dev/tty`.
- `async`/background hooks exist for observer work; a slow blocking hook delays the tool call and the whole turn.

## Codex

- `~/.codex/config.toml`: `notify = [<program>, <arg>]` — a single turn-ended callback; the program receives the
  turn payload on stdin (turn id, input messages, last assistant message). Turn granularity only.
- Hook config lives at `$CODEX_HOME/hooks.json`, in the SAME schema as Claude Code
  (`{"hooks": {"PreToolUse": [{"matcher": ..., "hooks": [{"type": "command", "command": ..., "timeout": ...}]}]}}`).
  There is no top-level `hooks = "<path>"` key in `config.toml` — do not go looking for one.
- Plugin-bundled hooks did NOT fire on codex-cli 0.145.0 (the plugin hook loader was removed): a plugin's
  `hooks/hooks.json` produced 0 captures while the same events fired from `$CODEX_HOME/hooks.json`. Prove the
  surface you wire fires before designing around it.
- Approval is TRUST-BY-HASH, not one static `[hooks.state]` entry: every edit to the hook command or its script
  re-blocks the hook until it is re-trusted, so a changed script runs as nothing at all. Re-trust after each edit
  (`/hooks`) and assert a fresh capture instead of assuming it still fires.
- `codex exec` captures hook events; prove the INTERACTIVE TUI path fires them too before relying on hooks there.
- Codex exports native OTel (`[otel]` in `config.toml`) — take token/cost metrics from there rather than parsing
  payload fields.

## Cross-runtime reconciliation (recomputed from 19 live payloads)

Key sets counted from the payload files themselves, not from the docs:

- Distinct top-level keys: 17 (Claude), 22 (Codex), 7 (Hermes).
- Shared by all three: `cwd`, `hook_event_name`, `session_id`, `tool_input`, `tool_name` — five keys, so almost
  everything a normalizer needs is derived or stamped, not read.
- Zero time-like top-level keys in 19/19.
- TWO Codex dialects from one binary: modern hook events (`hook_event_name`, `input-messages`) plus the legacy
  kebab-case `notify` callback (`thread-id`, `turn-id`, `client`, `input-messages`, `last-assistant-message`,
  `type`). A union-of-keys model must hold both, and a dispatcher keyed on `hook_event_name` sees only one.
- Hermes pads every absent key with an explicit `null` and nests unmodelled kwargs under `extra`; Claude omits
  keys entirely. Normalize "absent" and "null" to the same value at the boundary.
- `transcript_path` is present on Claude and Codex payloads; Hermes has none — its sessions live on disk
  elsewhere, so reconciliation from transcripts is not available there.
- The Hermes shell-hook serializer drops `parent_session_id` (agent lineage), and on gateway events emits a naive
  LOCAL datetime that a `default=str` JSON encoder silently strips the zone off. Test the serializer's OUTPUT,
  not the payload spec.

## Normalization taxonomy (apply in this order)

1. **Time.** Stamp `ts` (RFC3339 UTC) + `ts_source: receipt|payload` on receipt; carry `ts_epoch` for ordering.
   Mark conversions that lose precision (`precision: date`) instead of pretending midnight UTC is the real value.
2. **Tool verbs.** One vocabulary across systems; keep `tool` + `tool_raw`.
3. **Outcome.** Hidden in the event name in Claude (PostToolUse vs PostToolUseFailure vs a permission denial) and
   split across fields elsewhere (`status`, `error_type`, `returncode`). Map to
   `outcome.status: ok|error|blocked|timeout|denied` + `error_class`.
4. **Paths.** `path` (absolute POSIX), `path_raw`, `path_rel` (against a cached repo root), plus `cwd`.
5. **Model identity.** Alias vs provider-qualified vs `response_model`: keep `model`, `model_provider`,
   `model_alias`, and resolve aliases at write time — otherwise cost attribution splits across names.
6. **Usage/cost.** Providers disagree on key names (`prompt_tokens` vs `input_tokens` plus cache-read/write
   fields), and hooks may expose none at all. Normalize to ints (`tokens_in`, `tokens_out`, `cost_micro_usd`);
   never sum floats; nulls over fake zeros.
7. **Correlation.** `session_id`, `turn_id`, `tool_call_id`, `seq` (monotonic per session), `agent_lineage`. Where
   the runtime gives no turn id, derive it from the event sequence.
8. **Text hygiene.** Strip ANSI, normalize CRLF, and when truncating set `truncated: true` + `text_sha256`.
9. **Redaction.** Record which rules fired (`redaction.applied: [...]`); never store the pre-redaction value.

## Canonical envelope (one JSONL line per event)

`schema_version, ts, ts_source, agent, event, tool, tool_raw, outcome{status,error_class,exit_code}, session_id,
turn_id, tool_call_id, seq, model{...}, usage{...}, cwd, path{path,path_raw,path_rel}, duration_ms,
redaction{applied,truncated}, normalizer_version, raw{...}`

Raw first-class, normalized second: the sink is append-only JSONL per day, one writer, and nothing on the control
path makes a network call.
