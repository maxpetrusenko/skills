# Firecrawl disable and browser-first web research

Field note from 2026-05-01 on Max's orchestrator.

## Trigger

Use this when Max says Firecrawl is inactive, web research should use gstack/browser first, or Hermes keeps discovering/using Firecrawl because a key or managed gateway is still configured.

## Desired behavior

Firecrawl should be treated as unavailable even if old credentials or a managed tool gateway are present. Do not make Firecrawl the default. This does **not** mean Hermes search is forbidden: Hermes search is acceptable as a fallback/broad-discovery lane when it is configured to a non-Firecrawl backend or when the current run verifies it is not falling into Firecrawl/quota failure. If Firecrawl or quota/payment behavior appears, stop retrying that lane and rotate.

Current preferred lanes on Max's machines:

1. Headed gstack/browser for rendered pages, auth, X, docs with JS, and anything where UI state matters.
2. Direct HTTP/GitHub/raw/npm/PyPI/arXiv/Reddit/HN/RSS APIs for known sources and exact URLs.
3. X, Reddit, and GitHub repo/package momentum checks when evaluating tools, especially browser agents and web-research frameworks.
4. Hermes search or Brave Search API via `BRAVE_SEARCH_API_KEY_ROTATE_*` for generic web search when broad discovery is needed and Firecrawl is not in the path. Brave verified 2026-05-01 on local and maxiclaw with `https://api.search.brave.com/res/v1/web/search`.
5. Agentic browser/framework candidates for workflow execution, not just search: `vercel-labs/agent-browser`, `microsoft/playwright-mcp`, `browserbase/stagehand`, `browser-use/browser-use`, `steel-dev/steel-browser`, Hyperbrowser, Browserless, and `crawl4ai` for exact crawl/extract.
6. Exa, Parallel, Tavily, SerpAPI, Kagi, or Perplexity only when explicitly configured and verified; do not let their absence fall back to Firecrawl.

## Field-tested implementation

1. Disable Firecrawl in `~/.hermes/.env` without deleting historical credential comments:

```bash
# FIRECRAWL_API_KEY disabled YYYY-MM-DD by Max preference: gstack browser first
HERMES_DISABLE_FIRECRAWL=true
FIRECRAWL_DISABLED=true
# FIRECRAWL_API_KEY=<redacted old key, commented>
```

2. Patch Hermes web tooling so the disable flag wins over keys/gateway availability:

- `tools/web_tools.py`
  - add `_firecrawl_disabled()` checking `HERMES_DISABLE_FIRECRAWL` and `FIRECRAWL_DISABLED`
  - make `_get_backend()` ignore configured `firecrawl` when disabled
  - make `_is_backend_available('firecrawl')`, `_get_direct_firecrawl_config()`, and `_is_tool_gateway_ready()` return unavailable when disabled
  - make `_get_firecrawl_client()` raise a clear disabled error before constructing a client
- `tools/browser_providers/firecrawl.py`
  - make `FirecrawlProvider.is_configured()` return false when either disable flag is truthy

3. Update operating docs/skills so future agents choose the right lane:

- `~/.hermes/manager/README.md`
- `~/.hermes/manager/tools/TOOLS.md`
- `~/.hermes/manager/identity/SOUL.md`
- relevant research/Hermes operation skills

4. If editing `.env`, verify shell sourcing. Unquoted values with spaces break `set -a; . ~/.hermes/.env`, e.g. `TELEGRAM_HOME_CHANNEL_NAME=Max Petrusenko DM` must be quoted.

## Verification commands

```bash
set -a; . ~/.hermes/.env; set +a
cd ~/.hermes/hermes-agent
HERMES_DISABLE_FIRECRAWL=true FIRECRAWL_API_KEY=dummy venv/bin/python -m py_compile \
  tools/web_tools.py tools/browser_providers/firecrawl.py
HERMES_DISABLE_FIRECRAWL=true FIRECRAWL_API_KEY=dummy venv/bin/python - <<'PY'
from tools import web_tools
from tools.browser_providers.firecrawl import FirecrawlProvider
print('firecrawl_disabled', web_tools._firecrawl_disabled())
print('web_available', web_tools.check_web_api_key())
print('firecrawl_available', web_tools._is_backend_available('firecrawl'))
print('browser_firecrawl_configured', FirecrawlProvider().is_configured())
try:
    web_tools._get_firecrawl_client()
except Exception as e:
    print('client_error', str(e).split('.')[0])
PY
```

Expected with no alternate web backend configured:

```text
firecrawl_disabled True
web_available False
firecrawl_available False
browser_firecrawl_configured False
client_error Firecrawl is disabled on this Hermes install
```

## Pitfalls

- Commenting out `FIRECRAWL_API_KEY` is not enough if Hermes can also use a managed tool gateway.
- Updating memory is not enough; patch the skills/docs that govern web research and Hermes ops.
- Already-running Hermes processes may still hold old environment values. New sessions pick up `.env`; gateway/daemon processes may need restart if a hard cutover is required.
- Browser-first only works if the gstack wrapper is host-correct. On maxiclaw a stale wrapper pointed at `/Users/maxpetrusenko/...`; fix it to use `$HOME` or `/Users/maxsmacmini/Desktop/Projects/oss/gstack`, then verify `~/.hermes/skills/gstack/browse/dist/browse status` returns healthy.
- Do not paste secrets into skills, manager docs, or final reports. Redact old keys in examples.
