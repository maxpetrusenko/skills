---
name: linkedin-dm-lane-ops
description: Use when running the LinkedIn dm-calendar cron lane.
---

# LinkedIn dm-calendar lane (worker-3-dms) operations

Recurring cron lane on the mini: LinkedIn DMs — per-DM subagents, recruiter handling, calls only in calendar-confirmed 10:00-13:00 ET slots. Stay in this lane; never do worker-1/worker-2 work.

## Auth gate (always first)
- Use `~/.agent-fleet/bin/ab-lane linkedin-dm-calendar <cmd>` for EVERY browser command. The wrapper selects the lane-owned tab and injects session/CDP 9334. Never invoke agent-browser directly, pass session/CDP flags, run session subcommands, invent extra-tab labels, launch Chrome, or touch other lanes/Instagram tabs. Close only the lane tab through the same wrapper. Never fall back to port 9333.
- Limit auth connection attempts to two. Use `snapshot -i -c -d 2`, open `/messaging/`, then bounded URL/title/list-count probes. Verify `/in/me/` resolves to `max-petrusenko-40574b4a`. Do not read cookies or print a whole page.
- Authenticated = lands on linkedin.com with no /login, /authwall, checkpoint, chrome-error, ERR_TOO_MANY_REDIRECTS or HTTP 429, and the messaging thread list renders.
- If both attempts fail: write the blocker proof and finish. Do not spawn DM subagents and do not fabricate DM work.
- NEVER re-inject the stale fallback cookie files (`~/.linkedin-mcp/linkedin-cookies.json`, `linkedin-li-at.txt`) — proven dead. NEVER print cookie/token values; cookie NAMES only.

## Sending a DM (proven 2026-10-25, extended 2026-10-26 w/ raw CDP)
- `agent-browser fill div.msg-form__contenteditable "<text>"` does NOT update LinkedIn's React state: the text appears but `button.msg-form__send-button` stays `disabled` and the click is a silent no-op (composer then clears, nothing lands).
- Setting `textContent` + dispatching `InputEvent('input')` also fails - `innerText` shows the text but Send stays disabled.
- What works: focus the composer, then send **`Input.insertText`** over raw CDP. Send flips to enabled immediately. `agent-browser keyboard type '<text>'` is the equivalent when driving the CLI.
- Verify composition by comparing **whitespace-normalized** `textContent` (`re.sub(r'\s+',' ',s).strip()`); raw `textContent` drops blank lines, so a literal comparison always fails and tempts you to "fix" working text.
- **Keep DM bodies to ONE paragraph.** A `\n\n` break collapses in the composer and lands as `...moving.Best, Max` (no space). Single-paragraph bodies render predictably.
- Treat a cleared composer with an unchanged message count as a FAILED send, not a success.
- Guard before send: `location.href` contains the thread id AND `.msg-entity-lockup__entity-title` starts with the recipient name AND the newest pane message is theirs.
- Working sequence: focus composer -> selectAll+delete -> `Input.insertText` -> require normalized match AND `btnDisabled === false` -> re-check URL+name -> click send -> wait 6s -> re-open the thread URL -> confirm our text is the newest `[class*="message-list__event"]` and the composer is empty.

## Ports on the mini (2026-10)
- 9334 = the LinkedIn-authenticated chrome-work clone (use this). 9333 = Instagram. The preflight's `sufs`/`default` sessions are not LinkedIn — judge auth on the live tab, not the session list.
- The DM list may render only ~10 conversations with skeleton placeholders; **scroll the list `<ul>` to the bottom repeatedly** to load the real total (~120). New replies still surface at the top, so a 10-thread top scan catches new inbound — but scroll before claiming "that's the whole inbox".
- **Thread ids are NOT in the messaging DOM** (no anchors, no data-attrs): `li.msg-conversation-listitem` rows carry only name/time/snippet. To act, open `https://www.linkedin.com/messaging/thread/<thread_id>/` from state.
- When a conversation-row click does not switch panes, search the exact participant name with `fill 'input[placeholder="Search messages"]' NAME`, `press Enter`, wait for results, then click `.msg-conversation-listitem__participant-names`. Require the resulting URL thread ID and pane header to match before reading. Search can return old, group, and message-content matches; disambiguate by exact participant name plus visible date, derive the live row ID, and click that row's heading. Never assume a unique name means a unique conversation. Run every command through the run's approved `ab-lane` wrapper.
- The list snippet is often the InMail **subject line**, not the last message text. Never infer direction (`You:` vs `Name:`) for InMail threads from the snippet — open the thread.
- Voyager REST is dead: `/voyager/api/messaging/conversations` returns 500/400 in-page. Do not build on it; drive the UI.

