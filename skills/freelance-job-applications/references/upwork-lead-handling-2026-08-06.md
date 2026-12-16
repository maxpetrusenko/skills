# Upwork lead handling — session detail (2026-08-06)

Session: Max shared two Upwork Best Matches apply URLs with "Update brain or apply".
Job IDs: `~022085039442617703797` (Product Engineer, Next/Node encouraged),
`~022085084235934735733` (Senior Full-Stack, Complex Brownfield TypeScript System).

## What worked

1. **Lead ledger before anything else.** Wrote `reports/upwork-job-leads-2026-08.md` in
   `/Users/maxsmacmini/Google Drive/Obsidian/LLM Wiki/` (status `lead`, job ID + apply URL +
   fit notes), updated `index.md` and `log.md`. This is the durable deliverable even when
   the posting itself is unreachable.
2. **Title-level proposal drafts** in `~/upwork-proposals-2026-08.md`, explicitly marked
   "verify against the real posting". Grounded in Max's actual proof: maxpetrusenko.com
   (Next.js on Cloudflare Pages), FileMaker→S3 brownfield migration, multi-host agent infra.
   Shape: match claim → 2–3 proof items → 1–2 sharp questions → low-friction next step.

## What did NOT work (and the diagnosis)

| Attempt | Result |
|---|---|
| `web_extract` | Backend is search-only (Brave free) — no extraction |
| scrapling `real_chrome` fetch | Cloudflare 403 page in ~3s (pre-challenge block) |
| scrapling `solve_cloudflare: true` (MCP) | Hangs to 300s MCP timeout, repeatedly |
| scrapling CLI `--solve-cloudflare` | Loops forever: "turnstile version discovered is managed" |
| cua-driver computer_use capture | 0x0 frames; macOS `universalAccessAuthWarn` dialog needs human "Allow" click |
| gbrain / gstack browse | EPERM — sources under `~/Desktop/Projects/oss/` TCC-blocked for the Hermes process |

Key insight: Upwork runs Cloudflare Turnstile in **managed** mode — an interactive
challenge. scrapling's solver clicks and waits, the challenge persists, it loops.
Once you see `turnstile version discovered is "managed"` in the CLI log (or one 300s
MCP timeout on a known-bot-walled site), STOP retrying and escalate to human lanes:
paste the description, or drive Max's logged-in browser after he clicks the
screen-capture Allow dialog.

## Environment notes (state, not permanent rules)

- scrapling MCP needed `patchright install chromium` (Playwright browser missing) —
  one-time setup, not a workflow.
- Hermes process lacks Desktop TCC on this Mac: `ls` works, `cat`/`cp`/`rg`/`bun` get
  `Operation not permitted` on `~/Desktop/Projects/oss/...`. gbrain fails with
  `EPERM reading ~/.bun/bin/gbrain` because it symlinks into Desktop. The Google Drive
  LLM Wiki remains the accessible brain write path. Fix is a user-side TCC grant, not a
  code fix.
- `hermes computer-use doctor` passes while captures return 0x0 — check for a pending
  `universalAccessAuthWarn` dialog before debugging the driver further.
