# TantraStudio WhatsApp reply agent loop (max-mini)

The client-facing reply agent for the business WhatsApp number runs on **max-mini**,
not inside Hermes. Operate and debug it there.

## Control topology (who actually runs it)
- **launchd** job `com.tantra.whatsapp-sync` (KeepAlive) runs
  `~/.hermes/scripts/tantra_whatsapp_sync_supervisor.sh`, which `exec`s
  `wacli --events sync --follow` — the persistent connection that owns the store LOCK.
- **crontab** line, every minute, runs `~/.hermes/scripts/wa-cli-loop.sh`
  (poll -> classify -> reply).
- Reply decisions are deterministic shell + Python (`wa_pipeline.py`,
  `tantra_whatsapp_*.py`); the talk-to-client lane LLM-drafts using the API key in
  `~/.hermes/.env`.
- Everything sits under `~/.hermes/` only because of host convention — Hermes the
  framework does NOT drive replies. Do not look for a Hermes cron/agent that answers.
- Live surfaces: `~/.hermes/logs/wa-cli-loop.log` (the loop's own log),
  `~/.hermes/logs/wa-cli-loop-cron.log` (crontab stdout/stderr redirect), and the
  launchd err log for the supervisor.

## Pitfall — wacli JSON key case is inconsistent; read BOTH
- `wacli chats list --json` (0.17.1) returns LOWERCASE keys: `jid`, `kind`, `name`.
- `wacli messages list --json` returns UPPERCASE keys: `MsgID`, `Text`, `FromMe`,
  `Timestamp`, `MediaType`.
- A parser that reads only one case silently drops everything: reading
  `c.get("JID")` / `c.get("Kind")` from `chats list` yields empty -> the loop logs
  `poll: no inbound chats` forever and never replies. Always read both
  (`c.get("jid") or c.get("JID")`).
- Symptom to recognise: agent is `AUTHENTICATED true` and connected, but logs
  `no inbound chats` every cycle while the store holds real, unanswered inbound
  messages. Confirm by piping a real `wacli chats list --json` through the parser and
  checking it returns JIDs before trusting "no inbound chats".

## Pitfall — `--dry-run` consumes the candidates (it is not a preview)
`wa-cli-loop.sh --dry-run` marks every candidate `sent` in the STATE file and skips
only the network send — so that backlog is permanently consumed and the later live
run will not send it. To preview, replicate the candidate enumeration read-only
instead of running the real loop.

## Pitfall — fixing detection replays the whole backlog at real clients
Repairing inbound detection makes the loop process every unanswered candidate in the
lookback window (24h) on the very next cycle — real sends to real clients, including
non-Tantra threads. Before enabling, enumerate the candidates and confirm scope with
Max. A bare greeting often routes to `PENDING-OWNER` (no auto-send); to get a real
reply for an end-to-end test, send a message with clear intent.

## Deploy to max-mini
- ssh alias `max-mini`; files live in `~/.hermes/scripts/`.
- **Back up and check drift before overwriting.** `cp f f.bak-<stamp>`, then
  `diff <(git show HEAD:scripts/f) <(ssh max-mini cat ~/.hermes/scripts/f)`. If the
  deployed file drifts from git, ADD your change to the deployed file (append/insert)
  — overwriting with the repo version reverts live-only logic that was never committed.
  Then `scp` and `sha256sum` both sides to confirm identical.
- Behaviour knobs live in `~/.hermes/wa-cli-loop.env` (sourced at the top of
  `wa-cli-loop.sh`, same pattern as `~/.hermes/.env`). The crontab line hardcodes
  `TANTRA_WORKFLOW_ADAPTER=dry-run`; an env-file override (empty value) is the
  supported way to neutralise it. Do not fight the crontab — editing/reinstalling it
  also fails there.
- `wacli` must be a current client; an outdated one is rejected at connect with
  `Client outdated (405)`. If a host only has an old binary, copy the working one
  from max-mini.

## Identifying which account a wacli store belongs to
`wacli auth status` / `wacli doctor` reporting not-authenticated means the session is
not currently connected — it does NOT mean the store is empty or that no identity
exists. The store may still hold a specific account's data (re-linkable later). To
find whose store it is, read the session DB directly: `whatsmeow_device.jid` (the
linked account), `whatsmeow_lid_map` (lid -> phone), and the `contacts`/`chats`
tables. A `~/.wacli` store that is not the business number is a personal/secondary
account — inspect it before concluding the fleet has no second send-capable identity,
and note that a logged-out session is a re-link away from working, not a dead end.

## Pairing a send-from identity (read a wacli auth QR from a CLI)
To send as a number other than the business one, you must link a wacli store to it.
- `wacli auth --store <dir>` prints the pairing QR as half-block ASCII
  (`█` full, `▀` upper, `▄` lower, space) and ROTATES it roughly every 50s, so any
  saved screenshot goes stale — scan the live image.
- Render it: each char = 1 module wide x 2 module rows (upper/lower half), but
  INVERT polarity (the block char corresponds to the LIGHT module) or it will not scan.
- Verify the render decodes before handing it to anyone:
  `uv run --with opencv-python-headless python3 -c 'import cv2;print(cv2.QRCodeDetector().detectAndDecode(cv2.imread("qr.png"))[0])'`
  — expect a `https://wa.me/settings/linked_devices#...` payload.
- Because it rotates, keep a background refresher that re-extracts the latest block
  and re-renders the PNG every few seconds so whoever opens it scans a valid code.
- `wacli send text --store <store> --to <n> --message "..."` refuses sending to the
  linked account itself — you cannot self-test a lane from the same store.
