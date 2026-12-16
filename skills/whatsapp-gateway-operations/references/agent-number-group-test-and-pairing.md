# Agent-number WhatsApp pairing + group test notes

Use this reference when wiring a dedicated Hermes WhatsApp agent number for group mention workflows.

## Durable patterns

- Prefer phone-number pairing when QR scanning is unreliable or stale. A small Node/Baileys helper can request a pairing code for the agent number and write the normal multi-file auth session under `~/.hermes/whatsapp/session`.
- Treat `creds.json` as pairing proof, but not full operational proof. After pairing, verify a connected bridge/gateway with `/health` and an actual inbound/outbound test.
- Stop pair-only bridge helpers before starting the gateway bridge. A lingering `bridge.js --pair-only` process can keep printing QR codes, hold locks, or confuse the gateway readiness check.
- Remote scripts and tmux commands should set a deterministic PATH or call the Node binary via an absolute path. Do not rely on the SSH/login shell inheriting the same PATH as interactive terminals.
- If a post-pairing automation creates a WhatsApp group from the agent account, do it through an explicit Baileys helper when `wacli` does not expose group creation. Keep the helper temporary or in `scripts/` and pass only JIDs/participants as data.
- When restarting a messaging gateway after pairing, remember this is user-visible external infrastructure. If an approval/safety guard blocks process stops or gateway restarts, stop and ask for approval rather than retrying through alternate commands.

## Verification sequence

1. Confirm the gateway owner host and the intended account/agent number.
2. Verify `node`/dependencies and the bridge directory.
3. Pair into the configured session path.
4. Check `creds.json` exists and has a fresh mtime.
5. Terminate pair-only helpers and stale bridge processes deliberately.
6. Ensure env/config includes the intended mode and gates, usually:
   - `WHATSAPP_ENABLED=true`
   - `WHATSAPP_MODE=bot`
   - `WHATSAPP_ALLOWED_USERS=<Max JID/phone>`
   - `WHATSAPP_DM_POLICY=allowlist`
   - `WHATSAPP_REQUIRE_MENTION=true`
   - mention patterns for `@maxsagent` and `@hermes`
7. Restart/reload the Hermes gateway with a deterministic PATH.
8. Verify bridge `/health` reports connected.
9. Create or use an isolated test group with Max + agent number.
10. Send a unique mention prompt and verify a reply from the agent number before touching a real client/farm group.

## Pitfalls

- A script failing with `node: command not found` after pairing usually means the script environment lacked PATH, not that pairing failed. Preserve the credential proof and rerun only the post-pairing step with a deterministic PATH.
- Gateway status can report the service definition while the underlying launchd bootstrap is not actually loaded. Verify both process/listen state and bridge health.
- Do not conflate local `wacli` history/accounts with the dedicated Hermes agent-number gateway session. They may be different WhatsApp accounts.
