# Claude Code OAuth Re-Auth on the Mini (field-tested 2026-08-09)

When mini's `claude` CLI returns `401 OAuth access token has expired` on real
API calls, re-auth with this flow. The naive paths fail in specific ways; the
headed-browser path below is the one that worked.

## Diagnose first (status lies)

- `claude auth status` can report `loggedIn: true` while the token is actually
  expired. The real test is a live API call:
  `claude -p "reply with exactly: PONG"` → `PONG` = good; `401 ... expired` = re-auth.
- Credentials live in `~/.claude/.credentials.json` ON THE HOST that owns them.
  Copying the file from another host does NOT work (file format differs and the
  auth state is tied to that host's `~/.claude.json` oauthAccount block).

## Critical gotcha: where the login command runs

`terminal(command="claude auth login ...", background=true, pty=true)` executes on
the **local** machine, not on the host you intend. This session's first attempt
printed "Login successful" and wrote credentials to the main Mac while mini
stayed expired. To re-auth a REMOTE host the login must run inside ssh with a
live PTY:

```
terminal(background=true, pty=true, command="ssh mini 'export PATH=...; claude auth login --claudeai --email <acct>'")
```

## OAuth code lifecycle

- The printed authorize URL is bound to the running login process's
  code_challenge + state. Killing the `claude auth` process invalidates that
  URL. If you kill it, restart login and get a FRESH URL; the old code is dead.
- The CLI wants the FULL `code#state` — pasting only the bare code yields
  `Invalid code. Please make sure the full code was copied.`

## Why headless automation fails here

claude.ai's OAuth sits behind a Cloudflare Turnstile "Verify you are human"
challenge. Headless browsers (agent-browser, the local 2captcha MCP's Selenium)
never pass: checkbox clicks register but the box never flips. The local
`2captcha-mcp-captcha-solver` solves reCAPTCHA v2 only, not Turnstile, and its
browser sessions are in-memory per MCP process (a new client invocation loses
the session). Do not fight Turnstile — use the headed logged-in profile instead.

## Working flow (headed Chrome with the agent profile)

1. Find the Chrome profile with a live claude.ai session:
   `python3 -c` against `~/Library/Application Support/Google/Chrome/<profile>/Cookies`
   (SQLite, read-only mode) looking for `sessionKey` + `cf_clearance` on
   `.claude.ai`. Profile 5 is the agent profile
   (`max.petrusenko.agent@gmail.com`).
2. Start login on the target host (see gotcha above). Poll the PTY process for
   the authorize URL.
3. Open the URL in headed Chrome with that profile:
   ```
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --profile-directory="Profile 5" "$OAUTH_URL"
   ```
   (background process; do NOT use `&` in a foreground command).
4. The profile auto-authorizes (it is already logged in; no captcha).
   Read the callback code from the active tab:
   ```
   osascript -e 'tell application "Google Chrome" to get URL of active tab of front window'
   # -> https://platform.claude.com/oauth/code/callback?code=...&state=...
   ```
5. Submit the FULL `code#state` to the waiting CLI via
   `process(action="submit", data="code#state", session_id=...)`.
6. Verify ON THE TARGET HOST with a real call:
   `claude -p "reply with exactly: PONG-FINAL"` → expect `PONG-FINAL`.
   Check `~/.claude/.credentials.json` mtime is fresh.

## Max's stated preference

Max explicitly wants the headed browser path for auth walls so he can see and
help ("use headed browser chrome with maxs' agent profile it has logged in
claude"; "use headed browser when issues so i can help"). Prefer the
already-logged-in Chrome profile over headless/captcha automation for OAuth
flows.
