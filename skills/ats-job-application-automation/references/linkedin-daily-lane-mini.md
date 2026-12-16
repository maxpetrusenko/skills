# LinkedIn daily lanes on mini — stack + debugging map

> SUPERSEDED 2026-11-08 (Max, tab isolation): do NOT run `agent-browser session list` to pick a session and never use a name taken from command output (empty list prints "No active sessions"; using it launched a stray logged-out Chrome on 11-05 and 11-07). `maxpetrusenkoagent-mini` is retired. LinkedIn/job-ops/Medium/WaaS/ATS lanes on the mini use the fixed session the lane prompt names with `--cdp 9334` on every command (LinkedIn: `--session li-p3 --cdp 9334`), work only in their own `tab new --label <lane>-<n>` tab (`tab <label>` before each step), never select/navigate/close an instagram.com tab or a tab they did not open, close only their own tabs, and never launch a Chrome. The text below is history.

Architecture for Max's LinkedIn daily agent lanes ("the line") running on mini/maxiclaw via hermes cron. All three jobs are now REAL AGENT-MODE crons (converted from no-agent on 2026-08-11 — no-agent only EMITS the prompt and never executes, which is why nothing auto-ran before). Workdir = `~/Desktop/Projects/manager/applications/warm-referrals`.

## Lane inventory (Max's 3-worker model — do not collapse)

| Cron job | Time | Worker | Cap / gate |
|---|---|---|---|
| linkedin-own-post-replies-daily | 09:30 | worker-1-comments: reply to comments on Max-owned posts | max 20 replies/day, max 1 per parent comment |
| linkedin-hiring-posts-daily | 09:45 | worker-2-hiring: RESEARCH PAY first, APPLY if pay good + recent, else leave comment | max 20 comments/day; Easy Apply ONLY <=8h ideal / <=24h hard max, newest-first; apply ONLY when pay/comp is good |
| linkedin-dm-calendar-daily | 10:00 | worker-3-dms: 1 DEDICATED SUBAGENT PER DM (delegate_task, full thread context); research company+pay; ask/follow up; book meeting only in calendar-confirmed 10:00-13:00 ET slot | role-related DMs only; never book without a confirmed free slot |

Hiring-lane pay baseline (Max, 2026-08-11): $160k+ base / $200k+ total comp for senior/staff AI/backend/agent roles; founding roles judged on equity + base together. Pay unknown after research = treat as unknown, use the next rule (recent + short form + strong fit). Long/external form, >24h old, or clearly bad pay ⇒ route to JobOps, do NOT apply.

DM lane flow (Max, 2026-08-11): for EACH distinct recruiter/company thread spawn ONE dedicated subagent with the FULL thread exchange + sender profile + company/role. Subagent researches company (stage, hiring status) + likely pay (levels.fyi / Glassdoor / post / company page), decides fit. If fit: ask smart follow-ups (scope, stack, comp band, process) or follow up stale threads. If ready to talk: book ONLY in a calendar-confirmed free 10:00-13:00 ET slot. Same-day/today requests ⇒ surface to Hermes/JobOps, don't improvise.

Shared emitter: `scripts/linkedin_daily_agent_context.py` — builds the Hermes prompt + preflight proof; its `LANES` dict defines titles/caps/target files/worker ids. Per-lane wrappers: `linkedin_daily_own_post_replies.py`, `linkedin_daily_hiring_posts.py`, `linkedin_daily_dm_calendar.py`. The prompt's WORKER MODEL section names the 3 workers and tells each "stay in your lane".

Artifacts:
- proofs: `state/linkedin-daily-runs/<YYYY-MM-DD>/*.json` (per-lane: status, blocker, browser_sessions_summary, linkedin_mcp_ready) + per-action proofs (`comment-<slug>.json`, `*-send-results*.json`)
- human log: `daily/<YYYY-MM-DD>.md`
- targets/state (absolute — preflight that resolves `state/` relative to the repo root reports `target_file_exists: false` and produces a silent zero day): `~/.hermes/scripts/state/linkedin-own-post-targets.json`, `~/.hermes/scripts/state/linkedin-hiring-targets.json`, `~/.hermes/scripts/state/linkedin-dm-state.json` (dm_state records dm_replies, dm_reply_failures, skipped, pending_call_requests, final_inbox_count/unread)

Agent identity (never print): `~/.linkedin-mcp/` — linkedin-cookies.json, linkedin-li-at.txt, chrome/default profile dir.

## CONTACT INFO — share with recruiters (Max, 2026-08-11)

Max WANTS his contact info shared with recruiters in DMs. Do NOT treat it as private:
- Email: `max.petrusenko@gmail.com`
- Phone: `786-543-6688`
- LinkedIn: `linkedin.com/in/max-petrusenko-40574b4a`

