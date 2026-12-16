# Firecrawl disable + Brave Search self-heal

Use this when an unattended self-heal/cron sweep sees repeated web tool failures like:

- `plugins.web.firecrawl.provider: Firecrawl search error: Payment Required`
- `Tool web_search returned error ... Firecrawl search failed: Payment Required`

## Pattern

A host can have `HERMES_DISABLE_FIRECRAWL=true` / `FIRECRAWL_DISABLED=true` in `~/.hermes/.env` and still route `web_search` to Firecrawl if a later active `FIRECRAWL_API_KEY=...` line exists. Cron reloads `.env` fresh for each job with override semantics, so the last active key line wins. This is a config-order problem, not a cron scheduler outage.

## Safe bounded repair

1. Back up `~/.hermes/.env` before editing.
2. Prefer an append-only override at the end of `.env` rather than deleting historical/commented credential lines:
   ```env
   # self-heal-firecrawl-disable-YYYYMMDD: Firecrawl intentionally disabled.
   HERMES_DISABLE_FIRECRAWL=true
   FIRECRAWL_DISABLED=true
   FIRECRAWL_API_KEY=
   FIRECRAWL_API_URL=
   ```
3. If the host has an existing Brave rotation helper/keys, activate a non-secret `BRAVE_SEARCH_API_KEY` line from the existing rotation source so `web_search` has a Firecrawl-free backend. Do not print the key in tool output; report only key number or masked status.
4. Verify in a fresh Hermes env load:
   - `FIRECRAWL_API_KEY` absent/empty
   - `BRAVE_SEARCH_API_KEY` present
   - `web_search` resolves to `brave-free`
   - a one-result search returns real output

## Boundaries

- Do not restart the gateway just to fix future cron dotenv reloads; cron reloads `.env` per job. Restart only if the currently-running gateway process itself must immediately stop using an old in-memory value.
- `brave-free` is search-only. `web_extract` still needs a non-Firecrawl extract-capable provider or a browser/gstack fallback.
- Do not claim Telegram delivery is healthy just because `channel_directory.json` has a Telegram DM. A commented token can still block normal gateway/config sends; use an explicit one-shot only for required incident notification and report the config caveat.
