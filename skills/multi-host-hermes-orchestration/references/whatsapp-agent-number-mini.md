# WhatsApp agent number on mini

Session-derived reference for connecting Hermes to WhatsApp as a separate bot number on Max's fleet.

## Durable fact

Max wants the Hermes/agent WhatsApp account to be the separate number `+1 (954) 275-9666`, authorized on the Mac mini (`maxiclaw`) rather than on the MBP orchestrator.

## Ownership model

- MBP/local Hermes remains orchestrator/control plane.
- Mac mini / `maxiclaw` owns the active WhatsApp gateway session.
- Do not run the same WhatsApp linked-device session from multiple Hermes gateways.
- Use existing host-local permissions. Do not copy OAuth/browser/session secrets between machines without explicit confirmation.

## Safe rollout policy

Start narrow:

1. Separate bot number mode: `WHATSAPP_MODE=bot`.
2. DMs allowlisted to Max's phone first.
3. Groups disabled or mention/reply-only by default.
4. Add explicit free-response groups only after proof and user approval.
5. Treat outbound WhatsApp sends as external actions requiring the usual send confirmation unless Max has created a narrower autonomous workflow for that chat.

## Pairing flow

From MBP:

```bash
ssh -t maxiclaw 'zsh -lc "hermes whatsapp"'
```

Choose separate bot number. Scan the QR from WhatsApp/WhatsApp Business logged into `+1 (954) 275-9666`:

```text
Settings → Linked Devices → Link a Device
```

After pairing:

```bash
ssh maxiclaw 'zsh -lc "hermes gateway start && hermes gateway status"'
```

Then send a proof message to the agent number and verify Hermes replies. If gateway status shows a stale launchd service, `hermes gateway start` should refresh/load it after pairing.

## Preflight checks used

On mini, check without printing secrets:

```bash
ssh maxiclaw 'zsh -lc "hermes --version; hermes gateway status; command -v node; command -v npm; test -f ~/.hermes/whatsapp/session/creds.json && echo paired || echo missing-session"'
```

Expected prerequisites:

- Hermes installed on mini.
- Node/npm available.
- `scripts/whatsapp-bridge/bridge.js` exists.
- bridge `node_modules` installed.
- `~/.hermes/whatsapp/session/creds.json` exists after successful pairing.

## Chat analysis vs action

Hermes can analyze connected chats once the platform adapter can read them. Acting is a separate policy question:

- Read/analyze: broad once authorized and scoped.
- Draft: safe default for relationship-sensitive chats.
- Send/post/action: explicit confirmation unless a chat-specific autonomous policy exists.

Historical backlog is platform-dependent. WhatsApp gateway reliably sees new messages after pairing; old history may require `wacli`, bridge store, or separate import depending on what is available on that host.
