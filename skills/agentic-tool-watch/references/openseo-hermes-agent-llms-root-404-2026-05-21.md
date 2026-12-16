# OpenSEO fallback audit: Hermes Agent root LLM-doc entrypoints 404 (2026-05-21)

## Context

Scheduled daily OpenSEO project-value scan. Intended execution path was orchestrator → Mac mini worker via:

```bash
ssh maxsmacmini@maxiclaw.local ...
```

SSH failed twice with DNS resolution error, so the run followed the job's required fallback: minimal local discovery and read-only HTTP/static audit. Do not encode the DNS failure as durable tool failure; the durable pattern is the fallback behavior.

## Credential gate

- Local `DATAFORSEO_API_KEY`: absent.
- Local Doppler `api_keys/dev` lookup for `DATAFORSEO_API_KEY`: absent.
- Paid flags: absent (`OPENSEO_DAILY_ALLOW_PAID` / `OPENSEO_DAILY_MAX_COST_CENTS`).
- Correct status line: `OpenSEO API blocked: no DATAFORSEO_API_KEY found`.
- No paid OpenSEO/DataForSEO calls were made.

## Selected project

- Project: `hermes-agent` docs/landing
- Local fallback repo: `/Users/maxpetrusenko/.hermes/hermes-agent`
- Public docs URL: `https://hermes-agent.nousresearch.com/docs/`

## Live HTTP evidence

Read-only GETs showed:

| URL | Status | Note |
| --- | ---: | --- |
| `https://hermes-agent.nousresearch.com/docs/` | 200 | docs homepage |
| `https://hermes-agent.nousresearch.com/` | 200 | landing page |
| `https://hermes-agent.nousresearch.com/docs/sitemap.xml` | 200 | docs sitemap healthy |
| `https://hermes-agent.nousresearch.com/docs/llms.txt` | 200 | base-path LLM index works |
| `https://hermes-agent.nousresearch.com/docs/llms-full.txt` | 200 | base-path full LLM file works |
| `https://hermes-agent.nousresearch.com/llms.txt` | 404 | root probe fails |
| `https://hermes-agent.nousresearch.com/llms-full.txt` | 404 | root probe fails |
| `https://hermes-agent.nousresearch.com/sitemap.xml` | 404 | root crawler discovery missing |
| `https://hermes-agent.nousresearch.com/robots.txt` | 404 | root crawler discovery missing |
| `https://hermes-agent.nousresearch.com/docs/robots.txt` | 404 | no docs robots either |

## Repo evidence

`website/docs/index.md:81-84` advertised root paths:

```md
- **[`/llms.txt`](/llms.txt)** — curated index ...
- **[`/llms-full.txt`](/llms-full.txt)** — every doc page ...

Both files also resolve at `/docs/llms.txt` and `/docs/llms-full.txt`.
```

`website/scripts/generate-llms-txt.py` correctly documents the Docusaurus base-path behavior: static output publishes at `/docs/llms.txt` and `/docs/llms-full.txt`; root clients may miss it.

## Best fix pattern

For Docusaurus/docs sites with `baseUrl: '/docs/'`, cross-check docs claims against live root and base-path URLs. If root `llms.txt` is not hosted, either:

1. Patch docs copy to point only at `/docs/llms.txt` and `/docs/llms-full.txt`; or
2. Add root-level redirects/copies for `/llms.txt`, `/llms-full.txt`, `/sitemap.xml`, and `/robots.txt` in the landing app/host.

Why it matters: GEO/agent discoverability often starts with root `llms.txt` probes. A false root link wastes agent crawlers even when the base-path files are healthy.
