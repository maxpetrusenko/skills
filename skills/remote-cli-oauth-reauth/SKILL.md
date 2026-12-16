---
name: remote-cli-oauth-reauth
description: Re-auth CLI agents on remote hosts when OAuth tokens expire.
version: 1.0.0
author: hermes-curator
license: private
metadata:
  hermes:
    tags: [oauth, claude-code, openclaw, codex, ssh, pty, remote-hosts]
    related_skills: [hermes-agent-operations, claude-code, robolucas-operations]
---

# Remote CLI OAuth Re-auth

Use when a CLI agent on a remote host (mini, robolucas, a VPS) starts failing
with `401 OAuth access token has expired` even though `auth status` reports
`loggedIn: true`, or when the user asks to re-login a first-party OAuth
workflow (`claude auth login --claudeai`, `openclaw models auth login`) on a
machine you reach over SSH.

## Core rule: status is not proof

`claude auth status` reads the stored profile, not token validity. It can say
`loggedIn: true` while every real call 401s. ALWAYS verify with a real call:
`claude -p "reply with exactly: PONG"` must return PONG (not a 401), and the
credentials file mtime must be fresh.

## Gotchas (each cost a round-trip in the field)

1. **Run the login ON the target machine via ssh, not in a local background
   process.** `terminal(background=true)` executes where Hermes runs — a local
   `claude auth login` writes creds to the LOCAL `~/.claude`, not the remote.
   Use `ssh <host> 'claude auth login --claudeai --email <acct>@gmail.com'`
   with `pty=true` + `background=true` so `process(submit)` can feed the code
   into the waiting prompt.
2. **Paste the FULL code including the `#state` suffix.** A bare code is
   rejected (`Invalid code. Please make sure the full code was copied.`). Feed
   `code#state` exactly as it appears in the callback URL.
3. **Never launch the login with `nohup ... &` from a closing ssh session** —
   stdin dies, the code can never be pasted, the process hangs forever.
4. **Do not copy `~/.claude/.credentials.json` between machines** — format and
   refresh path differ; the copy reports "Not logged in" or 401s. Run the login
   natively per host.
5. OAuth code is single-use and bound to the running process's PKCE state — a
   new login process invalidates a previously pasted code.
6. For remote OpenClaw/Codex model auth, the same PTY-holding pattern applies:
   start the login in a PTY/SSH session, capture the URL, hand it to the user,
   keep the process waiting for the returned code, then verify with a real
   remote smoke call.

## Validated sequence (Claude Code on mini, 2026-08-09)

1. Kill stale logins: `ssh <host> 'pkill -f "claude auth"'`.
2. Start fresh with a live PTY (`pty=true, background=true`):
   `ssh <host> 'claude auth login --claudeai --email <acct>@gmail.com'`
   then `process(poll)` to grab the OAuth URL.
3. Open the URL in a HEADED Chrome profile already logged into the service.
   Headless/agent-browser gets stuck on the Cloudflare Turnstile checkbox that
   never checks; a real profile with an existing session cookie
   (`sessionKey` + `cf_clearance` for claude.ai) passes and auto-authorizes.
4. Read the code from the browser's active tab:
   `osascript -e 'tell application "Google Chrome" to get URL of active tab of front window'`
   → `https://platform.claude.com/oauth/code/callback?code=XXX&state=YYY`.
5. `process(submit)` the full `XXX#YYY`. Expect `Login successful.`
6. Verify with a real round-trip on the host: `claude -p "reply with exactly: PONG"`.

## Finding the logged-in Chrome profile

Per-profile cookies live at
`~/Library/Application Support/Google/Chrome/<Profile N>/Cookies`
(NOT `Network/Cookies`). Open read-only and look for a `sessionKey` row:

```sql
sqlite3 "file:$HOME/Library/Application Support/Google/Chrome/<Profile N>/Cookies?mode=ro" \
  "SELECT host_key,name FROM cookies WHERE host_key LIKE '%claude%'"
```

Launch headed:
`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --profile-directory="<Profile N>" "<url>"`

## Cloudflare Turnstile note

Turnstile defeats headless browsers; clicking the checkbox via automation
reports "Done" but `checked` stays false. Do not fight it — use the headed
logged-in profile. If the user can see the headed browser, they can also paste
the callback code directly into chat; both paths feed the same CLI prompt.

## References

- `references/claude-code-oauth-reauth.md` — full field transcript with exact
  error strings and the profile-discovery helper.