Rule: when a recruiter asks for contact info, or when sharing it advances the conversation (scheduling, resume, off-platform), include email + phone directly in the DM reply. Sign role-related recruiter replies with email + phone. NEVER put the phone number in PUBLIC comments on posts — public comments stay plain, no personal contact details. This is embedded in the lane prompt (linkedin_daily_agent_context.py CONTACT INFO section + worker-3 step 3). Verified contact block source: tailored resumes in `warm-referrals/queue/*/*.pdf` (all carry `Max Petrusenko | 786-543-6688 | max.petrusenko@gmail.com | linkedin.com/in/maxpetrusenko`).

## Browser stack (IMPORTANT)

The lanes drive a HEADED "Google Chrome for Testing" (agent-browser build under `~/.agent-browser/browsers/chrome-<ver>/`) via the agent-browser daemon session `maxpetrusenkoagent-mini` — NOT a manually-launched Chrome with a fixed debug port.

Verify the session is alive/connectable:
```bash
agent-browser session list                                   # session present
agent-browser --session maxpetrusenkoagent-mini snapshot -i  # AX tree (works = connected)
agent-browser --session maxpetrusenkoagent-mini get cdp-url  # ws://127.0.0.1:<dynamic>/devtools/browser/<id> for Playwright connectOverCDP
agent-browser --session maxpetrusenkoagent-mini eval --stdin <<'EOF'
(() => JSON.stringify({href: location.href, title: document.title}))()
EOF
```
Headed proof: `osascript -e 'tell application "System Events" to get name of every process whose background only is false'` lists "Google Chrome for Testing". Process args show `--remote-debugging-port=0` => DYNAMIC port owned by the agent-browser daemon (default.sock/default.pid under `~/.agent-browser/`).

## PITFALL: false "blocked" preflight — FIXED 2026-08-11

`linkedin_daily_agent_context.py` previously preflighted `port_open("127.0.0.1", 9222)` and `chromium.connectOverCDP("http://127.0.0.1:9222")`. The agent-browser session does NOT use 9222 (dynamic port), so proofs always showed `cdp_9222_open: False`, blocker "CDP port 9222 is not open yet", status `needs_browser_session` — EVEN when the browser is open and connectable.

IMPLEMENTED FIX (live-verified 2026-08-11):
1. Preflight now DISCOVERS instead of gating: `agent-browser session list` → read-only probe each session via `eval --stdin` (href/title) → report `browser_sessions` + `browser_sessions_summary` + `cdp_ports_open` (scan 9222/9223/9229/9333) as info.
2. Gating is now: `ready_for_agent` whenever ANY auth path exists (reachable agent-browser session, open CDP port, linkedin-mcp built, or cookie/li_at fallback). Only a zero-path host reports `needs_browser_session`.
3. Auth evidence: session href containing `linkedin.com` with no `/login` and no `authwall` ⇒ `looks_authenticated`. Session may be parked on another site (workatastartup.com) — that is NOT an auth failure; the agent navigates to linkedin.com/feed at run time.
4. The prompt now carries a BROWSER CONNECTION section: prefer the named agent session (auto-picks `maxpetrusenkoagent-mini`), navigate + verify auth, fallback order (start session via `agent-browser --session <name> open <url>`, listed CDP port, launch own Chrome), and explicitly "Do NOT hardcode port 9222". Step 0 of each lane: establish browser + verify auth first; only after 2 real connection failures write a blocker proof.

## PITFALL (root cause of a full day of false blockers): stale script copy in ~/.hermes/scripts

