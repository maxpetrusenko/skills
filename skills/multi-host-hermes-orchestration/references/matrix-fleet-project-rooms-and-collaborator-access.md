# Matrix fleet project rooms and collaborator access

Use this when Max asks to make Hermes/OpenClaw visible across machines, create project-specific notification channels, or onboard a collaborator to a subset of fleet agents.

## Pattern

1. Keep public registration disabled on the Matrix homeserver.
   - Pre-create human and bot accounts with Synapse `register_new_matrix_user`.
   - Tell humans to use Element **Sign in**, not Create account.

2. Separate accounts by host/runtime, not one global bot account.
   - `@maxiclaw-hermes:<server>`
   - `@maxiclaw-openclaw:<server>`
   - `@uniclaw-hermes:<server>`
   - `@uniclaw-openclaw:<server>`
   - `@contabo-hermes:<server>`
   This makes room membership and future revocation simple.

3. Create private rooms at two levels.
   - Ops rooms: one per host/runtime, e.g. `#ops-uniclaw-hermes:<server>`.
   - Project rooms: one per active project, e.g. `#project-healthbuddy-shizhen:<server>`.

4. Apply least-privilege collaborator membership.
   - For a collaborator who should see only uniclaw Hermes/OpenClaw and Contabo, invite/join them only to those ops rooms.
   - Do not add them to every project room by default.

5. Store secrets and room maps separately.
   - Passwords/tokens: `~/.hermes/secrets/matrix-fleet.env` and, if needed, `~/.openclaw/secrets/matrix-fleet.env`.
   - Room IDs: `~/.hermes/state/matrix/project-rooms.json` plus a non-password env file such as `~/.hermes/secrets/matrix-project-rooms.env`.
   - Sync only to hosts/runtimes that need them.

6. Join bot accounts to their rooms immediately.
   - Invites alone are not enough for unattended agents.
   - Use each bot account's access token to call `POST /_matrix/client/v3/join/{roomIdOrAlias}`.

## Synapse account creation

Inside the Synapse container:

```bash
docker cp /tmp/password-file hermes-matrix-synapse:/tmp/pass-user
docker exec hermes-matrix-synapse register_new_matrix_user \
  --exists-ok --no-admin \
  -u user-localpart \
  --password-file /tmp/pass-user \
  -c /data/homeserver.yaml \
  http://localhost:8008
docker exec hermes-matrix-synapse rm -f /tmp/pass-user
```

Then login via the Matrix client API to get an access token for bot automation.

## Room creation shape

Use the primary Hermes/Max bot token to create private rooms:

```json
{
  "visibility": "private",
  "room_alias_name": "ops-uniclaw-hermes",
  "name": "Ops · uniclaw Hermes",
  "preset": "private_chat",
  "invite": ["@max:server", "@uniclaw-hermes:server", "@collaborator:server"],
  "initial_state": [
    {"type": "m.room.topic", "state_key": "", "content": {"topic": "Hermes/OpenClaw operational channel"}}
  ]
}
```

Use `GET /_matrix/client/v3/directory/room/%23alias:server` first so reruns are idempotent.

## Direct VPS access for collaborators

For direct Contabo/VPS access, do not enable password SSH.

Default safe setup:

```bash
adduser --disabled-password --gecos 'Name' username
usermod -L username || true
install -d -m 700 -o username -g username /home/username/.ssh
install -m 600 -o username -g username /dev/null /home/username/.ssh/authorized_keys
```

Activation requires the collaborator's public SSH key. Add least-privilege sudo only after Max confirms the required scope.

## Communication rule

Do not email raw Matrix passwords or VPS credentials. If email access is not already authenticated, prepare onboarding instructions and have Max send the password out-of-band (Signal, phone, 1Password, etc.).

## Matrix-first agent ecosystem correction

When Max asks for an agent ecosystem or multi-agent coordination surface and Matrix is already running, default to Matrix-first instead of proposing Slack + Discord + Matrix in parallel. Slack and Discord are later adapters only when a real external/community constraint exists.

Minimal private ecosystem shape:

- Matrix = private human/agent coordination, approvals, concise status, room-scoped handoff.
- Linear = durable task object and task lifecycle.
- GitHub = code artifact, branch/PR/CI/review trail.
- Small event ledger = agent run state, approvals, artifacts, verification, memory/playbook proposals.

Do not create a large platform taxonomy on day one. Use one shared Matrix agent coordination room plus existing per-runtime ops rooms and active project rooms.

Field-tested correction from 2026-05-16:

- User rejected Slack+Discord+Matrix sprawl as overbuilt because Matrix was already set up.
- Verify actual bot membership before claiming agents are invited; Hermes bots may be joined while OpenClaw bots are not.
- Invites alone are insufficient for unattended agents. For each bot account, call invite if needed, then call `POST /_matrix/client/v3/join/{roomIdOrAlias}` using that bot's token.
- A good shared coordination room is `project-hermes-agent`; after joining, send one concise proof message from a bot account and record the event ID.
- Keep Discord for public AI Lab/community only, sandboxed and triage-only. Keep Slack for future collaborators/clients only if they already live there.

## Verification

- Matrix versions endpoint responds.
- Each created alias resolves to a room ID.
- Human/collaborator membership is `invite` or `join` only for intended rooms.
- Bot accounts have `join` membership for their operational rooms and any shared coordination room they are expected to use.
- Shared coordination room has a visible proof message after fleet bots join.
- Secret files exist on each target host with `0600` permissions.
- VPS collaborator account exists, has an empty/known `authorized_keys`, and password login is locked.
