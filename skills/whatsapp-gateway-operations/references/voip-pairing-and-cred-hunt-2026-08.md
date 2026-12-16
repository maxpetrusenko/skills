# VoIP pairing rejection + Baileys helper pitfalls (field notes 2026-08)

Session detail from wiring the Hermes WhatsApp gateway on the mini (`maxiclaw`)
for the Tantra Studio agent number +1 954-275-9666 (Tello line). The pairing
never completed; the diagnosis below is what the failure signatures mean.

## Log signatures

### 1. Stale/logged-out session

Running `node bridge.js` (no flags) against an old session:

```
🌉 WhatsApp bridge listening on port 3000 (mode: self-chat)
❌ Logged out. Delete session and restart to re-authenticate.
```

Fix: `mv ~/.hermes/whatsapp/session ~/.hermes/whatsapp/session-stale-<date>`
then `mkdir -p ~/.hermes/whatsapp/session` and re-pair. A `--pair-only`
session that sat waiting shows `close (408)` (scan timeout) in the log.

### 2. QR pairing that never lands

`--pair-json` emits `{"event":"qr","qr":"2@..."}`; the QR rotates every ~20s.
If the user's phone says "can't link new devices", check whether the log shows
any `open`/`connected` event — if only `qr` + `408` lines, the scan never
registered. Refresh + re-render the LATEST qr line (`tail -1` of the grep),
not the first one captured.

### 3. Phone-number pairing code request rejected (the VoIP tell)

Using a Baileys helper calling `sock.requestPairingCode('<digits>')`:

```
not logged in, attempting registration...
close (405) — reconnecting…
Error: Connection Failure ... noise-handler decodeFrame
```

and the `PAIRING_CODE=` line NEVER prints. WhatsApp's server refused the
pairing at the noise-handshake stage — it treats the request as fresh
registration, which VoIP numbers cannot complete. The user's phone
concurrently shows "can't link new devices". This is a number-class
limitation (Tello = VoIP), not a config or bridge bug. QR expiry also
produces "can't link", so confirm which signature you're seeing:
405-at-registration ≈ VoIP/account issue; clean 408 timeouts ≈ just expiry.

## Baileys helper ESM pitfalls

- `require('@whiskeysockets/baileys')` → `ERR_REQUIRE_ASYNC_MODULE` (ESM-only pkg).
- Helper at `/tmp/pair-code.mjs` → `ERR_MODULE_NOT_FOUND` even with correct
  imports, because ESM resolves node_modules relative to the script path, not cwd.
- Fix: `cp helper.mjs ~/.hermes/hermes-agent/scripts/whatsapp-bridge/` and run
  from there; use `import { makeWASocket, DisconnectReason, useMultiFileAuthState }`.
- Same rule for QR rendering: a `render-qr.mjs` that imports `qrcode` must live
  in the bridge dir (or use `createRequire(import.meta.url)` and require from
  the bridge's node_modules).

## Open-DM policy (all numbers may text the agent)

All of these must agree, plus no duplicate `WHATSAPP_ENABLED` lines:

- `~/.hermes/config.yaml` → `platforms.whatsapp.enabled: true`,
  `extra.dm_policy: open`, no `allow_from` entries.
- `~/.hermes/.env` → `WHATSAPP_MODE=bot`, `WHATSAPP_DM_POLICY=open`,
  `WHATSAPP_GROUP_POLICY=open`, `WHATSAPP_REQUIRE_MENTION=true`,
  single `WHATSAPP_ENABLED=true`.
- **`WHATSAPP_ALLOWED_USERS=*` in `.env` is REQUIRED for open DMs** — the Node
  bridge's `allowlist.js` treats an EMPTY allowlist as "no one allowed" and
  silently rejects every DM (`ignored: allowlist_mismatch`; `/health` still shows
  connected, `/messages` shows `[]`). Field-verified 2026-08: clearing the
  allowlist to open DMs killed ALL inbound until `*` was set and the gateway
  restarted so the bridge respawned with the new env.
  Verify after restart: `ps eww -p <bridge-pid> | tr ' ' '\n' | grep WHATSAPP_ALLOWED_USERS`.
- `GATEWAY_ALLOW_ALL_USERS=true` / `WHATSAPP_ALLOW_ALL_USERS=true` in `.env` —
  the gateway refuses to start with `open` policies without these opt-ins.

Group mention gating (`@maxsagent` / `@hermes`) still applies to groups;
`dm_policy: open` only opens DMs.

## Credential hunt across Doppler configs

`doppler secrets get ... --format json` and `--only-names` silently return
empty on the installed CLI — use `doppler secrets download -p <proj> -c <cfg>
--format json --no-file` for inventory. A token can be live (Graph API accepts
it) yet bound to an unrelated number: query
`GET https://graph.facebook.com/v25.0/{phone_id}?access_token={token}` and
read `display_phone_number` / `code_verification_status` (EXPIRED = unusable).
