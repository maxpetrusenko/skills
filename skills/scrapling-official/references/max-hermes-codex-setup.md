# Max local Hermes/Codex Scrapling setup

Session-proven pattern from configuring Scrapling as the primary web extraction/scraping lane for Hermes and Codex on Max's Mac.

## Installed paths

- Scrapling CLI: `/Users/maxpetrusenko/.browser-use-env/bin/scrapling`
- MCP wrapper: `/Users/maxpetrusenko/.local/bin/scrapling-mcp`
- Official skill copy: `/Users/maxpetrusenko/.hermes/skills/research/scrapling-official`

Wrapper content:

```bash
#!/usr/bin/env bash
set -euo pipefail
exec /Users/maxpetrusenko/.browser-use-env/bin/scrapling mcp "$@"
```

## Hermes MCP registration

Hermes `mcp add` is interactive when tool selection is discovered. In non-interactive shells, pipe `Y`; otherwise it can print `Cancelled` and leave the server absent from `hermes mcp list`.

```bash
chmod +x /Users/maxpetrusenko/.local/bin/scrapling-mcp
hermes mcp remove scrapling >/dev/null 2>&1 || true
printf 'Y\n' | hermes mcp add scrapling --command /Users/maxpetrusenko/.local/bin/scrapling-mcp
hermes mcp test scrapling
hermes mcp list
```

Expected: 10 tools discovered/enabled: `get`, `bulk_get`, `fetch`, `bulk_fetch`, `stealthy_fetch`, `bulk_stealthy_fetch`, `open_session`, `close_session`, `list_sessions`, `screenshot`.

## Codex MCP registration

```bash
codex mcp remove scrapling >/dev/null 2>&1 || true
codex mcp add scrapling -- /Users/maxpetrusenko/.local/bin/scrapling-mcp
codex mcp get scrapling
```

## Smoke tests

```bash
/Users/maxpetrusenko/.browser-use-env/bin/scrapling install --force
/Users/maxpetrusenko/.browser-use-env/bin/scrapling extract get 'https://example.com' /tmp/scrapling_example.md --ai-targeted --timeout 30
/Users/maxpetrusenko/.browser-use-env/bin/scrapling extract fetch 'https://example.com' /tmp/scrapling_fetch_example.md --ai-targeted --network-idle --timeout 30000
/Users/maxpetrusenko/.browser-use-env/bin/python - <<'PY'
from scrapling.fetchers import Fetcher, DynamicFetcher, StealthyFetcher
p = Fetcher.get('https://example.com', timeout=30)
print(getattr(p, 'status', None), p.css('h1::text').get())
PY
```

Expected Python smoke: status `200`, title `Example Domain`.

## Operational default

For this user's environment, treat Scrapling as the primary web extraction/scraping lane and Firecrawl as fallback only. Use `get` for static pages, `fetch` for JS/SPAs, and `stealthy_fetch` only when blocked/protected. Keep `--ai-targeted` on CLI extraction and narrow with selectors when possible.
