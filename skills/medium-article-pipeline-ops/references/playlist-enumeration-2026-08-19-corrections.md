# Playlist enumeration + batch dispatch corrections (2026-08-19)

Session corrections to `playlist-enumeration-and-batch-dispatch.md` after a live playlist
reconciliation (15 videos in RSS vs 23 in yt-dlp; user asked "were they generated?" for the
new additions). The earlier reference is still valid for its core recipes; these four points
override it where they conflict.

## 1. YouTube playlist RSS lags FAR beyond "a few minutes" — yt-dlp is the truth

2026-08-19: `https://www.youtube.com/feeds/videos.xml?playlist_id=PLOgmJw9hZGS8` returned 15
entries while `/opt/homebrew/bin/yt-dlp --flat-playlist -J` returned 23. The RSS was missing
8 of the newest additions — including three articles already generated and scheduled. The
"lag by a few minutes but reliable for batch reconciliation" claim is WRONG. Always use:

```bash
/opt/homebrew/bin/yt-dlp --flat-playlist -J "https://www.youtube.com/playlist?list=PLOgmJw9hZGS8"
```

(yt-dlp lives on the MAIN Mac at /opt/homebrew/bin/yt-dlp.) Parse the JSON entries: id, title,
channel/uploader. Use RSS only when yt-dlp is absent. When the user says "I added videos to
the list", the RSS may not show them at all — enumerate with yt-dlp before answering.

## 2. Batch dispatch limit is 2, not 3 — dispatch 2+2+1, never N in one call

`delegation.max_concurrent_children` is now **2** (was 3; verified via `hermes config get`).
delegate_task REJECTS a single call with more tasks than the limit:
"Too many tasks: 5 provided, but max_concurrent_children is 2." Split into separate
delegate_task calls of ≤2 each (2 + 2 + 1 for five videos).

Also confirmed: `delegation.child_timeout_seconds = 1800`, `delegation.max_iterations = 100`.
When the pool is at capacity, a single-task delegate_task call runs SYNCHRONOUSLY and its
result returns in the dispatch response (observed with the fusion-reactor worker) — that
blocks the session, so keep batches ≤2 and let them land before the next dispatch.

## 3. node is NOT on PATH in non-interactive mini ssh — same trap as claude

`/usr/local/bin/node` exists on the mini (v24.14.1) but bare `node` → `zsh: command not
found: node` (exit 127) in `ssh mini '...'` non-interactive shells. A worker following the
exporter recipe with plain `node` dies at the export step and strands the package at draft
stage with version.json saying preview_deployed_waiting... never reached. Always
`export PATH="/usr/local/bin:$PATH"` first (or call `/usr/local/bin/node`) before running
node/npm/claude on the mini over ssh. Continuation worker must be told: check package state
first, do NOT redo the transcript/draft.

## 4. `ssh mini` timeout → check `tailscale status`; fix is `tailscale up`

2026-08-19 the mini appeared dead: `ssh: connect to host 100.121.158.120 port 22: Operation
timed out`, ping 100% loss. `tailscale status` said "Tailscale is stopped." — the mini was
fine; the main Mac's tailscale daemon had stopped. `tailscale up` (warns about client/server
version mismatch — harmless, still connects) restored the route immediately. Before declaring
the mini unreachable or an article package missing, run `tailscale status` and `tailscale up`.

## 5. Enumerate deployed previews via GitHub API — works even when mini is down

For "was this video generated?" checks, the fastest ground truth without SSH:

```bash
gh api "repos/appDevelopment-tech/maxpetrusenko.com/contents/nextjs/public/medium?ref=main" --jq '.[].name'
```

Returns every generated preview slug on origin/main (40 dirs observed 2026-08-19). The local
main-Mac checkout is often stale (only 4 youtube slugs vs 40 on origin), so origin/main is
the truth. Then verify each candidate live: HTTP 200 + title + unique body fragment + image
count + "This page does not exist" absent (the 404 shell also returns 200 with the SEO title).
