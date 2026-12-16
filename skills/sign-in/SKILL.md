---
name: sign-in
description: Agent-driven sign-in to any website for Max (Google, Okta/SSO, saved passwords, app tiles) on the machine whose browser holds the session. Use whenever a page or task needs Max signed in - "sign in", "log in", "okta", "sso", "studio sign in", "session expired". The agent reads the page and decides; site recipes are hints, not scripts.
---

# sign-in

The agent drives the sign-in itself: it looks at the page, picks the method, clicks, and checks the result. There is no per-site script. `sites/<name>.md` holds short hints for known sites (URLs, button names, which account, quirks). An unknown site needs no recipe; follow the same loop.

## Where it runs
- Run it on the host whose browser you are signing in (AGENTS.md "Sign-in runs local"). From pro, start the agent on that host, e.g. in tmux there: `claude -p "/sign-in mercor"` or `claude -p "sign Max in to <url> using the sign-in skill"`.
- Mercor/Johto = uniclaw. Google lanes = maxiclaw. MacBook-only sessions = pro.
- Never drive the GUI from a Claude Code Terminal window that Max is using; use a dedicated automation path.

## Tools (in order)
1. `cua-driver` (daemon via `open -n -g -a CuaDriver --args serve`; check `cua-driver permissions status`):
   - `list_windows` / `get_window_state {pid, window_id, query:"sign in"}` reads the page as an AX tree plus a screenshot.
   - Act with `element_token` / `element_index` clicks, then re-read after every action.
2. A visible pointer when the page ignores AX clicks: `desktop-input` (uniclaw) or `/Users/Shared/odin/smooth_move`, then a click.
3. `google-sso --url <page>` (maxiclaw) as a shortcut for a plain Google chooser.
- Navigate in the already-open browser window. Open a new tab if needed; never close Max's tabs and never launch a second browser instance.

## Loop
1. Open the target URL (recipe start URL, or the task's page). Prefer the org/site root over pasted OAuth links: `state`/`nonce`/`code_challenge` values are single-use.
2. Read the page. Already signed in -> done.
3. Pick a method in Max's preference order (AGENTS.md):
   1. Google One Tap
   2. "Continue with Google"
   3. Okta/SSO
   4. Saved password
4. Act, then re-read. Repeat for each screen: account chooser, app tile, email field, password field.
5. **Email/username:** type only the identifier from the recipe or GBrain. Unknown -> stop and ask.
6. **Password (a failed login is NOT a blocker; walk this ladder before needs_human, Max 2026-11-17):**
   1. Browser autofill: click the field, pick the saved-password suggestion (Brave/Chrome dropdown or key icon). Use cua-driver / desktop-input when the DOM click doesn't open the dropdown.
   2. Doppler: site key first (`<SITE>_USERNAME/_PW`, e.g. `BCPS_FOCUS_*`, `SUFS_*`), then `MY_PW` + `MY_USERNAME_ALTS`. Read from **pro `api_keys/dev`**; mini `api_keys/prd` MY_PW is a DIFFERENT value. Fill only with `agent-browser-auth fill-env` (env var, never argv). Max 2 tries per username/password pair.
   3. Recover: "Forgot User ID" / "Forgot password" -> read the email in Max's Gmail (Gmail connector or `gws` signed in as max.petrusenko@gmail.com, not leramuradyan) -> set the new password to pro `MY_PW` (or a new value) and save `<SITE>_USERNAME/_PW` to Doppler `api_keys/prd` + `dev`.
   4. Only then needs_human, with the exact on-page error and which rungs were tried.
   Before any renew/apply flow, check the account's status page (e.g. "Application Status") so you don't redo work that's already done.
7. **Push / 2FA / passkey / captcha:**
   - Okta Verify or another push: ping Max (`hermes send telegram "<site>: approve the sign-in push"`) and wait up to 3 min, re-reading every ~10 s.
   - SMS code: read it from Messages `~/Library/Messages/chat.db` on the mini (or pro over ssh). Only the code goes into the field, never into logs.
   - Passkey entry: stop and hand over.
   - Captcha: `captcha-solver` skill.
8. **Consent screens:** Max approved submitting sign-in for known recipe sites. Third-party OAuth consent for a new app -> ask first.
9. **Verify:** the target app's signed-in view is visible (AX text or URL). Report one line: `status=signed_in|needs_human|error site=<x> step=<last screen> url=<url>`.

## Rules
- No credentials in args, logs, chat or recipes. Doppler values go in through `agent-browser-auth fill-env` only (Max approved, 2026-11-17). Bitwarden `aac` stays per-request approval.
- Leave the window open on needs_human so Max can finish.
- Log each run to `~/.agent-fleet/logs/sign-in.log` with timestamp, site, steps and status. No secrets.
- New site learned -> add `sites/<site>.md` (5-10 lines). Keep this file generic.
