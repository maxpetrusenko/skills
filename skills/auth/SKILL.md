---
name: auth
description: Use when any auth, login, 401/403, "not logged in", "session expired", token-expired or credential problem appears (Claude, Codex, gh, Google/gws, Doppler, Keychain, Hermes pools, browser sessions). Run fleet-auth first. Ask Max only on exit 77.
---

# auth

The fleet has a deterministic auth manager. Do not improvise logins and do not ask Max how to log in.

Short command: `auth ensure claude|codex|gh|doppler`, `auth ensure gmail --account <addr>`, `auth ensure browser --profile <lane>`, `auth status --fleet` (same as `fleet-auth`, same exit codes). A PostToolUse hook already runs `auth ensure <service>` when tool output shows an auth failure and tells you the result in `additionalContext`: "retry the step" means retry once; "needs Max" means report the entry and class and stop. If you see that message, do not run the login yourself.

## Steps

1. Run `fleet-auth status --json` (add `--host pro|maxiclaw|uniclaw`, `--service S`, `--id X`, `--automation N` to narrow). It reads recorded state and does not probe.
2. Run `fleet-auth ensure --service S` (or `--id X`). It probes with a real authenticated operation and the expected identity, recovers within bounds, and verifies.
3. If it is still red and the exit is 75, wait for the next cycle or run `fleet-auth repair --id X` once (ignores cooldown, one cycle).
4. Exit codes: `0` ok, `75` temporary (lock held, cooldown, network): retry later, do not escalate, `77` a human is needed, `1` tool error: run `fleet-auth doctor`.
5. Only on exit 77: tell Max the entry id and the recorded class (`2fa`, `passkey`, `qr`, `captcha`, `consent`, `restricted`, `revoked`) and the one action that class needs. Nothing else.
6. Before an automation that needs auth, wrap it: `with-auth <automation> [--rerun "<cmd>"] -- <cmd...>`. On 75 or 77 the job skips cleanly and is recorded as blocked with its re-run command (default: the wrapped command; for LaunchAgents use `--rerun "launchctl kickstart gui/$(id -u)/<label>"`); the worker re-runs it exactly once after recovery and logs the outcome.
7. The matrix of every machine and service: `~/.agent-fleet/state/auth/fleet.json` on maxiclaw (HTML copy on the tailnet via host-report).

## Rules

- Never copy `auth.json`, refresh tokens or keychain items between hosts. Never print or paste credential values.
- Mercor sign-in entries never go to Telegram; ledger and log only.
- A wrong account is not recoverable by re-login: report the expected and actual identity.
- Alerts go through `fleet-alert` only; never send Telegram directly from an auth fix.
- The same commands exist as MCP tools (`fleet_auth_status|check|ensure|repair|doctor` on server `fleet-auth`) when the MCP is installed.
