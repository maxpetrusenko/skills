# Preserving Logged-In Chrome Sessions (CDP attach, cookie verification)

Field-tested 2026-08-14 while trying to attach browser automation to a
logged-in Chrome (Medium deploy task). Session was on Mac mini, later
verified on main Mac. These are the durable rules; the failure story is
the warning.

## Rule 1: NEVER kill/restart Chrome to add a debug port

The temptation: "Chrome has the session but no `--remote-debugging-port`,
so restart it with one and attach via CDP."

Why this is a session killer:

- Chrome refuses `--remote-debugging-port` on the DEFAULT data directory:
  `DevTools remote debugging requires a non-default data directory. Specify this using --user-data-dir.`
- Copying the profile to a new dir (e.g. `~/chrome-medium-p3`) does NOT
  carry auth: cookie decryption keys are bound to the original Keychain
  entry, and headless/background launches hit `errKCInteractionNotAllowed`
  (-25308).
- **A "real profile" launch that comes up LOGGED OUT: read the launcher's own
  Chrome args before blaming the profile.** Automation CLIs often add
  `--use-mock-keychain --password-store=basic` to the Chrome they spawn; those
  flags replace the login-keychain key that macOS cookie decryption needs, so a
  genuinely signed-in profile loads with no usable cookies. The tell is landing
  on the provider's sign-in page immediately after a successful profile launch.
  Confirm by grepping the spawned process args
  (`ps -eo args | grep '[C]hrome' | grep -o -- '--use-mock-keychain\|--password-store=[^ ]*'`).
  This is a launcher-flag problem, NOT evidence that the profile holds no
  sessions — do not report it as the latter.
- **The debug-port refusal is version-gated, not a config mistake.** Since
  Chrome 136 a remote debugging port on the DEFAULT data directory is refused
  unconditionally; a non-default `--user-data-dir` is the only way to get one.
  Treat "no CDP endpoint on the user's running browser" as expected on a modern
  Chrome and stay on the AX/JXA lane rather than engineering around it.
- Most importantly, `sid`/`uid` session cookies for sites like Medium can
  be in-memory only (or the process holds the only live handle). Killing
  Chrome destroys them. The session is GONE and the user has to log in
  again by hand.

If the user says "the session is not live anymore / you broke the auth",
this is almost always what happened: the agent killed/restarted the
browser that held the session.

## Rule 2: Verify a session is live WITHOUT touching the browser

Do NOT `strings` the cookie DB. Table names and row references contain
e.g. "medium" and produce false positives ("21 refs" was table names, not
cookies). Query the SQLite `cookies` table properly:

```bash
# On the host where Chrome lives:
sqlite3 ~/Library/Application\ Support/Google/Chrome/<Profile>/Network/Cookies \
  "SELECT host_key, name, length(encrypted_value) FROM cookies WHERE host_key LIKE '%medium.com' AND name IN ('sid','uid');"
```

- Real live auth = non-empty `sid` (session id) + `uid` rows with
  meaningful encrypted_value lengths (Medium: sid ~115, uid ~51).
- Also usable as a non-destructive probe: does the DB exist, which
  profiles hold the site, are the auth cookies present at all.
- **Never decrypt Chrome cookies via Keychain (`Safe Storage`)** from
  agents or scripts — use a dedicated automation Chrome profile or check
  session state via the behavioral AppleScript/AX probe below.

Behavioral probe without JS: reload the tab via AppleScript and check the
URL stays on the authenticated path (e.g. `medium.com/me/stories` stays;
logged-out redirects to sign-in). This only works if the session is
already live; it never revives a dead one.

## Rule 3: Use the browser lanes you already have instead of patching tools

The user's own correction (verbatim intent): "you have skills and browser
agents.. have you used that or no?" Meaning:

- Prefer `logged-in-browser-automation` lanes (JXA/AppleScript JS
  execution, computer_use AX tree) and the browser agent CLIs BEFORE
  restructuring the remote host.
- Do NOT patch Hermes internals (e.g. `computer_use/tool.py` approval
  bypass on a remote host) to make a headless session work. It modifies
  the remote install's security posture and is usually the wrong fix: the
  existing JXA/AX lanes do not need it.
- On the mini, remote one-shot Hermes (`hermes chat -Q`) blocks
  computer_use clicks/types on TUI approval prompts; that is a sign to use
  the JXA/AppleScript lane on the live browser instead, not to disable
  approvals.

## Rule 4: Main Mac UI is off-limits without explicit OK

Never open windows / launch UI apps / restart browsers on Max's personal
Mac (the main Mac) without asking. It is his desktop and the control
plane; work runs on mini/maxiclaw. See multi-host-hermes-orchestration.
One "why you open windows on my mac?" is one more than budget allows.

## Screen capture notes (main Mac)

- `screencapture` and computer_use vision captures can return 0x0 / "could
  not create image" when TCC screen recording is denied for the caller.
  AX-tree captures still work (elements come back even at 0x0) — fall back
  to `mode=ax` + AppleScript URL/title probes.
- Chrome's "Allow JavaScript from Apple Events" may be OFF; then
  `execute ... javascript` throws error 12. Options: read state via AX +
  AppleScript window/tab titles, or ask the user to enable it once
  (View > Developer > Allow JavaScript from Apple Events).
