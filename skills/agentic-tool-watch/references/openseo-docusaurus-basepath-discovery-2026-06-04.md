# OpenSEO daily scan: Docusaurus base-path discovery bridge (2026-06-04)

## Context

Daily OpenSEO project-value scan selected `hermes-agent` on the Mac mini:

- Repo: `/Users/maxsmacmini/.hermes/hermes-agent`
- Public URL: `https://hermes-agent.nousresearch.com/docs/`
- OpenSEO/DataForSEO path: blocked because no `DATAFORSEO_API_KEY` was found locally or on the mini; static audit only.

## Evidence

Root conventional discovery URLs failed:

- `https://hermes-agent.nousresearch.com/robots.txt` → 404
- `https://hermes-agent.nousresearch.com/sitemap.xml` → 404
- `https://hermes-agent.nousresearch.com/llms.txt` → 404

Base-path docs assets worked:

- `https://hermes-agent.nousresearch.com/docs/sitemap.xml` → 200
- `https://hermes-agent.nousresearch.com/docs/llms.txt` → 200
- `https://hermes-agent.nousresearch.com/docs/llms-full.txt` → 200

Repo inspection found:

- `website/docusaurus.config.ts` sets `url: 'https://hermes-agent.nousresearch.com'`
- `website/docusaurus.config.ts` sets `baseUrl: '/docs/'`
- No obvious `vercel.json`, `netlify.toml`, `wrangler.toml`, `_redirects`, `firebase.json`, `render.yaml`, or `railway.toml` hosting redirect config was found.

## Durable lesson

For Docusaurus/docs sites deployed under a base path, do **not** stop at root `/sitemap.xml` / `/llms.txt` 404s. Also probe the base path inferred from the final homepage URL (`/docs/` here). If base-path assets exist but root assets do not, the best fix is usually a **root discovery bridge**, not regenerating content:

1. Serve root `/robots.txt` with a `Sitemap:` line pointing at the base-path sitemap, e.g. `Sitemap: https://example.com/docs/sitemap.xml`.
2. Redirect or copy root `/llms.txt` to the base-path `/docs/llms.txt`.
3. Redirect or copy root `/llms-full.txt` to the base-path `/docs/llms-full.txt` when present.
4. If root `/sitemap.xml` is expected by crawlers/tools, redirect or copy it to `/docs/sitemap.xml`.

## Scan-runner improvement

The OpenSEO daily scan runner should include a base-path asset probe before ranking findings:

- Fetch homepage URL and use the final response path.
- If the path has a first segment like `/docs/`, fetch `/<segment>/sitemap.xml`, `/<segment>/llms.txt`, and `/<segment>/llms-full.txt`.
- If root discovery URLs are 404 but base-path assets are 200, report `root_discovery_bridge` as the highest-value fix.

This avoids a noisy recommendation like “add sitemap” when the sitemap already exists but is hidden from conventional root discovery URLs.