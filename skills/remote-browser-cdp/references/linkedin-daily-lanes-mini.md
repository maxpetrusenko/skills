# LinkedIn daily lanes on mini (warm-referrals) — browser session wiring

> SUPERSEDED 2026-11-08 (Max, tab isolation): do NOT run `agent-browser session list` to pick a session and never use a name taken from command output (empty list prints "No active sessions"; using it launched a stray logged-out Chrome on 11-05 and 11-07). `maxpetrusenkoagent-mini` is retired. LinkedIn/job-ops/Medium/WaaS/ATS lanes on the mini use the fixed session the lane prompt names with `--cdp 9334` on every command (LinkedIn: `--session li-p3 --cdp 9334`), work only in their own `tab new --label <lane>-<n>` tab (`tab <label>` before each step), never select/navigate/close an instagram.com tab or a tab they did not open, close only their own tabs, and never launch a Chrome. The text below is history.

Captured 2026-08-11 while unblocking the lanes. This is the concrete instance of the
"discover the agent-browser session, don't hardcode a CDP port" pattern.

## The three lanes (Hermes cron on mini/maxiclaw, all no-agent script jobs)
Workdir: `~/Desktop/Projects/manager/applications/warm-referrals`
Scripts: `scripts/linkedin_daily_agent_context.py` (shared engine) + three thin
wrappers that call it via runpy with a lane arg.

| Lane | Cron name | Schedule | Cap |
|---|---|---|---|
| own-post-replies | linkedin-own-post-replies-daily | 09:30 | max 20 replies/day, 1 per parent comment |
| hiring-posts | linkedin-hiring-posts-daily | 09:45 | max 20 public comments/day; Easy Apply only <=8h ideal / <=24h hard |
| dm-calendar | linkedin-dm-calendar-daily | 10:00 | role-related DMs only; weekday 10:00-14:00 from calendar-confirmed slots |

Each cron runs `scripts/linkedin_daily_<lane>.py` which `runpy.run_path`s
`linkedin_daily_agent_context.py` with the lane arg, writing:
- proof JSON: `state/linkedin-daily-runs/<date>/<run_id>-<lane>.json`
- daily log: `daily/<date>.md` (appended)
- and printing the agent prompt (used when the lane is run with the agent).

## The bug fixed 2026-08-11
The preflight hardcoded `port_open("127.0.0.1", 9222)` and set
`preflight_status = "needs_browser_session"` + blocker "CDP port 9222 is not open
yet" whenever 9222 wasn't listening. But the REAL browser session is the
agent-browser daemon session `maxpetrusenkoagent-mini` (headed Chrome for Testing,
launched with `--remote-debugging-port=0` → dynamic port). Result: lanes reported
blocked every day even though the browser was open. The agent-browser "default"
session is a separate daemon session (may sit on unrelated pages like claude.ai
OAuth) — the LinkedIn agent profile is `maxpetrusenkoagent-mini`.

Fix shipped in `linkedin_daily_agent_context.py`:
- New `agent_browser_sessions()` enumerates `agent-browser session list`, probes
  each with `eval --stdin` returning `{href, title}`; marks reachable.
- New `cdp_port_scan()` scans 9222/9223/9229/9333 as INFORMATION only.
- Auth evidence: session href on linkedin.com + no /login + no authwall ⇒
  looks_authenticated; else cdp_auth via playwright connectOverCDP on the found port.
- Gating: `ready_for_agent` whenever ANY auth path exists (reachable session, CDP
  port, linkedin-mcp built, or ~/.linkedin-mcp cookie/li_at fallback). Only
  nothing-at-all ⇒ needs_browser_session, with the agent told to start a session.
- Prompt now includes BROWSER CONNECTION section: `agent-browser session list` →
  prefer `maxpetrusenkoagent-mini` → navigate to linkedin.com/feed → verify no
  /login/authwall → fallback order. Explicit: "Do NOT hardcode port 9222."
- Step 0 of every lane: establish browser + verify auth first; only after 2 real
  connection failures write a blocker proof and stop.

## agent-browser CLI facts learned
- `agent-browser session list` output:
  ```
  Active sessions:
  → default
    maxpetrusenkoagent-mini
  ```
  Parse: strip, skip "Active sessions:", strip leading `→`/spaces → session names.
- `agent-browser --session <name> eval --stdin` DOUBLE-ENCODES: stdout is a JSON
  string containing a JSON object, e.g. `"{\"href\":\"...\",\"title\":\"...\"}"`.
  Parse with `json.loads` twice.
- In Python subprocess, feed the JS via `input=`, not argv (no shell quoting pain).
- `--remote-debugging-port=0` means the port is dynamic; the daemon tracks it via
  `~/.agent-browser/<session>.sock`, `.pid`, `.config` files.

## Verification recipe (after changing the lane script)
```bash
ssh maxiclaw 'zsh -lc "cd ~/Desktop/Projects/manager/applications/warm-referrals && python3 scripts/linkedin_daily_agent_context.py <lane> --proof-only"'
# expect: preflight_status = ready_for_agent, browser_sessions shows session(ok)
# verify the agent prompt includes the BROWSER CONNECTION section:
ssh maxiclaw 'zsh -lc "cd ~/Desktop/Projects/manager/applications/warm-referrals && python3 scripts/linkedin_daily_agent_context.py own-post-replies | grep -A2 BROWSER_CONNECTION"'
```
Sync the edited script to mini: `scp scripts/linkedin_daily_agent_context.py maxiclaw:~/Desktop/Projects/manager/applications/warm-referrals/scripts/`.

## Paths on mini
- Auth material: `~/.linkedin-mcp/linkedin-cookies.json`, `~/.linkedin-mcp/linkedin-li-at.txt`
- Chrome agent profile dir used by the lane's playwright connectOverCDP path:
  `~/.linkedin-mcp/chrome/default`
- linkedin-mcp repo: `/Users/maxsmacmini/Desktop/Projects/oss/linkedin-tools-research/linkedin-mcp`
- calendar CLI for dm-calendar lane: `~/.local/bin/gws`
