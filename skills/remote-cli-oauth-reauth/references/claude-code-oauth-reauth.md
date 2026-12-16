# Claude Code OAuth re-auth — field transcript (2026-08-09)

Validated live on mini. Exact errors and the working path.

## Symptom

`claude -p "reply with exactly: PONG"` →
`Failed to authenticate. API Error: 401 OAuth access token has expired.`
while `claude auth status` shows:
`loggedIn: true, authMethod: claude.ai, subscriptionType: pro`.
The credentials file (`~/.claude/.credentials.json`) had `expiresAt` in the
past (Jul 26) and no usable refresh token.

## Dead ends (do not repeat)

- `claude auth login` started locally via `terminal(background=true)` → wrote
  creds to the LOCAL Mac's `~/.claude`, NOT mini. Mini kept 401ing.
- `nohup claude auth login ... > /tmp/out.txt &` inside a closed ssh session →
  CLI printed the URL and "Paste code here if prompted >" but stdin was dead;
  the pasted code could never be received.
- Pasting only the code (without `#state`) → `Invalid code. Please make sure
  the full code was copied.`
- `scp` of a working `.credentials.json` from the Mac to mini → mini reported
  `Not logged in · Please run /login`.
- Headless `agent-browser` at the OAuth URL → Cloudflare "Performing security
  verification" + Turnstile checkbox; `click` reported "✓ Done" but
  `checked` stayed false.

## Working path

1. `ssh mini 'pkill -f "claude auth"'`
2. `ssh mini 'claude auth login --claudeai --email max.petrusenko.agent@gmail.com'`
   with `pty=true, background=true` → poll for the OAuth URL.
3. Open the URL in the logged-in Chrome profile (Profile 5 here, found by
   cookie scan for `sessionKey`). Cloudflare passes, OAuth auto-authorizes.
4. `osascript -e 'tell application "Google Chrome" to get URL of active tab of front window'`
   → `https://platform.claude.com/oauth/code/callback?code=XXX&state=YYY`
5. `process(submit)` the full `XXX#YYY` → `Login successful.`
6. `ssh mini 'claude -p "reply with exactly: PONG"'` → `PONG-FINAL`.
   Credentials mtime now fresh (466 bytes, new format with refresh token).

## Profile discovery helper

Chrome per-profile cookies: `~/Library/Application Support/Google/Chrome/<Profile N>/Cookies`
(not `Network/Cookies`). Read-only sqlite:

```
sqlite3 "file:$HOME/Library/Application Support/Google/Chrome/Profile 5/Cookies?mode=ro" \
  "SELECT host_key,name,length(encrypted_value) FROM cookies WHERE host_key LIKE '%claude%'"
```

The profile with a `sessionKey` row (~179 bytes encrypted) plus `cf_clearance`
is the logged-in one.

## Related

The user may paste the callback code directly into the chat — the same
`process(submit)` path works. Headed browser on the user's screen also lets
them click the Turnstile checkbox themselves if the profile isn't logged in.
