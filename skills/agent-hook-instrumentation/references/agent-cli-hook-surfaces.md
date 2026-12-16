# Agent CLI hook surfaces

Per-runtime map of where hooks live, what they receive, and where each runtime loads plugins/skills from.
Runtimes change their hook surface between releases: **confirm from the config dir and the vendor's hooks doc before relying on a row.** Rows marked UNVERIFIED were assumed, not read.

| Runtime | Config | Events / mechanism | Notes |
|---|---|---|---|
| Claude Code (`~/.claude`) | `settings.json` `hooks` block | `PreToolUse`, `PostToolUse`, `SessionStart`, `UserPromptSubmit`, `Stop`, and more | JSON payload on stdin; post-tool hooks can run async; `~/.claude/plugins/` holds marketplaces + installed plugins, so a plugin is the way to ship hooks to other machines; `~/.claude/skills/` accepts symlinks into project repos |
| Hermes (`~/.hermes`) | `config.yaml` `hooks:` block + `~/.hermes/plugins/` | shell hooks `pre_tool_call` / `post_tool_call`; plugin callbacks `transform_tool_result`, `transform_terminal_output` | `pre_tool_call` is **fail-closed** — a crash, timeout, or still-running hook fails the tool call (`pre_tool_call plugin callback timed out or is still running`); payload keys: `event`, `tool_name`, `tool_input`, `session_id`, `cwd`, `profile`, `extra` |
| Codex (`~/.codex`) | `config.toml` + `~/.codex/plugins/<name>/hooks.json` | plugin hooks reuse the Claude Code hooks schema | plugin cache under `~/.codex/plugins/cache/`; marketplaces under `~/.codex/.tmp/marketplaces/`; `notify` in config is the other, older surface |
| opencode | `~/.config/opencode/plugin/*.js` | JS/TS plugin with tool.execute-style before/after events | wrap the shared shim in a thin JS caller; do not reimplement canonicalization in TS |
| Cursor (`cursor-agent`) | `~/.cursor/hooks.json` | camelCase steps: `sessionStart`, `beforeSubmitPrompt`, `preToolUse`, `postToolUse`, `beforeShellExecution`, `afterShellExecution`, `afterAgentResponse`, `afterAgentThought`, `stop`, `sessionEnd`, `preCompact`, `postToolUseFailure` | verified live on the 2026.09 build; **it also runs `~/.claude/settings.json` hooks with Cursor payloads** — read the Cursor section below before attributing anything |
| gemini, droid, continue | `~/.gemini`, droid settings, `~/.continue` | UNVERIFIED — enumerate the config dir and the vendor hooks docs first | if a runtime truly has no hook, observe it out-of-band (CLI wrapper or transcript tail) or list it as an explicit hole in the coverage matrix |

## Cursor: the runtime that cross-wires another runtime's config

`~/.cursor/hooks.json` is the surface. Register each step as its own entry pointing at the shared
producer (`stamp.sh cursor <step>`); the file often does not exist yet, which makes the revert
`rm ~/.cursor/hooks.json`.

What makes Cursor different from every other runtime here:

- **It executes `~/.claude/settings.json` hooks too**, with Cursor's own payloads. Your Claude
  guards therefore also run inside Cursor sessions (acceptable), but any identity logic that reads
  the hook config, or the spool filename, attributes those events to Claude: the same turn then
  arrives as `claude|<session>` and `cursor|<session>` and every rollup double-counts. Decide the
  emitter from the payload; keep the carrier as a recorded field.
- **Payload keys:** `hook_event_name` (camelCase), `cursor_version`, `conversation_id`,
  `session_id`, `generation_id`, `workspace_roots[]`, `cwd`, `model`, `transcript_path`,
  `user_email`, `is_background_agent`, plus `tool_name` / `tool_input` / `tool_use_id` on tool
  events. `cursor_version` is the strongest marker; a camelCase `hook_event_name` and the
  Cursor-only keys above are the fallbacks, so dropping one field cannot hand the event back to
  the carrier.
- **`generation_id` is not per-turn on this build:** it equals `session_id` and `conversation_id`
  in every captured event, so turns are session-granular. Read `generation_id` as the turn key
  anyway (a build that makes it distinct separates turns with no code change) and assert the
  observed equality in a test so the change is noticed instead of assumed.
- **Which steps actually fire:** in `-p` (with and without `--output-format stream-json`) and in
  the TUI, only session and tool events fired. `beforeSubmitPrompt`, `afterAgentResponse`,
  `afterAgentThought`, `postToolUseFailure` and `preCompact` were never observed — map them, but
  label them declared-only rather than verified.
- **Usage exists off the hook path:** hook payloads carry no tokens, while
  `-p --output-format stream-json` stdout carries `inputTokens`, `outputTokens`, `cacheReadTokens`,
  `cacheWriteTokens`. Report usage as n/a until that join is actually wired.
- **Do not register `beforeShellExecution` / `afterShellExecution`** for the same tool calls
  `preToolUse` / `postToolUse` already cover: both fire and one shell call is counted twice. Keep
  them mapped so a stray event from someone else's config lands on a known canonical name.
- **Egress:** the CLI honours `HTTP(S)_PROXY`, and a local proxy that is up but unauthenticated
  surfaces as "Failed to reach the Cursor API" — which looks exactly like broken wiring. Strip
  proxy vars for the runtime's canary run.
- **Auth:** `cursor-agent login` (interactive, its own keychain item). A token lifted from the
  IDE is rejected as an API key, so do not try to reuse one.

## Discovery surfaces — the part that makes agents actually use it

A hook nobody invokes is unshipped. Wire all four:

1. **Canonical AGENTS.md rule (2 lines)** in the file every agent reads: emit via the shim, never hand-roll an envelope, name the sink path. Highest leverage, because that file is always-loaded context for every agent on the machine.
2. **A skill in each runtime's skills dir**, symlinked from the project repo (the pattern already in use for shared skill repos), so the knowledge loads only when relevant.
3. **Plugin packaging** where a marketplace exists (Claude Code plugins, Codex plugin `hooks.json`) so other people can install with one command.
4. **Cross-host install script**: clone the repo to the same relative path on each host, have the installer rewrite absolute paths, keep the sink host-local, and never move secrets with it.

## Verification shape per runtime

Capture a real payload from one live run (have the hook dump its input on a single trivial tool call), commit it as a fixture, and make the runtime's gate assert that fixture normalizes with zero unmapped required fields. Do this before writing the canonicalizers — the fixtures define the schema, not the other way round.
