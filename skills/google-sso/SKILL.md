---
name: google-sso
description: Sign in with Google on maxiclaw via cua-driver and the real mouse pointer. Use when a task needs "Sign in with Google", the Google account chooser, or max.petrusenko@gmail.com picked on a login page.
---

# google-sso

Run on maxiclaw (`ssh mini` from pro): `~/.agent-fleet/bin/google-sso`.

- `google-sso --chooser` opens accounts.google.com/AccountChooser, picks max.petrusenko@gmail.com, ends on myaccount.google.com.
- `google-sso --url <page>` clicks that page's "Sign in with Google" button, then picks the account in the popup/tab.
- `--account EMAIL` overrides the account. `--allow-consent` clicks Allow on third-party consent screens (off by default: returns `consent_required`).
- Output: one JSON line `{status, step, url, screenshot, account, run_dir}`. Status: signed_in, needs_human, consent_required, account_not_found, error.
- needs_human = password, passkey, 2FA or captcha page. Leave the window open and hand to Max. Never type credentials.
- Moves the real pointer (cua-driver desktop scope), so it takes the foreground; do not run it while Max is typing.
- Details: manager repo `docs/google-sso.md`.
