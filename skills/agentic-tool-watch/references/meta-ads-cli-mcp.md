# Meta Ads CLI / MCP watch note

Session signal: Bryan Cano X post `https://x.com/BryanECano/status/2049659727492055353` flagged Meta's Ads MCP/CLI as a high-signal agentic ops tool. `bird read` showed the post described direct authorized access for reporting, campaign management, catalog management, and signal diagnostics. `bird replies` surfaced rollout/ban-risk/permission concerns plus Bryan's follow-up that the feature is not active on every account and that some metrics/attribution behavior are limited.

Official docs found without Firecrawl:
- `https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-cli/ads-cli-overview/`
- `https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-cli/setup/get-started/`
- `https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-cli/command-reference/`

Key official details:
- Package: `meta-ads` on PyPI; checked version during session: `1.0.1`.
- Related MCP package: `meta-ads-mcp` on PyPI; checked version during session: `1.0.91`.
- Command shape: `meta ads <resource> <action> [options]`.
- Auth: Meta system user access token, commonly via `.env` / `ACCESS_TOKEN`; most commands require `AD_ACCOUNT_ID`.
- Supports `--output json`, `--output plain`, `--no-input`, `--force`, `.env`, and stable exit codes, making it unusually agent-friendly.
- Resources/actions include campaigns, ad sets, ads, creatives, insights, product catalogs/items/sets, datasets/pixels, ad accounts, and pages.

Safety posture for future runs:
- Auto-watch metadata and docs only.
- Help/version installs are allowed only in sandbox.
- Never connect a real Meta token, ad account, catalog, pixel, page, or business asset in unattended mode.
- Never run spend-capable or mutating commands without explicit human approval: campaign/ad/ad set create/update/delete, budget changes, catalog changes, pixel/dataset changes, page creative creation, or token setup.
- Treat this as an operational business-agent primitive, not a casual coding-agent tool.

Useful probes:
```bash
python3 - <<'PY'
import json, urllib.request
for pkg in ['meta-ads','meta-ads-mcp']:
    data=json.load(urllib.request.urlopen(f'https://pypi.org/pypi/{pkg}/json', timeout=15))
    print(pkg, data['info']['version'], data['info'].get('summary'))
PY
```

```bash
bird read 'https://x.com/BryanECano/status/2049659727492055353' --plain
bird replies 'https://x.com/BryanECano/status/2049659727492055353' --plain | sed -n '1,180p'
```
