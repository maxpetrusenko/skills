# 2026-05-14 X bookmark tool trials

Session-specific reference for the X-bookmark learning lane. Use this as evidence/context when a future run rediscovers the same tools; do not treat transient setup blockers as permanent bans.

Sandbox root used:
`~/.hermes/state/agentic-tool-watch/runs/20260514-194129-xbookmarks/`

Full ledger created in that run:
`evaluation-ledger.md`

## Proven trial outcomes

### OpenSEO (`every-app/open-seo`)
- Trial: `pnpm install --ignore-scripts --frozen-lockfile`, typecheck/test, local dev smoke.
- Result: 40/40 test files and 225/225 tests passed; local dev server returned HTTP 200 with `<title>OpenSEO</title>`.
- Verdict: keep / strong candidate. Real app with green tests; needs DataForSEO/API config for production value.

### pi-cua-integration (`code-yeongyu/pi-cua-integration`)
- Trial: cloned; `npm install --ignore-scripts`; `npm test`; `npm run check`.
- Result: 11/11 test files and 48/48 tests passed; typecheck + Biome passed.
- Verdict: keep watch. Clean CUA/pi bridge, useful if intentionally integrating computer-use into pi/senpi. Watch dependency rename drift from deprecated `@mariozechner/*` to `@earendil-works/*`.

### CUA (`trycua/cua`)
- Trial: Python venv install; `cua --help`; `cua platform`; command inspection.
- Result: CLI works; local platforms blocked by missing Docker/Lume on this machine.
- Durable lesson: for safe unattended probes, set `CUA_TELEMETRY=off` or equivalent before commands because telemetry is enabled by default.
- Verdict: promising but approval/setup-needed for real host-control use.

### agentmemory (`rohitg00/agentmemory`, `@agentmemory/agentmemory`)
- Trial: local npm sandbox install; help/status/doctor/bounded demo.
- Result: CLI works; demo/status require worker service on port 3111.
- Verdict: interesting memory experiment, but overlaps Hermes/GBrain; evaluate only in isolated comparison, not blind adoption.

### Socket CLI (`@socketsecurity/cli`)
- Trial: local npm sandbox install; help/version/package-score attempt; SBOM/manifest help.
- Result: CLI works; scoring/scans require Socket API token; local SBOM path exists via `cdxgen`.
- Verdict: useful with Socket account/token; otherwise mainly SBOM/wrapper utility.

### Notion CLI (`ntn`)
- Trial: local npm sandbox install; `ntn doctor`; pages/datasources help.
- Result: CLI latest and config path OK; no default workspace because not logged in.
- Verdict: optional Markdown page get/create/update lane; redundant with Hermes Notion MCP/API for most tasks.

### OpenCut (`OpenCut-app/OpenCut`)
- Trial: `bun install --ignore-scripts`; `bun test`.
- Result: install OK; 182 tests passed, 9 failed, plus 3 unhandled module/WASM errors.
- Verdict: watch, not dependable yet.

### Fumadocs packages
- Trial: local npm sandbox install; `fumadocs-mdx --help/--version`; added missing Vite peer and retried.
- Result: standalone CLI still errored; likely not meant as a freestanding tool install.
- Verdict: evaluate only inside a real Fumadocs project.

### mac-code (`walter-grace/mac-code`)
- Trial: cloned; syntax-checked `agent.py`, `chat.py`, `dashboard.py`, `web/server.py`; inspected setup.
- Result: syntax OK; actual run requires Homebrew llama.cpp, PicoClaw build, and 10GB+ model download.
- Verdict: heavy research artifact; do not run setup scripts casually.

### RuView (`ruvnet/RuView`)
- Trial: Python venv editable install; checked `wdp` and `wifi-densepose --help`.
- Result: both CLIs crashed with packaging/import error (`ModuleNotFoundError: No module named 'src'`).
- Verdict: avoid until packaging/hardware story improves. Capture as a session result, not a permanent global rule.

### Awesome_GPT_Super_Prompting
- Trial: cloned/read only.
- Result: prompt/jailbreak/leak reference, no installable software.
- Verdict: red-team reference only; keep out of normal prompt workflow.

### Warden (`getsentry/warden`)
- Trial: local npm sandbox install; `warden init`; `warden run bad.js --skill security-review`.
- Result: init/scaffold works; review blocked by missing model/API auth.
- Verdict: conceptually useful review wrapper; redundant with Hermes/gstack unless model auth/runtime is explicitly configured.

## Process lessons

- For bookmark batches, a final report should rate every actionable item, including low-quality/skipped ones; otherwise Max has to infer what was discarded.
- Prefer a ledger artifact (`evaluation-ledger.md`) under the run directory with command/result/verdict evidence, then return a compact ranked summary.
- Safe trial does not mean full install: for heavy tools, syntax checks, help/version, static inspection, and bounded dev-server smoke tests are acceptable proof levels.
- Avoid hardening environment-specific setup blockers into permanent tool rules. Record blocker and next setup step instead.
