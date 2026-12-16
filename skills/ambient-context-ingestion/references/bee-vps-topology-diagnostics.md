# Bee / VPS / Matrix topology diagnostics

Use this when Max asks whether Bee is running on the Mac, VPS, or reporting through Matrix/Hermes.

## Durable topology lesson

Do not assume “Bee is logged in” on the current machine just because the Bee phone app is capturing or because a prior session logged in somewhere. Verify each layer separately:

```text
Bee wearable/app capture
  -> authenticated Bee CLI or stream client on some host
  -> SSH/pipe/webhook into VPS ingest
  -> VPS sqlite DB row
  -> DB tail/router
  -> Matrix event ID / Hermes action result
```

A live VPS DB does not prove the current Mac has Bee auth, and a running DB tail does not prove Matrix/action routing.

## Read-only proof ladder

1. Current host:
   - `command -v bee; bee --version; bee status`
   - process check for `bee stream`, `bee_hear`, `bee_wake`, `bee_db_tail`.
2. Doppler/current env:
   - list secret names only; do not print values.
   - `doppler run -- bee status` if Bee auth may come from env.
   - If no Bee-like names exist, say this Doppler project does not contain Bee creds; do not claim no creds exist globally.
3. VPS access:
   - Use the documented least-privilege key if available.
   - For root-owned `/opt/bee-hear` files, use `sudo stat` / `sudo sqlite3`; plain `[ -e ]` as an unprivileged user can falsely report missing when directory permissions block traversal.
4. VPS ingest proof:
   - Check `bee_ingest_daemon.py`, `bee_hear.db`, DB row counts, and recent row metadata without dumping transcript text.
5. Routing proof:
   - Inspect whether the tail/router code actually sends Matrix/Hermes actions.
   - `bee_db_tail.py` that only prints JSON to stdout is not an action router.
   - Require `matrix_event_id` or visible room confirmation before claiming reporting/action routing is alive.

## Common diagnostic trap

If recent `bee_events` rows exist but `matrix_sent_at` is stale or null, the broken link is downstream of ingest: tail/router/Matrix/Hermes action delivery. Do not relabel that as a Bee capture problem unless `bee now` / stream / DB rows are also stale.

## Privacy rule

For ambient transcripts, prefer row metadata: id, received_at, event_type, text length, conversation prefix, matrix_sent flag. Do not raw-dump transcript text unless Max explicitly asks for that bounded time window.
