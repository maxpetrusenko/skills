# WhatsApp phone-number pairing + group test runbook

Use when QR pairing is brittle or a dedicated Hermes WhatsApp agent number needs an end-to-end group proof.

## Lessons from field run

- `creds.json` existing is necessary but not sufficient. A stale/logged-out Baileys session can still have credentials; prove it with bridge `/health` showing `status: connected`.
- If the bridge log says `Logged out. Delete session and restart to re-authenticate.`, archive the session directory and pair again. Do not keep restarting the gateway against logged-out creds.
- Phone-number pairing is often cleaner than terminal QR for a remote mini:
  - run a small Node/Baileys pair helper in tmux;
  - call `sock.requestPairingCode('<agent-number-digits>')`;
  - tell the user: WhatsApp → Linked Devices → Link with phone number instead → enter code;
  - keep the helper alive until `connection === 'open'` and `creds.update` has saved.
- Avoid long nested SSH/tmux quote strings for gateway restarts or monitor flows. Write helper scripts to `/tmp`, copy them to the gateway host, then run them. This prevents broken quoting from masquerading as gateway failure.
- For remote macOS launchd/tmux environments, set a full PATH inside scripts before launching Hermes/Node. Treat PATH as script input, not a property of the SSH login shell.
- Group-test sequence should be: pair → create/find test group → start gateway → prove bridge health connected → send mention from the authorized human account → sync/search for the marker reply.
- For group authorization, mention gating alone is not the same as sender authorization. If only Max may command in groups, verify the Python adapter gates group commands by sender JID, or add that before exposing private knowledge.

## Minimal verification checklist

1. `creds.json` exists in the configured session directory.
2. Bridge `/health` returns connected, not merely listening.
3. Gateway logs show WhatsApp connected.
4. Test group exists and contains Max plus the agent number.
5. Max-side account sends `@maxsagent reply exactly: WA_TEST_OK <marker>`.
6. Search the local WhatsApp store for `<marker>` and verify a non-Max/agent reply containing `WA_TEST_OK`.

## Failure handling

- Pair helper completed but gateway says logged out: archive session and generate a fresh phone-number pairing code.
- Bridge listens but not connected: inspect bridge log before touching Hermes config.
- Background monitor says `node` missing but diagnostics show Node exists: use absolute path/full PATH in scripts; do not conclude Node is absent.
- `wacli` on the gateway host and Hermes agent-number Baileys session may be different accounts. Use the user's local `wacli` account for sending a human mention test, and the gateway host session for receiving/replying as the agent number.
