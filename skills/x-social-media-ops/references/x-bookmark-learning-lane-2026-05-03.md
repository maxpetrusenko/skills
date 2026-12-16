# X bookmark learning lane — 2026-05-03 field note

Session trigger: Max asked if Hermes could see his X bookmarks, then asked to run the regular learning/websearch/ticket/brain lane manually and automate it locally and on minis.

## Verified access

- Working lane: local MacBook Pro with `bird --chrome-profile 'Profile 2'`.
- Verified account: `@petrusenko_max`.
- Manual scan fetched 30 recent bookmarks; 24 were classified actionable.
- Raw state path pattern: `~/.hermes/state/x-bookmarks/bookmarks-YYYYMMDD-HHMMSS.json`.
- Report path pattern: `~/.hermes/reports/x-bookmarks/scan-YYYYMMDD-HHMMSS.md`.

## Useful outcome

The strongest bookmark cluster was Hermes ecosystem material: v0.12 Kanban, OpenRouter response caching, community repo roundups, Skill Factory, HUD/control-interface variants, CaMeL fork, Maestro, and self-evolution experiments.

Safe immediate actions:

- Update local Hermes when source review shows a merged useful PR and repo state is safe.
- Enable OpenRouter response cache when OpenRouter is used:
  - `hermes config set openrouter.response_cache true`
  - `hermes config set openrouter.response_cache_ttl 300`
- Patch skills/manager/brain with source-backed findings.

Do not auto-install from bookmarks:

- Third-party Hermes dashboards/control interfaces/forks that touch auth, control surfaces, browser state, or duplicate local workflows.
- Anti-bot or scraping-bypass tools advertised as evading Cloudflare/bot defenses.
- Financial/tax/law advice without primary-source verification.

## Automation shape used

A read-only scanner script can:

1. Verify account with `bird --chrome-profile 'Profile 2' whoami`.
2. Fetch bounded bookmarks JSON.
3. Resolve `t.co` links.
4. Classify risk/topic/actionability.
5. Maintain a seen-ID ledger so cron processes only new bookmarks.
6. Emit a compact JSON payload for a Hermes cron job.
7. Write raw JSON + markdown reports.

Cron prompt pattern:

- `ok=false/auth_failed/fetch_failed`: report only if actionable; otherwise no noise.
- `ok=true/actionable=0`: final answer exactly `NO_REPORT`.
- Actionable items: research source-first; no X writes.
- 2026-05-12 correction from Max: the bookmark learning flow should not stop at a digest. For tool/framework/repo/package bookmarks, attempt the safest meaningful trial: static/package metadata at minimum, sandbox `--help`/`--version` or isolated install when safe, and a tiny disposable task only when no credentials/public services/production writes/system changes are involved. Then patch the owning skill/reference/manager/brain/wiki with proven learning. If no trial/install is safe, report the exact blocker.

## Fleet caveat

Mini/maxiclaw over SSH can fail reading Chrome cookies with macOS Keychain Safe Storage errors such as exit 36. Uniclaw may lack `bird` or X cookies entirely. Treat this as an auth-lane limitation, not proof that bookmarks are unavailable.

Correct handling:

- Do not copy browser profiles or X cookies between hosts.
- Prefer harvesting on a GUI/user-session host that already has valid cookies.
- Let remotes process synced reports/snapshots or run a user-session LaunchAgent if remote harvesting is truly needed.

## Approved isolated experiment installer — 2026-05-04 update

Manual run promoted the safe subset into an explicit allowlist installer:

- Script: `~/.hermes/scripts/hermes_bookmark_experiment_installer.py`
- Cron wrapper: `~/.hermes/scripts/hermes_bookmark_experiment_installer_cron.py`
- Install root: `~/Desktop/Projects/hermes-experiments`
- Report root: `~/.hermes/reports/hermes-experiments/`
- Local cron: `hermes-bookmark-experiment-installer-local`, Mondays `17 5 * * 1`
- Worker crons: `hermes-bookmark-experiment-installer` on `maxiclaw` Mondays `27 5 * * 1`, `uniclaw` Mondays `37 5 * * 1`

The installer is deliberately narrow:

- clones/pulls only an explicit allowlist from the Hermes bookmark cluster;
- installs `joeynyc/hermes-hud` in a dedicated venv;
- builds `xaspx/hermes-control-interface` with localhost-only generated `.env`, but does not start or expose it as a service;
- installs `scrapling[fetchers]` in an isolated `scrapling-venv` for parsing/research only, not anti-bot/Cloudflare bypass operations;
- installs `nativ3ai/hermes-agent-camel` only into its own `.venv` and optionally runs CaMeL tests;
- keeps `hermes-alpha`, `hermes-skill-factory`, `maestro`, and `hermes-ecosystem` as reference/inspection clones unless Max separately approves deeper installation;
- never overwrites live `~/.hermes/hermes-agent`, never symlinks `hermes`, never edits shell rc files, and never starts public services.

If a future bookmark suggests a new installable repo, do not add it to the allowlist from social hype alone. Resolve the source, inspect README/install/package files, decide risk, then patch the installer allowlist and this reference with the reason.

## Durable principle

X bookmarks are a source queue and safe-trial queue, not a blind install queue. Resolve the real source, inspect README/docs/install scripts, classify risk, then choose one of: sandbox trial + skill/brain/manager update, safe config update, follow-up ticket, approved isolated experiment install, or skip with a concrete blocker.