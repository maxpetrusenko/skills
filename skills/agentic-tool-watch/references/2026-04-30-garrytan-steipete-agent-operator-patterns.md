# 2026-04-30 — Garry Tan + steipete agent-operator patterns

Session-specific research notes for the `agentic-tool-watch` skill. Use this as a compact evidence bank when deciding what the recurring tool watch should trial and how to report useful findings.

## Garry Tan patterns to preserve

- Treat agents as a software factory, not a chatbot: roles like CEO, engineer, designer, reviewer, QA, security, and release.
- Use fat skills as executable workflows: triggers, steps, deterministic scripts, quality bars, handoffs, and review gates.
- Put memory/retrieval before web/API calls: gbrain-style markdown + graph + hybrid search + timelines + backlinks + citations.
- Split deterministic recurring work from judgment: metadata polling/import/sync belongs in durable jobs; synthesis/review/research belongs in subagents.
- Use parallel specialist review for code/plans: security, tests, performance, API contract, migrations, maintainability, design.
- Browser QA should use real evidence: DOM, screenshots, console/network logs, changed-route checks.
- Cron should be idempotent, quiet-hours aware, staggered, and report only useful deltas.
- Nightly/dream maintenance should consolidate transcripts, extract patterns, update links, and avoid prompt-injection write paths.

## steipete patterns to preserve

- Run multiple supervised coding agents visibly: terminal grids/status titles/steering over opaque autonomy for risky or active coding work.
- Prefer CLI-first tools with good `--help`, JSON output, and composability; use MCP only when it closes a real loop.
- Maintain a canonical global `AGENTS.MD`/operator profile with git safety, docs discovery, CI gates, secrets rules, and local tools.
- Atomic commits: agents commit only explicit touched paths; block `git add .` and destructive resets unless scoped/approved.
- Docs-first context: `docs/*.md` with read-when hints and docs-list step before coding.
- Close UI loops visually through screenshots/vision/DevTools/browser tools.
- Keep builds fresh with watcher/build-daemon patterns so agents do not test stale binaries.
- Write tests immediately in the same context as a fix/feature.
- Use second-model oracle escalation for hard calls.
- Track cost/context/session status as part of serious agent operations.

## Implications for Agentic Tool Watch

1. **Prefer tools that expose clean CLI surfaces**: `--help`, `--version`, JSON output, dry-run, and bounded filesystem roots.
2. **Trial browser/visual tools only against disposable/local pages** unless Max explicitly approves authenticated use.
3. **Score tools higher if they help Hermes close a loop**: browser evidence, build freshness, docs discovery, atomic commits, multi-agent visibility, cost observability, safe orchestration.
4. **Do not global-install by default**. Sandbox first, report exact commands, then ask/await human approval for adoption.
5. **Report installed tools plus real usage**, not just popularity. A useful report says what command ran, what it proved, and what Max/Hermes can do next.
6. **Turn recurring findings into class-level skills or references**, not one-off narrow skill sprawl.

## Candidate tool classes to watch

- CLI coding agents: Codex CLI, Claude Code, Gemini CLI, opencode, Aider, Goose.
- Browser/visual agents: Playwright MCP, browser-use, Stagehand, Chrome DevTools/vision helpers.
- Build/test freshness: Poltergeist-style watchers and CI-local feedback tools.
- Multi-agent visibility: terminal/session dashboards, worktree/session coordinators, agent analytics.
- Docs/context tooling: docs-list, repo-to-text, code graph/context packers, oracle/second-model CLIs.
- MCP infrastructure: FastMCP, mcp-use, official MCP servers, MCP gateways/proxies.

## Source handling note

Firecrawl/web_search failed in-session due quota. Future runs should rotate to GitHub API/search, npm/PyPI registry metadata, direct raw GitHub/RSS/blog URLs, and browser/manual search before declaring research blocked.
