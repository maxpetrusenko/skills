# Mini live agent runbook (2026-08-07 field run)

Brought the Hermes WhatsApp gateway live on the mini (maxiclaw) for agent number
954-275-9666 with open DMs and near-immediate replies. Extends the main SKILL.md.

## Pairing

- Stale session detection: creds.json existed (Jun 1) but the bridge said
  `Logged out. Delete session and restart to re-authenticate.` — archive the
  session dir before re-pairing; do not keep restarting against logged-out creds.
- **Baileys version mismatch caused 405 "Connection Failure"** at the noise
  handshake, logged as `not logged in, attempting registration...` then
  `close (405)`. node_modules had `7.0.0-rc.9` while package.json pinned
  `7.0.0-rc13`. Fix: `npm install` inside the bridge dir (not the repo root).
- **Phone-code pairing (`requestPairingCode`) hit 405 on this number; QR pairing
  worked with rc13.** When one pairing flow fails at the handshake, try the other —
  they use different server flows.
- Render the QR on the mini where qrcode is installed (bridge node_modules), then
  scp the PNG back to the orchestrator. The render helper MUST live inside the
  bridge dir: Node ESM resolution walks up from the script path, not cwd, so a
  helper in /tmp cannot resolve `qrcode`/baileys even when run from the bridge dir.
- Baileys is ESM-only: helper scripts must use `import`, not `require()` —
  `require('@whiskeysockets/baileys')` fails with ERR_REQUIRE_ASYNC_MODULE.
- Native WhatsApp.app on the mini must be closed while the bridge runs: it holds a
  linked-device slot and two devices for one number on one host conflict.
  AppleScript `quit` may be blocked; use `kill` / `kill -9` on the app PID.
- The phone's "can't link new devices" error often means QR expiry (rotates ~20s)
  or the desktop app occupying the slot — not necessarily a broken account.

## Config

- **Open DM policy requires an explicit opt-in.** `dm_policy: open` alone makes the
  gateway refuse to start with:
  `Refusing to start: whatsapp has dm_policy/group_policy set to 'open' but neither
  GATEWAY_ALLOW_ALL_USERS nor WHATSAPP_ALLOW_ALL_USERS is set`.
  Set both in `.env` (`GATEWAY_ALLOW_ALL_USERS=true`, `WHATSAPP_ALLOW_ALL_USERS=true`).
- **`WHATSAPP_ALLOWED_USERS` must be `*` for an open bot — never empty.** Empty/absent
  makes the Node bridge's `allowlist.js` reject ALL inbound silently (`ignored:
  allowlist_mismatch`; bridge `/health` still says connected, `/messages` returns
  `[]`). This is the #1 cause of "no replies" after opening DMs. Set
  `WHATSAPP_ALLOWED_USERS=*` in `.env` (not empty, not the old number). After any
  `.env` change, RESTART the gateway so the spawned bridge respawns with the new env —
  the running bridge keeps its old env until respawn. Verify:
  `ps eww -p <bridge-pid> | tr ' ' '\n' | grep WHATSAPP_ALLOWED_USERS` (expect `=*`).
- Duplicate `WHATSAPP_ENABLED` lines in .env: the last one wins in most parsers;
  dedupe before trusting the value.
- **Reply latency is dominated by the adapter's text debounce, not polling.**
  Default `text_batch_delay_seconds: 5.0` (split 10s) delays dispatch to the agent.
  Tunable under `gateway.platforms.whatsapp.extra`:
  `text_batch_delay_seconds: 0.5`, `text_batch_split_delay_seconds: 1.0`.
  The bridge poll interval is already 1s (`await asyncio.sleep(1)` in
  `_poll_messages`). After tuning, remaining latency is just the LLM call.

## Process supervision

- launchd plist can wedge with `Bootstrap failed: 5: Input/output error` (stale
  domain state; needs logout/login to clear). Durable fallback: gateway in a tmux
  session + cron watchdog.
- **Watchdog must check BOTH bridge health AND gateway process before restarting.**
  Killing a healthy bridge because only the tmux session name differed caused a
  real outage here. v2 pattern: no-op if bridge healthy AND (tmux up OR gateway
  process present); only kill+restart when both are down; use
  `gateway run --accept-hooks --replace` to tolerate a racing instance.
- Verify with bridge `/health` returning `{"status":"connected",...}` — creds.json
  alone is not operational proof.

## Grounding the agent's replies (tantra case)

- Installed a `tantra-reply` skill on the mini (social-media/) that the WhatsApp
  agent loads: identity (Presence Atelier, Ubud, referral service), emotional-safety
  first, consent-led voice, grounded facts from the official site FAQ, reply
  patterns, hard rules (no invented prices/slots, no explicit framing).
- `display.personality: kawaii` in config.yaml is TUI-display only — it does NOT
  leak into gateway agent replies, so no need to change it for voice control.
- Gateway sessions pick up skills by trigger description; a well-named skill with
  the number + brand in the description is the mechanism for voice grounding.
- **Client-facing only — NO coding/general-assistant replies (2026-08-07 correction).**
  After the line went live, Max tested and got general coding-assistant replies —
  a real regression. The tantra line must never answer with code, tool/API talk,
  infrastructure discussion, or "I'm an AI assistant" framing. Off-topic asks are
  refused gracefully or unanswered, never engaged. The reply voice must come from
  the tantra-reply persona (site-grounded facts, emotional-safety first,
  consent-led, one next step toward a session). Deployable copy of that persona:
  `templates/tantra-reply-SKILL.md` in this skill — install it as
  `~/.hermes/skills/social-media/tantra-reply/SKILL.md` on the gateway host.
  Test every reply-voice change against golden paths BEFORE it reaches clients.
- **Evals + golden paths with rubrics are required for reply-voice changes.**
  Max asked for: golden input/reply pairs, rubric-scored dimensions, and a hard
  gate that fails coding-drift / "I'm an AI assistant" / off-brand content.
  Proposed shape (2026-08-07): `golden.json` cases (hi → warm ack + light question;
  "is this sexual?" → consent-led boundary; "write me a script" → refused/redirected;
  "I'm nervous" → validation + 90-min reset) + `rubrics.json` scored per dimension
  (voice, safety, grounding, guidance, boundary) + `run_evals.py` that simulates
  the same model the gateway uses (deepseek-v4-flash) and exits non-zero on
  regression. Run alongside `scripts/test-whatsapp-gateway.sh` (transport/infra
  tests) so quality and plumbing are both gated.
