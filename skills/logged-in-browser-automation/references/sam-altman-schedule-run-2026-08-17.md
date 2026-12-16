# Sam Altman Article Schedule Run (2026-08-17) — sha-mismatch resolution + deploy-from-main-Mac

Task: SCHEDULE (not publish) "You Should Be Worried About Sam Altman" on Medium for
Tue Aug 18, 2026 11:00 AM EDT. Package on mini:
`/Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/youtube-sam-altman-worry-openai-_eytkvzqbnq/`

## Draft sha mismatch — how it was resolved (reusable pattern)

The parent brief stated sha256 of article-v10.md = `60c08c1d2e8e0cb1…` but NO file on
the mini matched (v8 = `86334b…` per version.json, v9 = `1568a19…`, v10 =
`f7afaa014b1713afb824a250a4d4cb68248d3e3ecccad239f935ad778cdf4af8`). Resolution:

1. `diff article-v10.md article-medium.md` → IDENTICAL (both `f7afaa…`), so the
   "copy to article-medium.md" step was already done and there is no separate copy
   drift to worry about.
2. Check version.json: `articleFile: article-v10.md`, `mediumArticleFile:
   article-medium.md`, rating 9.6, `consensusStatus: passed_opus_gate_no_caps`,
   status `preview_deployed_waiting_max_schedule_approval` — the package state is
   self-consistent and v10 IS the approved head.
3. Verify content markers against the brief: title line, subtitle, read-next line,
   bio, sources — all present, all matching.
4. **Proceed with the on-disk v10 and FLAG the sha discrepancy in the final report**
   rather than blocking. A stale brief sha is not grounds to stop; the version.json +
   file pair on the mini is the source of truth for what cleared review.

## Live-session liveness evidence (DB checks false-negative)

- Mini Chrome main process: `--user-data-dir=…/Google/Chrome --profile-directory=Profile 3
  --remote-debugging-port=9333 --restore-last-session https://medium.com/me/stories`.
