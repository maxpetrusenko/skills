# Matrix auto-thread session continuity

## Trigger

Use this when a Matrix/Element room appears to "lose context" between messages, especially in ops rooms where Hermes replies in threads.

## Field-tested finding

Hermes Matrix auto-threading can make context look missing even though session persistence is working:

- `MATRIX_AUTO_THREAD=true` makes each root-level room message become a Matrix thread root.
- Hermes includes `thread_id` in the gateway session key.
- If the user sends a follow-up as a new root message instead of replying inside the existing Matrix thread, Hermes treats it as a different session.
- The symptom is a reply like "I don't see prior context" after the user says "all details are there."

## Verification pattern

1. Identify the Matrix room ID and bot identity.
2. Check whether the bot is joined to the intended room and whether the room is in `MATRIX_ALLOWED_ROOMS` / `MATRIX_FREE_RESPONSE_ROOMS`.
3. Inspect recent Matrix events for `content["m.relates_to"]`:
   - no `rel_type: m.thread` on user follow-up = root message / new thread
   - Hermes reply has `rel_type: m.thread` and `event_id` equal to the triggering root event
4. Inspect `state.db` sessions on the bot host:
   - repeated fresh Matrix sessions with `message_count` around 3 usually means each root message became a new session
   - persistence is not broken if those sessions exist

## Fix options

- User behavior fix: continue inside the existing Element thread.
- Ops-room config fix: set `MATRIX_AUTO_THREAD=false` for that bot/room so root-level messages stay in one room/user session. Restart the gateway after changing env.
- Code-level fix: decouple Matrix UI threading from Hermes session keys, so the adapter can reply in threads without making every root message a separate context lane.

## Pitfalls

- Do not misdiagnose this as `state.db`/LCM/session persistence failure until you have inspected Matrix event relations and the session table.
- Do not inspect only the local Hermes host. Matrix fleets often route a room to a different bot identity and different `HERMES_HOME`.
- `send_message(action='list')` may show friendly room/topic names that differ from project-room env aliases; verify the exact room ID.
