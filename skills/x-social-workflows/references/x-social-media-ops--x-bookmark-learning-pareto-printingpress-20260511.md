# X Bookmark Learning — Pareto Code, Credential Pools, Printing Press (2026-05-11)

Use this as a compact evidence bank for future read-only bookmark scans that surface Hermes/OpenRouter or agent-native CLI tooling.

## Cron delivery nuance

When the bookmark-learning lane runs as a Hermes scheduled job and the prompt says delivery is handled automatically, do **not** call `send_message` yourself. If a durable change was made or a high-value item needs Max approval, write the local report and return `SENT` as the final answer so the scheduler delivers the configured output. Return `NO_REPORT` only when nothing actionable was changed/found.

## Pareto Code / OpenRouter

Provenance:
- X: `https://x.com/Teknium/status/2053274281287852312`
- Hermes docs: `https://hermes-agent.nousresearch.com/docs/user-guide/configuration#openrouter-routing--pareto-code-for-auxiliary-tasks`
- OpenRouter docs: `https://openrouter.ai/docs/guides/routing/routers/pareto-router`

Findings:
- Hermes local checkout already supports OpenRouter Pareto Code via `openrouter/pareto-code` and `openrouter.min_coding_score`.
- Local source confirmed `hermes_cli/config.py` default `openrouter.min_coding_score: 0.65` and `agent/transports/chat_completions.py` only emits the Pareto plugin for `model == "openrouter/pareto-code"`.
- Main-agent `provider_routing` / `openrouter.min_coding_score` do not propagate to auxiliary tasks; set `auxiliary.<task>.extra_body.plugins` per task.

Safe action boundary:
- Do not autonomously switch Max's main model/provider to Pareto Code in a bookmark cron. Report it as an option unless the user explicitly asked to change routing.

## Credential Pools

Provenance:
- X: `https://x.com/Teknium/status/2053140819482476877`
- Hermes docs: `https://hermes-agent.nousresearch.com/docs/user-guide/features/credential-pools`

Findings:
- Pools rotate same-provider credentials before fallback providers activate.
- Useful CLI surface: `hermes auth list`, `hermes auth add <provider> --api-key ...`, `hermes auth add anthropic --type oauth`, `hermes auth reset <provider>`.

Safe action boundary:
- Do not add/remove/list sensitive credential material in a read-only bookmark cron unless the task explicitly asks for auth maintenance.

## Printing Press / agent-native CLI library

Provenance:
- X: `https://x.com/garrytan/status/2052434681363321056`
- Source site: `https://printingpress.dev/`
- Repos: `https://github.com/mvanhorn/cli-printing-press`, `https://github.com/mvanhorn/printing-press-library`

Findings from GitHub API/raw README:
- `mvanhorn/cli-printing-press`: MIT, active, Go-based CLI factory; install path uses `go install github.com/mvanhorn/cli-printing-press/v4/cmd/printing-press@latest` plus skill installation through `npx skills add ...`.
- `mvanhorn/printing-press-library`: catalog of many generated CLIs; includes auth/public-surface services such as X/Twitter, Stripe, Mercury, Google Ads/Search Console, Slack, Notion, Shopify, etc.

Recommended handling:
- High-value but approval-needed. Do not run installer paths or grant service credentials from the bookmark lane.
- If Max wants follow-up, static clone/audit into a sandbox first:

```bash
SANDBOX="$HOME/.hermes/state/x-bookmarks/printing-press-audit"
mkdir -p "$SANDBOX"
git clone --depth 1 https://github.com/mvanhorn/cli-printing-press "$SANDBOX/cli-printing-press"
git clone --depth 1 https://github.com/mvanhorn/printing-press-library "$SANDBOX/printing-press-library"
# inspect README/install/package manifests before any go/npx execution
```

## Browser-use note

Provenance:
- X: `https://x.com/heynavtoor/status/2053388575526527143`
- Repo: `https://github.com/browser-use/browser-use`
- PyPI: `browser-use`

Finding:
- High-adoption MIT browser-agent framework, but README includes cloud/stealth/proxy/CAPTCHA and auth-profile sync paths. Treat as disposable-profile/local-test-page sandbox only unless Max explicitly approves real-browser or cloud use.
