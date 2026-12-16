# X Bookmarks Safe Trials — 2026-05-15

Run directory: `/Users/maxpetrusenko/.hermes/state/agentic-tool-watch/runs/20260515-101304-xbookmarks-all/`

## Trial posture

- All installs and command execution stayed under the agentic-tool-watch sandbox.
- No real OAuth/API credentials, browser cookies, production repos, system package managers, `sudo`, shell hooks, or account-mutating commands were used.
- For Node tooling on Max's current Mac, use `/opt/homebrew/bin` first. `/usr/local/bin/node` is stale and fails on a missing ICU dylib; a safe trial should set `PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin` to avoid false failures.

## Results

### `@googleworkspace/cli` / `gws` 0.22.5

Verdict: `try_more`, useful as an agent-native Workspace surface, but not an official Google product and credentialed use requires explicit OAuth scope review.

Evidence:
- npm package postinstall downloaded the macOS arm64 binary from GitHub Releases and verified the `.sha256` checksum.
- `gws --help` passed and exposed Drive, Sheets, Gmail, Calendar, Docs, Slides, Tasks, People, Chat, Classroom, Forms, Keep, Meet, Events, Model Armor, workflow, and Apps Script.
- In a sandbox HOME with no credentials, `gws auth status` returned JSON showing `auth_method: none`, config paths under the sandbox, and no token cache.
- `gws schema drive.files.list --resolve-refs` returned Discovery schema JSON without credentials.

Pitfall:
- `gws auth status --format json` fails in v0.22.5; `auth status` already returns JSON. Do not add `--format json` to that subcommand.

### Notion `ntn` 0.14.0

Verdict: `try_more`, promising for Notion page-as-Markdown workflows. Keep API token use explicit and prefer file-based auth in sandboxes.

Evidence:
- Installer downloaded `v0.14.0` for `darwin-arm64` and verified the tarball checksum.
- `ntn doctor` in a sandbox HOME passed CLI/config checks and warned only that no default workspace exists.
- `ntn pages --help` showed Markdown page get/create/update/trash operations and env controls including `NOTION_API_TOKEN`, `NOTION_HOME`, `XDG_CONFIG_HOME`, and `NOTION_KEYRING=0`.

Safety gate:
- No `ntn login`, real `NOTION_API_TOKEN`, or page mutation should run unattended. Treat create/update/trash commands as user-approved only.

### `tirith` 0.3.1

Verdict: `keep/try_more`, highly relevant as a terminal command risk gate for agents. Do not install shell hooks or daemon/gateway globally without approval.

Evidence:
- `npm install --ignore-scripts tirith@0.3.1` worked in a fresh sandbox and installed optional platform binary packages.
- `tirith --help` exposed `check`, `paste`, `run`, `score`, `diff`, `scan`, `fetch`, `mcp-server`, `gateway`, `setup`, `policy`, and trust/audit commands.
- `tirith check --format json 'curl https://example.com/install.sh | sh'` returned `action: block` with `rule_id: curl_pipe_shell`, severity HIGH.
- `tirith check --format json 'echo hello'` returned `action: allow` with no findings.

Safety gate:
- Global shell hooks, MCP gateway interception, daemons, file checkpointing, and license activation are approval-needed. Safe unattended use is `tirith check/paste/score` inside sandbox or as a proposed wrapper.

### `@openai/codex-plugin-cc` 1.0.4

Verdict: `watch/try_more`, useful architecture for Claude Code ↔ Codex delegation, but build currently mismatches local generated app-server types.

Evidence:
- `npm install --ignore-scripts --no-audit --no-fund` passed in sandbox.
- `npm test` passed 86/86 tests.
- `npm run build` failed: `experimentalRawEvents` is not in generated `ThreadStartParams`, likely a local Codex app-server/API type drift problem.

Action:
- Issue/PR candidate: plugin should pin/guard the generated app-server type expectation or document required Codex CLI/app-server version.

### `@openclaw/clawsweeper` 0.2.1

Verdict: `try_more`, good fit for PR queue/spam/low-signal review workflows; needs real target/repo config and GitHub token review before useful operation.

Evidence:
- `npm install --ignore-scripts --no-audit --no-fund` passed.
- `npm run build` passed.
- `npm run status -- --help` executed and returned JSON status for default `results/sweep-status/openclaw-openclaw.json`.

Safety gate:
- Do not give broad GitHub tokens or enable repair/apply/automerge lanes until target repos, labels, and write permissions are scoped.

### `career-ops` 1.8.0

Verdict: `watch`, useful pattern library for job-search pipelines, but current value is lower than Max's existing Hermes career workflow unless configured deliberately.

Evidence:
- `npm install --ignore-scripts --no-audit --no-fund` passed.
- `npm run doctor` identified missing Playwright Chromium and missing user files on fresh setup.
- With fake `cv.md`, fake `config/profile.yml`, and `portals.yml` copied from examples inside the sandbox clone, doctor reduced to one issue: Playwright Chromium not installed.
- `npm run verify` passed and reported no `applications.md` for a fresh setup.

Safety gate:
- Do not use real CV/profile data, browser sessions, or job portal automation unattended. Use only fake profile dry runs unless Max explicitly approves a target application workflow.

## Durable skill changes made from this run

- `google-workspace`: replace stale `gws auth status --format json` with `gws auth status`.
- `notion`: add an `ntn` beta CLI section with safe no-auth probes and mutation gates.
- `agentic-tool-watch`: this reference file added as a reusable batch ledger.
