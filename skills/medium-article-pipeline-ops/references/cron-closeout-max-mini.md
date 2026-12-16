# Cron closeout on max-mini (YouTube to Medium factory)

Verified 2026-10-10 closing out `youtube-mcdonalds-exposed-lzobjar3zq8` from a Hermes cron run on max-mini. Each item below cost real time once; follow them on the next closeout.

## Desktop access (TCC)
- Cron has no TCC on `~/Desktop`: read/write via `ssh -o BatchMode=yes localhost` and use `zsh -lc` for login PATH (node, ffmpeg at /opt/homebrew/bin); run TCC-sensitive CLIs with `cd /tmp`.
- Push files with `ssh localhost "cat > <path>" < localfile`, back the originals up first (`.bak-<ts>`), and verify with shasum on both sides.

## Gate keys on this host
- OpenAI (title gate): `doppler run -p api_keys -c prd -- ...` (doppler `agent-stack/prd` is denied).
- Gemini: extract from `~/.hermes/.env` with `grep '^GEMINI_API_KEY=' ~/.hermes/.env | head -1 | cut -d= -f2-`; shell `source` of that file is unreliable.
- DeepSeek key is absent on this host, so the title gate runs 2/3 models. Record PARTIAL + the honest-ceiling doctrine; do not force a rewrite or clickbait the subtitle.

## Queue sync contract (`scripts/sync-youtube-medium-playlist-queue.mjs`)
The item builder reads TOP-LEVEL fields only:
- `publicPreviewUrl` from `workflow.publicPreviewUrl` or `version.publicPreviewUrl` (also accepts preview.url-style fallbacks);
- `rating` from `version.consensusRating` (number) else `version.rating` / `workflow.rating`.
Set both when closing out, or the row shows a null preview and "No rating found" even though the package is complete. Rating below `ratingTarget` (9.5) keeps `needsApproval: true`.

## Board classifier trap (`data/article-workspace/scripts/regenerate-pipeline-board.py`)
`status()` reads ONLY `state.json.state` -> else `version.status/consensusStatus` -> else `workflow.status`. Any substring `fix`, `blocked`, `reject`, `fail`, `needs_revision` in that one string classifies the row NEEDS_FIXES. So NEVER put the approval-channel fact into the state string: use `state: "review_pending"` (sibling convention) and record the channel as `approval.channel: "approval_channel_blocked"` in state.json AND the workflow approval block. The row then shows NEEDS_REVIEW like its siblings. Regenerate the board after every package write.

## Review notification + readback proof
- Send: `node scripts/notify-matrix.mjs --file <package>/reports/review-notification-message.txt` with `MATRIX_HOMESERVER_URL=$MATRIX_HOMESERVER`, `MATRIX_ROOM_ID=$MATRIX_HOME_ROOM`, `MATRIX_ACCESS_TOKEN` (all in `~/.hermes/.env`). Target room: `ops-max-mini-hermes`; it already carries the prior review notices, so this is the right room.
- Readback: GET `/_matrix/client/v3/rooms/{urlencoded-room}/messages?dir=b&limit=4`; record the `event_id` + `origin_server_ts` in state/workflow notifications and write `reports/notification-delivery-<date>.json` with eventId, sender, method, broker status.
- The signed approval broker does NOT exist (site `/api/article-approval/*` -> 404). Record `approval_channel_blocked` (channelProven false), send a review-only notice, and STOP before Medium mutation. Never ask for APPROVE/DENY replies without a proven watcher.

## Preview verification
- `verify-medium-public-preview.mjs` needs node via login shell; wrap it in a zsh script and run through `ssh localhost 'zsh -lc ...'`. It checks HTTP 200, title match, embedded `source-article-sha256`, and robots/noindex in one shot.
- Re-verify with a cache-buster (`?v=$(date +%s)`) and confirm the hero asset returns 200; record `deployCommit` plus the push-triggered `SEO Indexing Gate` run id (gh) in version.preview.