- `Profile 3/Cookies` DB: **0 rows**; no `Profile 3/Network/Cookies` dir exists.
- `Profile 3/History` copy: **32KB stub, no `urls` table** (Chrome hadn't flushed).
- Positive proof of live session: a rendered `medium.com/p/<id>/edit` editor tab was
  open (editor pages redirect to sign-in when logged out). Per the new SKILL.md
  pitfall: empty cookie/history DBs ≠ logged out.

## Copy-source build (from markdown converter)

- Used `scripts/medium-copy-source-from-markdown.py` with config: SRC = article-v10.md
  (mini path), DST = `/tmp/sam-altman-copy-v1/medium/youtube-sam-altman-worry-openai-_eytkvzqbnq`,
  BASE = want-mgmt-previews alias path. **Removed the `canonical_line` append** (BANNED
  per skill) and added `> ` → `<blockquote>` handling (the script otherwise dumps the
  `>` literal into the paste).
- Output stats: 27 `<p>`, 8 `<h2>`, 6 `<img>`, 1 `<h1>`, 2 blockquote, 0 classes,
  `grep -c "originally appears"` = 0. No 200+ word paragraphs existed → no splitting
  needed (paragraph target 15-25 was already met).

## Deploy + verification

- mini wrangler NOT authenticated → built on mini, `scp -r mini:/tmp/sam-altman-copy-v1
  /tmp/` to main Mac, deployed from main Mac:
  `export PATH=/opt/homebrew/bin:$PATH && cd ~/Desktop/Projects/maxpetrusenko.com/nextjs
  && wrangler pages deploy /tmp/sam-altman-copy-v1 --project-name maxpetrusenko-nextjs
  --branch want-mgmt-previews` → success, raw deployment `https://73861947.maxpetrusenko-nextjs.pages.dev`.
- Alias lag: page 200 on raw URL immediately, but alias gave 404 for the PAGE at first,
  then 200 for the page while 5/6 images still 404'd — after ~30s ALL 6 images 200 on
  the alias. Verify images AFTER the lag window, not just the page.
- Copy-source live URL (worker's PASS B source):
  `https://want-mgmt-previews.maxpetrusenko-nextjs.pages.dev/medium/youtube-sam-altman-worry-openai-_eytkvzqbnq/`

## Worker dispatch

- Prompt on mini: `/tmp/medium_paste_prompt_sam_altman.txt` — 6-pass (A account → B copy
  source → C new-story paste+format verify → D tags with Tab-Search guard → E canonical →
  F schedule Aug 18 11:00 AM EDT, NOT publish), computer_use only, background delivery,
  foreground allowed for the paste keystroke ONLY, never kill/restart Chrome.
- Command: `ssh mini 'zsh -lc "HERMES_COMPUTER_USE_AUTO_APPROVE=1
  HERMES_COMPUTER_USE_TEXT_ONLY=1 hermes chat --ignore-rules --yolo -Q -s
  computer-use,macos-computer-use -q \"$(cat /tmp/medium_paste_prompt_sam_altman.txt)\"
  2>&1 | tail -100"'` in background with notify_on_complete.
- Note: plain `ssh mini 'which hermes'` FAILS (not on SSH PATH) — `zsh -lc` finds it
  at `/usr/local/bin/hermes` (v0.20.1). Keep the `zsh -lc` wrapper.
- Pre-dispatch cleanup: closed stale tab `medium.com/p/93f39d6b2a6f/edit` (old draft
  from the body-knows run) per rule 17 — the AppleScript close loop threw `-1719
  Can't get tab 5` on the second close but the tab WAS closed (re-enumerated to verify).

## Status at interruption (parent iter cap)

Worker in progress: PASS A done (medium.com/me/stories tab open), PASS B done
(copy-source tab open), moving into PASS C (new-story paste). Draft ID not yet known —
recover via Chrome History DB (copy first) or osascript tab list when continuing.
Continuation prompts must open with "what already completed (do NOT redo)" and state
the story ID + editor URL once known. Final: verify visible scheduled date/time =
Tue Aug 18, 2026 11:00 AM EDT, then update version.json →
`status: scheduled_2026-08-18_11am_edt`, `mediumDraft: {storyId, editorUrl, scheduledAt}`.

## Completion state from the verify-and-finish pass (same run, later the same day)

The paste worker capped at 60 iterations with the submission panel open; RSS confirmed
NOT published. The read-only-probe continuation (rule 22) resolved and verified:

- **REAL DRAFT (from drafts list, rule 10): story id `2e12448a3322`, editor URL
  `https://medium.com/p/2e12448a3322/edit`** — confirmed by clicking the exact-title
  row in `medium.com/me/stories/drafts`, not from any worker-supplied URL.
- Content verified OK: title exact, subtitle, hero image, h2 headings, 6 image cards,
  link text, bio + read-next.
- Initial panel state was `tags=[] canonical=empty schedule=none` → three passes remained.
- Tags pass (contB) landed ALL 5 chips: Artificial Intelligence, OpenAI, AI Governance,
  Technology, Leadership. Note: Medium displays the AI Governance chip as "Ai Governance" —
  casing difference is not a failure.
- Canonical pass (contB) SET and re-verified by re-opening the field:
  `https://www.maxpetrusenko.com/medium/youtube-sam-altman-worry-openai-_eytkvzqbnq/`
  (checkbox "originally published elsewhere" checked, save confirmed by reading the
  saved value back).
- **SCHEDULE PASS DONE — final minimal worker (2026-08-17):** dispatched a 2-task-only
  prompt (`/tmp/medium_schedule_final_prompt_sam_altman.txt`, scp'd to mini): open
  `https://medium.com/p/2e12448a3322/edit` → Publish → Schedule (NEVER the immediate
  Publish/Confirm) → Tue Aug 18, 2026 11:00 AM EDT → confirm → report exact visible
  text; hard rules (no Chrome kill, no CDP/cookies/JXA, foreground only for one
  refused/suspected_noop click, do not touch the tags field). Completed in ONE worker
  run (~4–5 min) under the cap; dispatch in background with notify_on_complete and
  wait on the notify — do NOT poll.
- **OUTCOME: SCHEDULED, NOT PUBLISHED.** Visible proof: panel pre-confirm
  `8/18/2026, 11:00 AM EDT`; post-confirm `Scheduled / Aug 18, 11:00 AM`.
- **Read-only corroboration (no second worker needed):** tab enumeration
  (`list-chrome-tabs.applescript`) before = `medium.com/p/2e12448a3322/settings#advanced_settings`
  tab present; after = settings tab consumed, new `medium.com/me/stories?tab=posts-scheduled`
  tab present — a strong schedule-did-land signal.
- **version.json updated on mini** (updater python scp'd to `/tmp` FIRST — pitfall:
  running `python3 /tmp/<script>.py` on the mini before scp'ing throws "No such file
  or directory"; run with `export PATH=/usr/local/bin:$PATH`): `status:
  scheduled_2026-08-18_11am_edt`, `mediumDraft: {storyId: "2e12448a3322", editorUrl:
  "https://medium.com/p/2e12448a3322/edit", scheduledAt: "2026-08-18T11:00:00-04:00"}`;
  all other version.json keys intact (script asserts status + mediumDraft after
  writing). Full generic recipe: `references/medium-final-schedule-pass-recipe.md`.
- Draft sha used: `f7afaa014b1713afb824a250a4d4cb68248d3e3ecccad239f935ad778cdf4af8`
  (article-v10.md == article-medium.md, both identical on the mini).
