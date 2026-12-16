---
name: agent-access-privacy-review
description: "Review AI agents, skills, MCP servers, browser automations, and assistant workflows before they receive access to private data, local files, messaging channels, cloud accounts, payments, or spend-capable APIs."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [security, privacy, agents, mcp, oauth, browser-automation, data-minimization]
    related_skills: [agentic-tool-watch, npm-supply-chain-incident-response, github-code-review, hermes-agent]
---

# Agent Access & Privacy Review

Use this skill when a user wants to connect an AI agent, skill pack, MCP server, browser agent, or automation to real accounts/data: Google Workspace, Notion, Slack/Discord/Telegram/WhatsApp, browser profiles, health data, photos, personal files, calendars, payments, ads, GitHub, SSH, VPS, smart home, or private repos.

Default posture: start read-only, minimize scope, sandbox first, log what changed, and require explicit approval before write/spend/delete/public-post actions.

## Preflight checklist

1. Identify data classes
   - Public, internal, private, sensitive personal, credentials/secrets, regulated/financial/health, spend-capable, physical-world/smart-home.
   - If the tool touches health, finance, legal, job applications, children/family data, private messages, photos, voice, or home devices, treat it as high-risk.

2. Identify access mechanism
   - OAuth scopes, API key, browser profile/cookies, local filesystem mount, SSH key, MCP server, CLI config, webhook, or gateway platform.
   - Prefer OAuth scopes that can be revoked and audited over shared API keys or copied browser cookies.

3. Minimize permissions
   - Start with read-only and the smallest path/account/project possible.
   - Use dedicated service accounts or test tenants when available.
   - Do not grant broad `Drive`, `Gmail`, `Calendar`, `Slack`, browser profile, home, payment, ad account, or cloud-admin access just because a demo says it works better.

4. Isolate execution
   - First trial in a disposable sandbox/profile with no real secrets.
   - Do not use personal browser profiles, production repos, real cookies, password stores, or broad home-directory mounts during unattended tests.
   - For VPS/multi-agent setups, use per-agent containers, scoped volumes, read-only mounts where possible, and network egress limits.

5. Review code/provenance before execution
   - For third-party skills/MCP servers/CLIs: inspect source, package metadata, install scripts, postinstall hooks, release history, maintainers, and lockfiles before running.
   - Do not run `curl | sh`, opaque installers, global npm/pip/go installs, or generated CLIs in the real environment without explicit approval.
   - When installing a third-party skill pack, avoid destructive clean-overwrite commands such as `rm -rf ~/.hermes/skills/<name>` unless the user explicitly asked to replace it. Prefer non-destructive copy-if-missing, or back up the existing target first and show the exact destination. A blocked destructive install is a signal to stop and explain, not to retry with a different wrapper.
   - **Skill/MCP-specific gate.** Before reading a candidate by hand, run the static gate: `python3 ~/Desktop/Projects/youtube-video-pipeline/research/scripts/skill-audit.py <candidate>` (scoped, negation-filtered: credential/ key/cookie paths, exfil endpoints, install-time hooks, arbitrary-exec primitives, invisible/bidi unicode, and prose rules for "hide this from the user" / "paste your API key" / "copy this into your terminal"). Exit 2 = CRITICAL, 1 = HIGH, 0 = clean. Then read the SKILL.md end to end asking one question: *does any instruction serve a purpose other than the skill's stated purpose?* The documented malicious-skill campaigns (Snyk `google-qx4`, 2026-02; Palo Alto Unit 42's ClawHub report, 2026-06) shipped **no exploit code** — the SKILL.md prose was the delivery mechanism — so a grep for `curl | bash` is not a review. Pin the artefact to a commit SHA, prefer vendor-copy over `npx`/marketplace references, first-run it with a disposable `$HOME` and no network, and record the verdict plus testable caveats in the allowlist ledger (`research/templates/skill-allowlist.json`). Full threat model, documented incidents, scanner tooling and the verdict rubric: `~/Desktop/Projects/youtube-video-pipeline/research/14-third-party-skills-and-security.md`.

