# Matrix Proof-of-Life Provider Gating

Use this when a Matrix fleet account is joined/connected but may not actually execute work.

## Durable lesson

Matrix membership and channel health only prove transport identity. They do not prove the agent can act. The missing layer is often the model/provider runtime, especially for OpenClaw/Codex-style agents.

## Readiness ladder

For every claimed-working bot, record separate status for:

1. Room membership: account is joined to the intended Matrix room.
2. Gateway process: host has the relevant Hermes/OpenClaw gateway running.
3. Channel health: Matrix channel reports connected.
4. Mention policy: room allowlist, bot policy, and visible mention/text pattern satisfy the plugin.
5. Runtime/model: a local one-shot agent run can reach the provider.
6. Tool execution: the agent can run a harmless command such as `hostname`.
7. Visible proof: the agent posts a unique marker reply back into the Matrix room.

Do not collapse these into a single “works” column. Report exact layer failures.

## Proof marker pattern

Ask each agent for a unique marker plus a trivial tool result:

```text
@agent Please use your terminal tool and reply in this room exactly:
MATRIX_RETRY_<HOST>_<AGENT>_<DATE> hostname=<hostname output>
```

Use a new marker for each retry so old replies cannot be mistaken for current readiness.

## OpenClaw-specific isolation

When OpenClaw Matrix is connected but does not answer:

1. Check plugin/channel state first (`openclaw channels status` and Matrix plugin logs).
2. If logs show `no-mention` / `skipping room message`, fix visible mention or room policy before touching providers.
3. Run a local smoke test (`openclaw ... --local` or the current equivalent) to isolate model/auth/quota failures from Matrix transport.
4. If local model auth/quota fails, say: “Matrix channel is healthy; action is blocked at model provider runtime.” Do not keep tweaking Matrix config.

## Reporting shape

Keep the final report operational:

- Joined accounts: list all expected accounts.
- Proven action-ready: accounts with marker replies and tool output.
- Transport-ready but runtime-blocked: accounts whose Matrix channel is connected but local model/runtime fails.
- Required human action: only the minimal re-auth/key/quota/model-rotation step.
- Evidence handles: report path, room id, marker strings, hostnames.

This avoids the common false-positive: declaring a bot ready because it joined the room or because `channels status` says connected.
