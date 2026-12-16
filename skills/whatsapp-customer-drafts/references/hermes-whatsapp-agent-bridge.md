# WhatsApp Hermes agent bridge setup notes

Use when wiring Hermes to reply from a dedicated WhatsApp agent number in Max's test/group workflows.

## Durable pattern

1. Keep Max's personal WhatsApp identity separate from the agent identity. The desired test outcome is: messages in a test group are answered by the dedicated agent phone number, not by Max's account.
2. Prefer an isolated test group first. Add Max + the agent number, verify @mention routing, then expand to real groups.
3. Gate group-command execution by sender JID, not display name or group membership. Treat display names as cosmetic.
4. Use local `wacli` for message/search/group context when available, but remember that WhatsApp Desktop's linked session is not automatically reusable by Baileys/wacli. Headless bridge auth still needs its own linked-device session.
5. On worker Macs, non-interactive shells may have a different PATH. Use absolute paths for Node and `wacli` in launchd/tmux/scripts when verifying or restarting gateway pieces.
6. For Baileys phone-number pairing, launch from the bridge directory where `node_modules` are installed, and set a unique browser/device label so stale linked-device entries are easy to identify.
7. If pairing says already linked, ask Max to remove stale linked devices with old Hermes/Chrome/Mac-mini labels, then generate a fresh code. Do not keep reusing the same confused session.
8. After pairing, verify in this order:
   - creds/session files exist
   - gateway process starts cleanly
   - WhatsApp adapter reports connected/authenticated
   - `wacli` or bridge can see the target test group
   - a real @mention in the test group gets one reply from the agent number

## Safety defaults

- Diagnostic fleet ops are okay; destructive changes, public sends, credential changes, and real WhatsApp writes still need explicit scope or user direction.
- Keep final status terse: what was changed, current pairing/test status, exact next code/action if user must do something.
