---
name: agent-service-identity-setup
description: Set up a separate service-style identity for an autonomous agent across GitHub, Google, browser sessions, and secret storage. Use when an agent gets its own email/phone/account and needs repo access, OAuth tokens, browser login sessions, and secrets saved safely before use.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [agent, identity, auth, github, google, doppler, gstack, secrets, service-account]
    related_skills: [hermes-agent, github-auth, google-workspace, compliant-browser-research-runner, gstack]
---

# Agent Service Identity Setup

Use this when the user wants to give an autonomous agent its own operational identity: email, phone number, GitHub account, Google login, browser sessions, repo permissions, API tokens, and secret storage.

This is not generic GitHub auth and not generic Google Workspace OAuth. It is the coordination layer for building a safe identity boundary around an agent.

## Core model

Treat the agent like a junior engineer/service account:
- The agent owns day-to-day accounts and tokens.
- The human owns recovery: recovery email, recovery codes, passkeys, account ownership, org admin.
- The agent gets repo/service access by explicit invitation and least privilege.
- Branch protection and approval gates limit damage even when the agent has write access.

## Mandatory stop-gate: secret sink first

Before creating new tokens, verify there is a working secret sink.

Preferred sink: Doppler.

```bash
command -v doppler || echo "doppler missing"
doppler --version 2>/dev/null || true
doppler projects 2>&1 | head -80
```

If Doppler fails, do not create GitHub/API tokens yet. Fix auth or get a service token first.

Common Doppler failure on macOS:
- `Unable to retrieve value from system keyring`
- existing `~/.doppler/.doppler.yaml` may contain a token, but it can still be invalid when isolated from keyring state
- `doppler login` may fail against the existing config before opening the browser

Useful diagnostics:

```bash
printf 'DOPPLER_TOKEN present: '; [ -n "$DOPPLER_TOKEN" ] && echo yes || echo no
find ~/.doppler -maxdepth 3 -type f 2>/dev/null | sed 's#^#- #' | head -40
```

To bypass a broken default config during login, use a fresh config dir and let the human complete browser auth:

```bash
mkdir -p /tmp/hermes-doppler-login
DOPPLER_CONFIG_DIR=/tmp/hermes-doppler-login doppler login --overwrite --no-copy --scope / -y
```

If the browser login cannot complete unattended, ask for one of:
- target Doppler project/config plus human-completed login
- Doppler service token with write access to the target project/config
- permission to create a fresh project/config and have the human approve login

## Preflight

Load/use these skills as applicable:
- `github-auth` for GitHub PAT/gh/git details
- `google-workspace` for Gmail/Calendar/Drive OAuth
- `gstack` or `compliant-browser-research-runner` for browser-driven account setup and challenge/handoff handling
- `hermes-agent` if configuring Hermes itself or its env/tooling

Run basic checks:

```bash
command -v gh || echo "gh missing"
gh auth status 2>/dev/null || true
command -v doppler || echo "doppler missing"
doppler projects 2>&1 | head -80 || true
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
[ -x "$B" ] && "$B" status || echo "gstack browse missing"
```

## Recommended setup order

1. Confirm scope:
   - GitHub only
   - GitHub + Google Workspace
   - full identity pack: GitHub + Google Workspace + X/browser sessions + other services
2. Verify secret sink works.
3. Verify browser session for the agent account with gstack.
4. Create GitHub token or authenticate `gh` as the agent.
5. Save the token immediately to Doppler.
6. Invite the agent account to repos/orgs with least privilege.
7. Verify clone/read/write/PR behavior on a harmless branch.
8. Set up Google Workspace OAuth only if Gmail/Calendar/Drive/Docs access is needed.
9. Save OAuth/client metadata according to the user's secret policy.
10. Record non-secret status to a local runbook/status file if the flow is interrupted.

## GitHub permissions

Prefer an agent-owned GitHub account or GitHub App, not the human's token.

For repo inspection:
- Contents: read
- Metadata: read
- Issues/PRs: read if needed

For PR-writing repos:
- Contents: read/write so the agent can push branches
- Pull requests: read/write
- Issues: read/write only if triaging issues
- Actions: read by default, write only if it must rerun/trigger workflows

Protect default branches:
- require PR before merging
- require status checks
- optionally require human approval
- disable force pushes
- restrict direct pushes to `main`/`master`

Use branch names like:
- `agent/fix-auth-bug`
- `hermes/update-docs`

## Google Workspace/OAuth

Use `google-workspace` for Gmail/Calendar/Drive/Docs. Ask what scopes are actually needed. Do not request broad Workspace access by default.

Remember:
- OAuth setup needs a Google Cloud desktop OAuth client unless using an app-password email-only path.
- Human/passkey/2FA approval may be required.
- Sending email or creating/deleting calendar events still needs explicit user approval at action time.

## Browser automation rules

Use gstack headed browser for account setup and verification when the user asks for human-click style browsing.

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" status
"$B" snapshot -i
"$B" goto https://github.com/settings/tokens
```

Stop and request human takeover for:
- CAPTCHA
- passkey/2FA prompt
- suspicious login/checkpoint
- rate-limit/account warning
- any prompt that would disclose recovery credentials or irreversible account settings

Do not try to bypass challenges. Use handoff/resume or stop.

## Secret naming

Use clear, service-level names unless the user has a project convention:
- `GITHUB_TOKEN`
- `GOOGLE_CLIENT_SECRET_JSON` or `GOOGLE_CLIENT_SECRET_PATH`
- `GOOGLE_TOKEN_JSON` if storing the OAuth token externally
- service-specific tokens without unnecessary prefixes unless the user wants namespacing

After writing secrets, verify with a non-printing or redacted read. Never echo full tokens back to chat.

## Interruption artifact

If blocked, write a no-secrets status file, for example:

```bash
mkdir -p ~/.hermes/state
cat > ~/.hermes/state/agent_identity_setup.md <<'EOF'
# Agent identity setup status

Account identity:
- Email:
- GitHub:

Verified:
- gstack browser:
- Doppler:
- gh CLI:

Blocked on:
- 

Next safe step:
- 
EOF
```

Never store raw tokens in this file.

## Completion checklist

- Secret sink verified before token creation.
- Agent browser session verified.
- GitHub token created under agent identity, scoped to needed repos only.
- Token saved in Doppler and not printed.
- Repo permissions match intended read/write lanes.
- Default branch protections prevent direct damage.
- Google OAuth scopes are minimal and verified, if used.
- Human-owned recovery remains intact.
- A no-secret status note exists if setup was interrupted.