Cron `Script:` paths resolve relative to `~/.hermes/scripts/` — NOT the warm-referrals project dir. An OLD July copy of `linkedin_daily_agent_context.py` (still gating on 9222) lived there while the fixed copy was synced to `warm-referrals/scripts/`. Symptom: fresh proofs still showing old fields (`cdp_9222_open`) after the fix. When patching these lanes, sync BOTH:
- `~/.hermes/scripts/linkedin_daily_agent_context.py` (what the cron actually runs via the wrapper's runpy)
- `warm-referrals/scripts/linkedin_daily_agent_context.py`
Verify: `grep -c agent_browser_sessions <file>` + byte size match.

## THE BIG LESSON: false "verified:true" — fresh-read verification required

First live run produced 4 comment proof files with `verified:true`, but ground truth (re-fetching the live post) showed only 1 comment actually on LinkedIn. The tool's check (card innerText has text AND editor no longer has it, right after clicking) is a FALSE POSITIVE — silently failed sends can still pass. Max saw exactly 1 comment and was right.

Rule now embedded in every lane prompt: verification = wait ~5s, RE-FETCH the live page, confirm the exact text is visible. No fresh-read confirmation ⇒ `verified:false` with actual state. Same for DM sends (thread message count must increase AND text visible on fresh read).

Also: while a lane agent is mid-run, do NOT probe the same shared agent-browser session from another process — navigating the tab disrupts in-flight sends (likely caused fresh_read failures). Watch `~/.hermes/logs/agent.log` + state files during the run; verify the browser only after the agent finishes.

## Platform blockers — record, don't force (2026-08-11)

- **LinkedIn InMail gate — INITIATION-ONLY; unlocks when they reply (refined 2026-08-11):** 3rd-degree connection InMail threads (VDart/Karthik, ConsultNet/Karley) only allow template replies ("Yes, interested..." / "No thanks..."); Send stays disabled for custom text on YOUR side. But once the recruiter replies — even a template click like "sure!" — the thread UNLOCKS and the normal composer works. Verified live: Karthik's "sure!" at 12:45 unlocked his thread; the full details-request reply (with contact info) landed and was fresh-read confirmed at 01:16 PM. So the flow is: click "Yes, interested..." once to seed, wait for their reply, then send the real message. Do NOT keep retrying custom-text sends more than twice before recording the gate.
- **Calendar blocker**: `gws calendar events list` returns 403 `insufficientPermissions` — gws auth scopes are email/gmail.modify only, no calendar scope. Meeting booking (10:00-13:00 ET) cannot run until gws is re-authed with calendar scope. Lanes must refuse to book without a confirmed free slot (correct behavior).

## LinkedIn session expiry — detect, recover, alert (2026-08-11)

LinkedIn session cookies expire periodically. Mid-day expiry was the REAL root cause of several "agent grinding on empty pages / auth walls" stalls. Symptoms: thread pages render `len 0` body, navigation bounces to `/login?session_redirect=...`, or the "Choose an account" wall with masked email (`m*****@gmail.com`).

Detection: the lane's auth check already tests href for `/login|authwall|checkpoint` and bodyHead for "Sign in". The operational rule: if the agent's pages keep coming back empty OR a login redirect appears mid-run, STOP and alert with the exact auth-wall state — do not let it grind for an hour on empty pages.

Recovery (verified order):
1. Import the cookie fallback into the current browser via Playwright `context.addCookies` from `~/.linkedin-mcp/linkedin-cookies.json` (21 cookies incl. li_at, JSESSIONID, bscookie). Normalization gotchas: `sameSite` must be exactly `Strict|Lax|None` (capitalized — the raw file has lowercase/underscore forms and Playwright throws `cookies[0].sameSite: expected one of (Strict|Lax|None)`); session cookies get `expires: -1`.
2. Cookie import restores ONLY to the "Choose an account" screen (account recognized, masked email shown). It does NOT get past the password step — LinkedIn requires interactive sign-in after expiry. This is a hard boundary: password entry is Max's 30-second task on the mini screen. Never attempt to script it.
3. After Max signs in, the lane resumes normally — fresh-read verify anything attempted around the expiry window.

**NEVER close the agent-browser session to "fix" a wedged page** (`agent-browser --session X close`). Closing destroys the authenticated profile state in the session and forces a full re-auth; the reopen lands on the login wall. If a page is wedged, `location.reload()` or navigate to a fresh URL first — only close as a last resort, and expect to re-login after.

## Reading DM threads reliably — Voyager GraphQL beats DOM scraping (2026-08-11)

Direct `page.goto(threadUrl)` into LinkedIn messaging is flaky: the SPA renders empty bodies or bounces. The reliable read path (built by the lane agent, re-verified) is the same Voyager GraphQL call the web UI uses:

```
GET /voyager/api/voyagerMessagingGraphQL/graphql?queryId=messengerConversations.9501074288a12f3ae9e3c7ea243bccbf&variables=(query:(predicateUnions:List((conversationCategoryPredicate:(category:PRIMARY_INBOX)))),count:20,mailboxUrn:urn%3Ali%3Afsd_profile%3A<selfFsdId>,lastUpdatedBefore:<ms>)
```
Headers: `accept: application/vnd.linkedin.normalized+json+2.1`, `x-restli-protocol-version: 2.0.0`, `x-li-lang: en_US`, `csrf-token: <JSESSIONID cookie value>`. Fetch from inside the page context (`fetch('/voyager/api' + path, ...)`) so cookies/CSRF are automatic.

Parsing: `included[]` holds `com.linkedin.messenger.MessagingParticipant` / `Message` / `Conversation` objects; conversation order is `data.data.<queryKey>["*elements"]`; match messages to a conversation via `msg["*conversation"] === convUrn`; sender via `msg["*sender"]` → `urn:li:fsd_profile:<id>`; compare against self id to know which messages are Max's. Self fsd id from localStorage: `voyager-web:badges=<ACoAA...>` keys or any value matching `/ACoAA[A-Za-z0-9_-]{5,}/` in `msg-overlay` keys.

This is the GROUND-TRUTH verifier for DM sends too: after sending, re-run the inbox query and check the thread's latest message is `[self]` with your text and the timestamp advanced. In this session it confirmed Karthik's and Riad's replies landed (01:16/01:17 PM) while Brooke's had NOT (session died mid-send) — DOM-only checks would have misled.

Thread URLs for navigation: use the short form `https://www.linkedin.com/messaging/thread/<encodeURIComponent(threadId)>/` where threadId is the backendUrn minus `urn:li:messagingThread:`. Duplicate conversations with the same person exist (two Brooke Piercy threads) — match by threadId from the inbox query, not by name.

## Cron mode: must be agent-mode (hermes cron edit)

Lane crons were `no-agent` (script stdout delivered directly) — they only emitted the prompt, never executed the lane. Convert each with:
`hermes cron edit <id> --agent --prompt "$(cat instruct.txt)"` (mini's hermes CLI; `--agent` toggles, `--script` keeps the context generator, `--workdir` warm-referrals). Agent runs need toolsets `terminal,file,skills,session_search,memory,web,delegation` (delegation required for worker-3 per-DM subagents). `hermes cron run <id>` BLOCKS until the scheduler tick fires — background it, don't await.

## agent-browser CLI quirks (verified 2026-08-11)

- `eval --stdin` DOUBLE-ENCODES output: stdout is a JSON string whose value is the JSON object you asked for. Decode twice:
  ```python
  parsed = json.loads(out)
  if isinstance(parsed, str):
      parsed = json.loads(parsed)
  ```
- `agent-browser session list` output: `Active sessions:` header, `→ default` (current marker), then indented names. Strip `→ ` and skip the header.
- `dict.fromkeys(names)` returns a dict — you cannot slice it. Use `list(dict.fromkeys(names))[:n]` (real bug hit: `KeyError: slice(None, 3, None)`).
- `snapshot -i` gives the interactive element tree (refs like `[ref=e1]`); `eval` returns JS values. Both prove the session is connectable.
- `get cdp-url` prints the ws:// endpoint for Playwright `connectOverCDP` — this is how the lane's own .mjs tools connect.

## Live-run verification pattern (hiring-posts lane)

1. Generate the prompt on mini: `python3 scripts/linkedin_daily_agent_context.py hiring-posts > /tmp/li_hiring_prompt.txt` (script lives in warm-referrals/scripts; same file mirrored on main Mac).
2. Run as a remote worker (background + notify_on_complete): `ssh maxiclaw 'zsh -lc "cd .../warm-referrals && PROMPT=\\$(cat /tmp/li_hiring_prompt.txt) && exec hermes chat -q \\"\\$PROMPT\\" -Q --toolsets terminal,file,skills,session_search,memory,web,delegation"'`. `-Q` buffers output until exit — watch files/process, not stdout.
3. Live progress: browser URL via `agent-browser --session maxpetrusenkoagent-mini eval --stdin`; `tail ~/.hermes/logs/agent.log` shows `API call #N: model=... provider=...` + `tool <name> completed (Xs, N chars)`.
4. The agent self-builds tooling in the proof dir: candidate collector (.mjs, 13 queries, keyword scoring, recency parse), then per-target `comment-<slug>.json` proofs with `{ok, verified, author, needle, comment, reason}`. Skip reasons seen: `compose_not_found`, `comment_button_not_found`, `card_not_found`, `only_connections_can_comment` — agent skips rather than forces. Long terminal tool calls (2-4 min) are the agent running its own read/send scripts — not a hang.
5. The worker can hit its 60-iteration tool cap before updating the main proof JSON — finalize durable state afterwards yourself (set preflight_status=completed, summarize posted/skipped from comment-*.json, update queue-status/dashboard, dm_state). The worker's own summary only claims what it verified in-transcript; disk proofs may show more — treat disk `verified:true` as a SELF-REPORT and ground-truth against the live page before reporting success.

## SSH probe pitfalls on mini (zsh -lc)

- `echo ===FOO===` fails under `zsh -lc` with `zsh:1: ==FOO=== not found` — zsh `=word` command-path expansion. Use quoted strings or plain `echo FOO_START` separators.
- grep patterns starting with `--` (e.g. `grep -oE --headless...`) are parsed as flags. Use `grep -e 'PATTERN'` or `grep -- 'PATTERN'`, or grep a variable.
- PATH: use `zsh -lc` (hermes/gbrain not on non-login SSH PATH). `hermes cron list` shows the lane jobs with schedule + last run.
- Nested heredocs inside `ssh ... 'zsh -lc "..."'` break on quoting; write .py/.mjs/.sh locally, `scp` to mini, run there (verify_dm_sends.mjs pattern). This applies to verification scripts too.