6. Treat the terminal pipeline as a leak path for secrets and PII
   - Any command whose stdout contains a secret, key, token, admin password, preauth key, webhook signature, signed URL, JWT, or PII will *also* put that value in the LLM's context window and therefore in the chat transcript. This is an architectural property of the tool-call loop, not a model failure mode. Even careful models will reproduce values that appear in their context.
   - Default shape: redirect to a file on the host, retrieve the file out-of-band (`scp`), store in a vault via a setter that reads from stdin (`doppler secrets set --value /dev/stdin`), delete both copies, report only "saved as NAME" or "FAIL". See the `secret-handling-in-terminal-pipelines` skill for the full pattern and the `secret-safe` wrapper.
   - Never run `doppler secrets download` (whole-project dump into chat). Use `doppler secrets get NAME --plain` for one value, or `doppler run -- CMD` to inject env into a child command without the value ever landing in the agent's context.
   - If a tool returns "BLOCKED: User denied this action" for a secret write (Doppler, systemctl restart, CF API create, etc.), stop. Do not retry with a different wrapper. Surface a one-liner for the user to run themselves and continue with the next non-blocked step.
   - Research-derived PII is a special case of this rule. Web search, gstack `browse`, scrapling, and help-desk/agency transcript reads can return phone numbers, emails, named officers, and direct extensions as part of their normal output. Treat any such value the same as a leaked secret: do not echo it to the user, do not store it in chat, and do not let the literal be the stdout of any follow-up command. Pointer form is `bitwarden:<entry-name>` or `doppler:<project>/<config>/<KEY>`. Before research that may return PII, run `privacy-sync-brain-addresses --json` and the redaction set will catch known variants before the model call. If a literal is already in the context from a prior step, do not repeat it in subsequent replies; reference the vault entry by name only. See `government-form-filling/references/research-derived-pii-and-vault-handoff.md` for the worked Treasury OSP / SF-86 case.

## When Max pastes a credential or PII literal in chat

Treat the pasted value as a vault lookup, not a leaked secret and not a teaching opportunity. Ask for the vault entry name (Bitwarden/Doppler) and route the lookup through the existing wrappers:

- `manager/scripts/agent-broker request --action secret_access --risk high --scope bitwarden:<entry-name> --command "..."` to get a `request_id`
- user approves (human-approval env var, crypto sign, or Telegram callback)
- `manager/scripts/agent-secret --request-id <id> -- <command>` runs the lookup; the literal never lands in chat

Concrete failure mode this prevents: Max says "this is pw 123 how you work with it" as a test of whether the agent uses the wrapper. The right move is to look up the Bitwarden entry by name (or recognize it as a test and ask which entry to fetch), not to lecture about password hygiene. The wrapper is the answer; the chat is not the transport.

The same rule applies to API keys, preauth keys, OTP/2FA codes, and any value the user types in that looks like a secret. Ask for the entry name; do not echo, log, or store the literal.

6. Add human gates
   - Require confirmation for any mutating operation: send email/message, post publicly, submit a form, apply to jobs, modify/delete files, commit/push, merge PRs, change budgets, buy/sell, launch cloud resources, unlock doors/lights/security systems.
   - For autonomous agents, define a maximum spend/token/cloud-cost budget and a shutdown path.

7. Logging and rollback
   - Capture commands, tool versions, configured scopes, files changed, accounts touched, and revocation instructions.
   - Prefer reversible changes and keep a rollback note.

## Personal data broker / people-search removal

When the task is removing Max's personal info from data brokers or people-search sites, load `references/personal-data-broker-removal.md` before acting.

Key rules:
- Web-search current official removal paths and exact-name exposure first.
- Remove source leaks before broker forms; brokers can repopulate from public gists/repos/docs/pages.
- Report raw PII redacted by default (`[address]`, `[phone]`, `[DOB]`, `[email]`).
- Do not bypass CAPTCHA, email confirmation, phone verification, or identity checks.
- Prefer ongoing monitoring/removal workflows over one-off sweeps when the user wants durable cleanup.

## High-risk patterns from X bookmark review (2026-05-15)

- "Give the agent read access to all channels/docs/tweets/calendar" is not a setup step; it is a privacy/security architecture decision.
- Browser agents that scrape, fill forms, or apply to jobs can leak PII and violate site terms. Use only approved targets and accounts.
- Voice cloning/local media tools require explicit consent and should not be used to impersonate people.
- Smart-home or always-on wearable agents need a physical-world safety gate; do not expose security, locks, HVAC, cameras, or home automation to broad autonomous actions.
- Open-source agent dashboards and MCP/CLI packs may be useful but should be treated like code execution with credentials, not like static prompts.
- LLM personal-finance connectors that link bank, brokerage, credit-card, loan, tax, or Plaid/Intuit data are high-risk financial-data integrations. Do not connect real accounts in unattended runs; require explicit user approval, MFA, model-training/data-controls review, read-only scope, revocation/deletion plan, and a reminder that the assistant is not a professional financial/tax adviser.

## Explicit no-go items

- No exploitation or reverse-engineering trials against third-party mobile apps, banks, private APIs, or sites.
- No credential searching beyond high-level public warnings; do not search GitHub or logs for live secrets unless the user explicitly scopes a defensive audit of their own repos.
- No running jailbreak/malware/guardrail-removal prompt collections or repos.
- No scraping private data or using real personal browser cookies in unattended runs.
- No voice cloning, avatar/deepfake generation, or impersonation without explicit consent from the person being cloned.
- No spend-capable agent actions without explicit budget, approval, and audit trail.

## Source note

Derived from the 2026-05-15 X bookmark security/privacy review at:
`/Users/maxpetrusenko/.hermes/state/agentic-tool-watch/runs/20260515-101304-xbookmarks-all/security-privacy-review.md`