## Booking and scan safeguards
- Fail closed in bulk collectors: inspect every navigation response status. HTTP 429, checkpoint, restriction, or challenge ends the entire run immediately. A generic `ERR_HTTP_RESPONSE_CODE_FAILURE` must abort the loop for a bounded error-label inspection; never catch it and continue navigating other threads. Check the STOP file between reads as well as before writes. Keep a maximum consecutive-error circuit breaker and never run an untested navigation loop against the live account.
- Prefer UI switching/search in a stable inbox tab over reloading `/messaging/` for every recipient. A metadata count is not thread-read coverage; report both and label the mailbox category, such as Focused, explicitly.
- Pass `--state /Users/maxsmacmini/.hermes/scripts/state/job-ops/state/linkedin-dm-state.json` explicitly to every followup_gate.py check/reply. Its default sibling state tree can lag verified sends; a successful check against stale state is not permission to send.
- Google appointment forms may prefill the agent account rather than Max. Use exact input IDs and read every value back; ambiguous nth-match fills can report success while concatenating into the wrong field. A booking confirmation email from an unknown sender may not create a calendar event, even with showHiddenInvitations. Record the host UID, Meet link, and missing invite; do not import a stand-in or whitelist all future sender invitations without authorization.
- Check recipient-local 09:00–21:00 before outbound DMs. An 08:05 ET cron cannot message US recipients before its 08:50 deadline; defer those sends without changing the schedule. Unknown recipient timezone is not permission to assume India from a name or US from an office phone.
- Count nonempty rendered participant names, not skeleton DOM nodes, when loading the inbox. Rows can detach or reorder after opening a thread; save extraction batches incrementally and use message search/direct recorded thread URLs for missing rows. Strip search queries with URL parsing when extracting thread ids.
- Inspect scheduling links in every message, not just the latest. The `booking_links.py` output is plain `book URL`/`ignore URL`, not JSON. Supplement it for `scheduler.zoom.us` and plain unknown-host booking pages, including Honeit `/it/<host>` links, which the path heuristic can mark ignore. Terminal closed roles and already-booked calls must not be booked again.
- Match restriction/challenge errors against structured navigation status, URL, title, or visible error labels, not arbitrary full message prose. A historical message can mention "review checkpoints" without an account checkpoint. On a collector circuit-break, inspect bounded error labels without navigating; distinguish an actual navigation failure from a local text-matching false positive before proceeding.
- Dedupe shared scheduler URLs across contacts against booking claims and actual host invites, not only matching thread IDs. A referral thread can share a scheduler already booked through a different contact; read back that existing event before declining a duplicate booking.
- Calendly's visible Next text can have accessible name `Next 10:00am`; use the accessible name. A hidden reCAPTCHA input alone is not a visible CAPTCHA challenge.
- Treat scheduler success, confirmation-email readback, and calendar-event presence as separate evidence. A TEKsystems scheduler can email confirmation without adding an event; queue the missing invite, do not create a stand-in. Booking claims must reserve the meeting plus 15-minute buffer even when free/busy is empty.
- Keep full thread exports in temporary scratch only. Proof must omit phone numbers and full thread text, including historical preflight target-state fields. Store only bounded metadata, fingerprints, decisions and verification facts. Publish the concise run report to Notion under project `Job Ops` and read it back.

## Evidence (into `state/linkedin-daily-runs/<date>/`)
Save raw captures as `w3-attempts-<session>.txt`, `w3-snap-<session>.txt`, `w3-cookie-names.txt`, `w3-cookie-names.py`, `w3-evidence-index.txt`; back up the pre-update state as `w3-linkedin-dm-state.bak.json`.

## Durable updates after any run (blocked or not)
Use Python `json` load/dump (indent=2, ensure_ascii=False). The state file is ~90KB — never hand-edit.

1. `state/linkedin-dm-state.json`: set `blocker.attempts` = this run's records; append the same records to `blocker_history_attempts`; update `blocked_at`, `reason`, `last_run_id`, `run_id`, `updated_at`, `proof_path`, `proof_markdown_path`, `warm_referrals_snapshot`, `review_needed` (day count), `skipped_with_reason`.
2. Proof JSON `<run_id>-dm-calendar.json`: preserve relevant preflight metadata, then write a sanitized run summary and exact verification facts. Do not embed the entire updated state: historical records contain contact phone numbers and thread excerpts. `evidence_paths` belongs only on proof. Keep full operational state separately.
3. `queue-status.json` → `lanes.linkedin_dm_calendar`: status, updated_at, run_id, proof paths, counters, blocker (incl. attempts). Leave other lanes untouched.
4. `outreach-dashboard.md`: append a `<!-- LINKEDIN_DM_LANE_<date>_BEGIN --> … <!-- LINKEDIN_DM_LANE_<date>_END -->` block.
5. `scripts/daily/<date>.md` is preflight-owned — do not edit.

## Verify before finishing
Reload operational JSON and assert: history grew by exactly the new attempts when present, proof/state run IDs and blockers match, proof contains no phone numbers/full thread text, all `evidence_paths` exist, queue-status run_id/timestamps match, dashboard marker present. If a write script crashes midway, reload from disk and check which writes landed before re-running (the bak file makes this safe).

## Context
- Blocked-since anchor for the auth blocker: 2026-08-19. Daily attempts continue until the unblock condition is met (messaging page renders authenticated in `maxpetrusenkoagent-mini`).
- Durable state: `state/linkedin-dm-state.json`; preflight script: `scripts/linkedin_daily_dm_calendar.py`.
