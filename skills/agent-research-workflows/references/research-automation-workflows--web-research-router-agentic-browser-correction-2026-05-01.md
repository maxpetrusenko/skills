# Web research router and agentic browser evaluation correction

Session: 2026-05-01, after Max corrected a too-narrow Firecrawl/browser-first research report.

## Correction to preserve

Do not interpret "Firecrawl is not default" as "never use Hermes search" or "only use browser/manual APIs".

Correct policy:

- Firecrawl is not the default and should not silently own web research.
- Hermes search is acceptable as a fallback or broad-discovery lane when it is not Firecrawl-backed or quota-failing.
- Serious tool/web-research evaluation must include current community/operator signals: X, Reddit, GitHub repos, npm/PyPI/package registries, not just search-provider docs.
- Agentic browser frameworks belong in the evaluation. They are workflow-execution/browser-control tools, not generic search APIs.

## Source mix used in the corrected pass

- X: `bird --chrome-profile 'Profile 2' --plain search ... --json` with exact tool queries.
- Reddit: `/r/<sub>/search.json` across LocalLLaMA, ClaudeAI, OpenAI, webscraping, vibecoding, AI_Agents, singularity.
- GitHub REST API: repo search plus direct repo metadata.
- npm registry metadata.
- PyPI registry metadata.
- Direct HTTP/docs checks when a specific provider/tool needed confirmation.

## Preferred lane architecture

1. Exact source APIs: GitHub, npm, PyPI, arXiv, Reddit JSON, HN Algolia, RSS, llms.txt, raw docs.
2. Hermes search fallback: broad discovery when exact source is unknown and Firecrawl is not in the path.
3. gstack/headed browser: rendered pages, auth, X, UI state, visual/browser verification.
4. Agentic browser frameworks: workflow execution and browser control.
5. Browser infra/cloud sandboxes: scale and isolated worker lanes.
6. Paid search APIs: Brave, Tavily, Exa, Kagi, SerpAPI, Perplexity as task-specific options, not the center.

## Agentic browser/framework candidates to check

Trial/evaluate these before claiming the space is covered:

- `vercel-labs/agent-browser` / npm `agent-browser`: CLI shape, token-efficient browser automation for agents; likely strong fit for Hermes/gstack-style usage.
- `microsoft/playwright-mcp` / npm `@playwright/mcp`: standard MCP browser control on Playwright; reliable substrate but potentially token-heavy.
- `browserbase/stagehand` / npm `@browserbasehq/stagehand`: structured browser-agent SDK for semantic actions and reusable workflows.
- `browser-use/browser-use` / PyPI `browser-use`: high-adoption Python browser-agent framework; Reddit flags real-world reliability concerns.
- `steel-dev/steel-browser`: open browser API/sandbox for AI agents; candidate for isolated worker lanes.
- Hyperbrowser / `hyperbrowserai/HyperAgent`: hosted/browser-infra candidate with active agent-skill positioning.
- `browserbase/mcp-server-browserbase`, `browserbase/open-operator`, `browseros-ai/BrowserOS`, `browserless/browserless`, `microsoft/OmniParser`, `AgentDeskAI/browser-tools-mcp`.
- `unclecode/crawl4ai`: exact crawl/extract fallback; do not confuse it with browser-agent workflow execution.

## Pitfall

Bad phrasing:

> Do not use Hermes web_search/web_extract.

Better phrasing:

> Firecrawl is not the default. Use gstack/browser, exact source APIs, X/Reddit/GitHub/package registries, and agentic browser frameworks according to task shape. Hermes search is acceptable as fallback/broad discovery when it is not routed through Firecrawl or quota-failing. If Firecrawl appears, rotate.

## Trial order suggested by the session

Sandbox only, no production cookies:

1. `agent-browser`
2. `@playwright/mcp`
3. `@browserbasehq/stagehand`
4. `browser-use`
5. `crawl4ai`
6. Steel / Hyperbrowser for worker-scale browser sessions

## Report artifact

Local report created during the correction:

- `/Users/maxpetrusenko/.hermes/reports/web-research-alternatives-corrected-20260501-133908.md`
- maxiclaw copy: `/Users/maxsmacmini/.hermes/reports/web-research-alternatives-corrected-20260501-133908.md`
