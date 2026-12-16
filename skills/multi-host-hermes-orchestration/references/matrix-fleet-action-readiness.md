# Matrix fleet action readiness

Use this when Max asks whether Matrix fleet agents “joined”, “reply”, or “take action once asked”. Membership and action readiness are different gates.

## Readiness ladder

1. Account exists and credentials are present without printing secrets.
2. Account is joined to the expected room(s), verified by Matrix membership API or room state.
3. A gateway/runtime is actually running behind that Matrix account.
4. The channel adapter is connected and allowed to receive room traffic.
5. Mention/allowlist policy permits the triggering sender and room.
6. The agent runtime can execute a tool and send a final reply.
7. A proof message is visible in the same room, not just in local logs.

Report each account at the highest proven rung. Do not say “they can act” from membership alone.

## Field-tested notes from 2026-05-16

Expected project room:

- `#project-hermes-agent`
- room ID: `!AytqrNaQSnXRbYEeeA:matrix.maxpetrusenko.com`

Accounts verified joined in the fleet room:

- `@maxiclaw-hermes:matrix.maxpetrusenko.com`
- `@maxiclaw-openclaw:matrix.maxpetrusenko.com`
- `@uniclaw-hermes:matrix.maxpetrusenko.com`
- `@uniclaw-openclaw:matrix.maxpetrusenko.com`
- `@contabo-hermes:matrix.maxpetrusenko.com`

Hermes proof pattern:

- Send a Matrix room message that asks the target to use a tool, e.g. run `hostname`, then reply with a unique marker.
- Poll recent room messages and require a response from the target user ID containing the marker.
- A proven example reply was `MATRIX_OK_UNICLAW_2 hostname=uniclaw` from `@uniclaw-hermes:matrix.maxpetrusenko.com`.

OpenClaw Matrix plugin setup pattern:

1. Install the plugin on the host:
   `openclaw plugins install @openclaw/matrix`
2. Configure `channels.matrix` in `~/.openclaw/openclaw.json` with:
   - `enabled: true`
   - `homeserver`
   - `userId`
   - `accessToken`
   - `groupPolicy: "allowlist"`
   - `groups.<roomId>.requireMention: true`
   - `allowBots: "mentions"`
   - strict `groupAllowFrom` / per-room `users`
3. Restart OpenClaw gateway.
4. Verify with `openclaw channels status` before any proof test.

OpenClaw Matrix mention pitfall:

- Plain Matrix API `m.mentions.user_ids` may not be enough for OpenClaw room-trigger detection.
- The Matrix plugin checks for a visible mention label/formatted mention or text mention patterns; otherwise it logs `skipping room message` with reason `no-mention`.
- In bot-to-bot rooms, keep `allowBots: "mentions"` and send a visible mention (`@bot:server` or formatted `matrix.to` mention) plus a unique marker. If it still skips, inspect the plugin logs before concluding the agent cannot run.

Runtime proof pitfalls:

- A channel can be `connected/healthy` while the model runtime cannot complete a turn because auth needs refresh. The fix is to re-auth the model provider on that host, then re-run the proof marker.
- A run can start but stall. Treat `stalled_agent_run` as “runtime accepted the Matrix trigger but did not finish”; clear/restart the stuck session and re-run the marker.
- Do not record missing packages, transient sync aborts, or stale credentials as durable negative facts. Capture the repair step and the readiness ladder instead.

## Reporting format

Use short operational status:

- Joined: list accounts and rooms.
- Replies/action proof: list exact marker replies by account.
- Connected but not proven: list accounts with the reason, e.g. channel healthy but model auth pending, run stalled, mention policy skipped.
- Next hardening step: one or two concrete repairs, then a re-run of the proof test.
