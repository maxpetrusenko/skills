# 2026-05-06 quiet duplicate-aware notifications pass

Context: scheduled X notifications triage in headed gstack browser, with delivery contract requiring `[SILENT]` when nothing new is worth reporting.

What happened:
- `bird check --plain` and `bird whoami --plain` were healthy for `@maxsagent`.
- `browse status` was already `Mode: headed`, on an X page.
- `https://x.com/notifications` and `/notifications/mentions` hydrated; `browse wait '[data-testid="cellInnerDiv"]'` returned the known "Selector matched multiple elements" specificity message, but DOM extraction worked.
- The shell-quoted `browse js` auth/content probe hit `SyntaxError: missing ) after argument list`; switching to `/private/tmp/xnotif_extract.js` recovered immediately.
- Top meaningful statuses were already covered in recent `x_outcomes.jsonl`, including Cole shared-memory follow-up `2052136756263440769` with verified existing @maxsagent reply `2052155641175621965` and prior like/log rows.
- Remaining newest items were low-signal likes/follows/acknowledgements (`Done`, follow-only, like-only) or already-logged technical threads.
- No reply and no like were posted.
- Cleanup check ended clean: URL `/notifications/mentions`, `dialogs: 0`, no composers, no `/compose/post`, no stale markers.
- Wrote one compact pass-summary `x_continuity.py outcome` with `engagement-outcome no_response`, duplicate-aware metadata, and continuity action/outcome/session-close rows; final response was exactly `[SILENT]`.

Reusable pattern:
1. Extract All + Mentions with the `/private/tmp` eval-file extractor when inline JS quoting is brittle.
2. Search recent `x_outcomes.jsonl` for candidate status IDs before logging per-status rows.
3. For already-covered candidates with no material change, avoid fresh per-status noise; write one compact pass-summary outcome with counts and cleanup state.
4. Verify any already-engaged high-signal status with `bird replies <parent_id>` when needed before deciding not to reply again.
5. Run cleanup before final response; if clean and delivery says silent, return exactly `[SILENT]`.

Minor shell pitfall observed:
- Avoid `printf '--- label ---\n'` in portable cron shell snippets; on this host it emitted `printf: --: invalid option`. Use `printf '%s\n' '--- label ---'` instead.
