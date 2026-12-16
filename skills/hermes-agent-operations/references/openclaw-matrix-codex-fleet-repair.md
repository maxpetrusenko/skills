# OpenClaw Matrix + Codex fleet repair

Session-derived operational note for Max's Hermes/OpenClaw fleet work. Use for macOS remote hosts such as `maxiclaw` and `uniclaw` when Matrix rooms are joined but bots do not reply, or when OpenClaw/Codex-backed agent runs fail with stale OAuth refresh errors.

## Trigger symptoms

- OpenClaw gateway is reachable and Matrix channel shows healthy, but a Matrix mention produces no visible reply.
- `openclaw models auth list --provider openai-codex` shows a profile, but agent runs fail with `OAuth token refresh failed` / `refresh token has already been used`.
- Codex CLI on one host works while OpenClaw embedded/runtime auth still fails.
- `openclaw models status` may report `missingProvidersInUse: openai-codex` even after the external `~/.codex/auth.json` profile works. Treat that status as a warning until a real generation smoke test confirms or denies failure.
- Mentions in Matrix plain text may not wake OpenClaw reliably; formatted Matrix mentions with `m.mentions.user_ids` are more reliable for proof tests.

## Safe repair sequence

1. Load the bundled `hermes-agent` skill first for current Hermes/OpenClaw CLI facts, then use this field note as the operational addendum.
2. Inspect before changing:
   - `openclaw channels status`
   - `openclaw models auth list --provider openai-codex`
   - `openclaw models status --json`
   - `codex --version`
   - `codex exec --sandbox read-only "Reply exactly CODEX_SMOKE_OK_$(hostname) and do not edit files."`
3. If Codex CLI fails because the model is unsupported or requires a newer CLI, update Codex CLI first:
   ```bash
   npm install -g @openai/codex@latest
   codex --version
   ```
4. If OpenClaw has stale persisted `openai-codex` OAuth profiles, back up and remove only those entries from each `~/.openclaw/agents/*/agent/auth-profiles.json`, and clear related `openai-codex` state from `auth-state.json`. Do not print token values.
5. If using Max's current local Codex login as the source of truth, copy `~/.codex/auth.json` to the remote host with mode `600`, then rerun the Codex CLI smoke test on the remote.
6. Restart OpenClaw gateway after auth/profile changes:
   ```bash
   openclaw gateway restart
   sleep 5
   openclaw channels status
   openclaw models auth list --provider openai-codex
   ```
7. Verify with real generation, not status alone:
   ```bash
   TMP=$(mktemp -d)
   cd "$TMP"
   git init -q
   codex exec --sandbox read-only "Reply exactly CODEX_READY_$(hostname) and do not edit files."
   ```

## Matrix proof testing pattern

Use Matrix client API proof messages when checking all rooms. Avoid relying on plain `@user` body text alone. Send both:

- `format: org.matrix.custom.html`
- `formatted_body` with a Matrix link to the user
- `m.mentions: { user_ids: ["@bot:server"] }`

Then poll recent room messages for the marker and bot sender. A proof should use a unique marker and ask for a tiny deterministic reply, e.g.:

```text
MATRIX_HERMES_PROJECT_PROOF_<timestamp>
Reply exactly: 👀 <marker> room="<room name>"
```

Use separate one-bot direct proof messages when a multi-bot mention produces partial replies. Multi-bot mentions can cause only one agent to respond or one agent to be busy while another succeeds.

## Interpreting results

- `👀` replies prove mention routing and first progress emoji delivery.
- If the bot sends progress/status but never finalizes, inspect the session file and gateway logs for a stuck generation run.
- If an OpenClaw bot ignores an ops-room proof but `channels status` is healthy, restart its gateway and retest with formatted `m.mentions`.
- If a Hermes reply says `Response formatting failed, plain text`, Matrix delivery still worked; record it as a formatting bug, not routing failure.
- A successful Codex CLI smoke test plus a Matrix proof reply is stronger evidence than `openclaw models status` when the status view does not recognize external Codex auth.

## Redaction rules

Never persist or print raw Matrix access tokens, OpenAI/Codex refresh tokens, API keys, or auth JSON contents. When showing command output, redact token-like fields before saving or reporting.
