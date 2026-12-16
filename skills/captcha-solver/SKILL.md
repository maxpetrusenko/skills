---
name: captcha-solver
description: Solve captchas on a live browser page via 2Captcha (hCaptcha, reCAPTCHA v2/v3/invisible, Cloudflare Turnstile). Use when blocked by a captcha, "captcha", "hCaptcha", "reCAPTCHA", "Turnstile", "blocked by captcha", or an apply form captcha, on mini.
---

# CAPTCHA solver (2Captcha)

Approved by Max for captcha-blocked browser tasks. Runs on mini against a live browser page over CDP, or imported into Playwright scripts. Never use it on a site where the task did not authorize the action; solving a captcha is not submit approval.

## When to use
Page blocked by hCaptcha, reCAPTCHA v2/v3/invisible or Cloudflare Turnstile (apply form, signup, gated page). Not for image/text captchas outside these widgets, not for logins that Max must do.

## Commands (on mini; `ssh mini` then)
```
PY=/opt/homebrew/bin/python3.14   # has playwright; system python3 does not
S=~/.hermes/scripts/captcha/solve_captcha.py
$PY $S --balance                                   # {"balance": 2.9}
$PY $S --cdp http://127.0.0.1:<port> --url-match <substring of page url>
```
Prints JSON `{type, sitekey, solved, ms, balance_after, invisible, task_id, attempts, fields_set, callbacks_fired}`. Exit 0 solved, 1 failed. Takes 25-130 s. Run it in the foreground and wait; never as a fire-and-forget background job.
Find the CDP port of your own browser (agent-browser session or your Playwright `--remote-debugging-port`). Do NOT attach to a browser another agent owns (e.g. `li-p3` on 9333) without its owner.
In a Playwright script: `sys.path.insert(0, "~/.hermes/scripts/captcha"); from solve_captcha import solve_on_page; r = solve_on_page(page)`, then click the form submit yourself.

## Rules
- Key is `APIKEY_2CAPTCHA`. Never print it, pass it as an argument, commit it, or put it in MCP/client config. The script loads it at runtime: env, then `~/.hermes/.env` on mini (mode 600, not in git), then `doppler` (api_keys/dev; mini token cannot read it, so the .env entry is the working path).
- The token is bound to the browser User-Agent: the script sends the page UA to 2Captcha; keep using the same browser for the submit. Do not swap UA between solve and submit.
- Invisible vs visible is detected from the widget (`data-size`, iframe `size=`). Wrong guess makes servers reject the token (Lever hCaptcha wants visible).
- Cost about $0.003 per solve; balance is low (about 2.9 USD). Solve once per form; do not pre-solve.
- Every task is logged (task id, type, host, no key) to `~/.hermes/scripts/state/captcha-solver.log`.

## Failure handling
Max 2 attempts, 180 s cap inside the tool. If `solved` is false, or the site rejects the token ("error verifying"), report the JSON and the site message and stop. Do not loop, do not retry in new sessions. Status for ledgers: `blocked_captcha`.
