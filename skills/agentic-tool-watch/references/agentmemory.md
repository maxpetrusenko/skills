# agentmemory

Source: X bookmark from @ghumare64, 2026-05-12, `https://x.com/ghumare64/status/2054224515970822306` → `https://github.com/rohitg00/agentmemory`.

## What it is

`agentmemory` is a TypeScript/npm persistent-memory layer for AI coding agents. It advertises hooks, MCP/REST, a local memory server, a viewer, and integrations for Claude Code, Codex CLI, Hermes, OpenClaw, Cursor, Gemini CLI, OpenCode, and other MCP clients.

Registry/repo snapshot from the 2026-05-13 bookmark audit:

- GitHub: `rohitg00/agentmemory`
- npm: `@agentmemory/agentmemory@0.9.11`
- Repo description: `#1 Persistent memory for AI coding agents based on real-world benchmarks`
- Stars/forks at audit: ~6.6k stars / ~600 forks
- License: Apache-2.0
- Language: TypeScript
- Package bin: `agentmemory -> dist/cli.mjs`
- Tarball: 111 files, ~894 KB packed, ~4.47 MB unpacked
- Package scripts: no `postinstall` or `install` script in the published tarball

## Safe trial proof

Sandbox: `~/.hermes/state/agentic-tool-watch/runs/20260513-080900-agentmemory-audit/`

Commands used:

```bash
npm view @agentmemory/agentmemory name version description repository time dist-tags bin scripts dependencies optionalDependencies --json
npm pack --json @agentmemory/agentmemory --pack-destination "$SANDBOX/packs"
cd "$SANDBOX/npmproj"
npm init -y >/dev/null
npm install --ignore-scripts @agentmemory/agentmemory@0.9.11
HOME="$SANDBOX/home" XDG_CONFIG_HOME="$SANDBOX/home/.config" \
  timeout 20s node node_modules/@agentmemory/agentmemory/dist/cli.mjs --help
```

Result:

- `--help` completed without touching sandbox `$HOME`.
- CLI commands shown: default server start, `status`, `doctor`, `demo`, `upgrade`, `mcp`, `import-jsonl`.
- Help confirms default start may use local `iii-engine` or Docker; `mcp` can run as standalone MCP with no engine.
- `npm install --ignore-scripts` completed, but npm audit reported `7 vulnerabilities (6 moderate, 1 critical)` in the dependency tree.

## Safety notes

- Do not run the default `npx @agentmemory/agentmemory` in a real repo during unattended jobs: it starts a memory server and may rely on local engine/Docker behavior.
- Do not run `upgrade` unattended. README says it can update JS dependencies, run `cargo install iii-engine --force`, and pull Docker images.
- Plugin installation for Claude/Codex writes hooks/MCP/skills into the agent environment; requires daytime approval and a disposable project first.
- Treat it as overlapping with Hermes/GBrain/LCM memory. The useful test is not “does help work,” it is whether it improves recall without duplicating or fighting existing memory layers.

## Recommendation

Verdict: `try_more` / `approval_needed`.

It is relevant and fresh enough to keep on the watchlist, and the Level 1 help trial passed. Do a deeper daytime sandbox only if Max wants to compare it against Hermes/GBrain memory: use a disposable repo, isolated `$HOME`, standalone `mcp` or `demo`, no real transcripts/secrets, and inspect what files/ports it creates.
