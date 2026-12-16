# Max-mini factory delivery lane (verified 2026-10-11)

Closure chain proven end to end for the youtube->medium cron factory on max-mini:
export -> worktree push -> SEO gate -> Cloudflare fallback deploy -> external
verify -> Matrix notify -> records/queue/board. No step below requires a headed
browser; that is only needed for the (approval-gated) Medium mutation phase.

## Remote command rules (Hermes cron -> `ssh localhost`)

- Plain `ssh localhost '...'` runs a NON-login shell: node/yt-dlp/gh are NOT on
  PATH. Use absolute paths (`/usr/local/bin/node`,
  `/Users/maxsmacmini/.local/bin/gh`) or export PATH first.
- Do NOT wrap remote commands in `zsh -lc "..."` inside a single-quoted ssh
  argument: `$(...)` and `$VAR` expand at the OUTER layer (wrong env, shell-init
  noise) and single quotes cannot nest. Plain ssh expands `$VAR`/`$(...)` at
  level 1 in execution order, which is what you want; keep the command free of
  single quotes (use `grep -e pat1 -e pat2` instead of quoted alternation).
- Multi-line remote scripts: pipe a quoted heredoc to `python3 -` (or
  `cat > /path`). A heredoc cannot be nested INSIDE the ssh single-quoted
  argument; put it after the closing quote, and put any follow-up commands
  inside the remote command string before the heredoc starts.

## Queue sync

`cd social-poster && PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin /usr/local/bin/node scripts/sync-youtube-medium-playlist-queue.mjs`

- `spawnSync yt-dlp ENOENT` = PATH lacks `/opt/homebrew/bin` (yt-dlp lives
  there); export PATH before node, not after. Success line:
  `Wrote ... (NN playlist items, N historical posted). Approval needed: N.`
- After sync, the processed item reads `needs_review` / `Needs approval` with
  `publicPreviewUrl` recorded.

## Preview deploy (maxpetrusenko.com site repo)

- Reuse a CLEAN detached worktree already at `origin/main` (`git worktree list`;
  e.g. `/private/tmp/mp-deploy-*`) or add one:
  `git worktree add --detach <scratch-dir> origin/main`. The primary clone may
  be mid-rebase by another lane; never touch it mid-operation.
- Copy the staged export to `<wt>/nextjs/public/medium/<slug>/`, commit as
  `Hermes Cron <hermes@maxpetrusenko.com>`, `git push origin HEAD:main`. A
  "Bypassed rule violations" note on push is expected (the required status check
  is satisfied by the SEO gate run that the push triggers).
- Then: poll `gh run list --workflow "SEO Indexing Gate"` until your headSha's
  run concludes success, then `gh workflow run cloudflare-pages-fallback-deploy.yml --ref main`
  and poll that run to success (~2-3 min each). Record both run ids.
- External verify:
  `node scripts/verify-medium-public-preview.mjs --package <pkg> --public-base-url https://www.maxpetrusenko.com --marker <word-in-article>`
  asserts HTTP 200 + live `<meta name="source-article-sha256">` == local article
  hash + title + marker + no leaked status strings. Then curl with
  `?v=$(date +%s)`: page title/marker, and md5-compare each asset against the
  staged file (cache-buster required, edge cache serves stale otherwise).

## Matrix review notification (max-mini)

- `hermes send --list matrix --json` returns `{"platforms":{"matrix":[]}}` -
  use the Matrix API directly.
- Env in `~/.hermes/.env`: `MATRIX_HOMESERVER` (NOT `_URL`) and
  `MATRIX_ACCESS_TOKEN`. Ops room "Ops . max-mini Hermes" =
  `!FlXAyGQYyDWadxJufY:matrix.maxpetrusenko.com` (not encrypted).
- Send `PUT /rooms/{id}/send/m.room.message/{txn}`; readback
  `GET /rooms/{id}/messages?dir=b&limit=20` matching your event_id; write
  `reports/notification-delivery-<date>.json` with status
  `sent_readback_verified`.
- Record approval channel state before claiming anything: the signed-approval
  endpoint `https://www.maxpetrusenko.com/api/article-approval/approve` returns
  404 and no reply watcher is proven, so set `approval.channelBlocked=true` /
  `approval_channel_blocked` and send a REVIEW-ONLY notification. Never mutate
  Medium without approval.

## Records closure

- version.json: `preview` {url, status:"verified", articleHash, deployCommit,
  seoRun, deployRun, verifiedAt} + `notification` {status, target, sentAt,
  eventId} + `approval.channelBlocked` + gates entry for the external verify.
- workflow.json: checkpoints (packaging/previewDeploy/notification/approval/
  medium) + preview/notification/approval blocks. run.yaml: stage statuses done
  + `closure:` block. RUN-PROGRESS.md: Status line + Completed (external proofs)
  and Held (by design) sections.
- Then queue sync (above) + `python3 data/article-workspace/scripts/regenerate-pipeline-board.py`
  (prints article count; writes PIPELINE-BOARD.md + snapshot).
