# PostHog audit — read access, verification, pitfalls

## Key types

| Key | Prefix | Can | Cannot |
|---|---|---|---|
| Project key | `phc_` | ingest (`/i/v0/e/`, `/capture/`, `/decide/`) | read anything |
| Personal API key | `phx_` | HogQL queries, project/insight reads (per scope) | — |

```
POST {host}/api/projects/@current/query/
Authorization: Bearer phx_...
{"query":{"kind":"SQL","query":"SELECT count() FROM events WHERE event LIKE 'x_%' AND timestamp > now() - INTERVAL 1 DAY"}}
```

`@current` works when the key is scoped to a single project; otherwise use the numeric project id.
Filter on the site's own event-name prefix (`ts_%`, `signup_%`) so a query proves the site's layer rather
than the account's total volume.

## "Unreadable" is a finding — say it plainly

- Only a `phc_` key exists anywhere → stop, and request a `phx_` key with `query:read`.
- Discovery order: Doppler, `~/.hermes/.env` per host, deploy-platform app env, keychain/password manager.
- Have the user write it to Doppler/`.env`; never accept a credential pasted into chat.
- A heartbeat that needs this key and exits early without it produces no log file at all — check for the
  log before assuming coverage.

## Verifying the write path without read access

1. Project alive: `POST {host}/decide/?v=3` with `{"token":"phc_...","distinct_id":"healthcheck"}` → 200.
2. Ingest accepts: `POST {host}/i/v0/e/` with `{api_key, event, distinct_id}` → `{"status":"Ok"}`.
   This only proves the endpoint accepts; it does not prove the site sends.
3. Site really sends: load a page in a bot-clean browser and confirm `POST {host}/i/v0/e/` in the CDP
   network log, plus the SDK debug line `[PostHog.js] send "<event>"` in the console.

## Pitfalls

- **Bot detection silently disables capture.** Tell:
  `[PostHog.js] [WebExperiments] Refusing to render web experiment since the viewer is a likely bot`.
  Mask `navigator.webdriver` (init script) and pass `--disable-blink-features=AutomationControlled` before
  judging any capture test, or a healthy install reads as dead.
- **Do not proxy-patch `window.fetch`/`sendBeacon`/`XHR` to observe captures.** The SDK keeps its own
  transport reference; the patched global reports an empty list while captures leave normally. Use the CDP
  network log and `posthog.debug(true)` console output.
- `posthog.debug(true)` prints the capture line only when a capture is actually processed — meaningful
  only in a bot-clean browser.
- `persistence: 'memory'` + `person_profiles: 'identified_only'` on an anonymous site logs distinct-id
  churn. Identity warning, not a capture failure.
- Sanity-check from the page before theorising: `posthog.__loaded`, `posthog.config.token`,
  `posthog.config.api_host`, `posthog.get_distinct_id()`.

## Reading the results

- Query the site's own event names, not `$pageview`, when the site ships a custom event layer.
- A project configured for identified-only profiles on a site that never calls `identify()` needs that
  project setting checked before concluding events are lost — but verify in a bot-clean browser first,
  because the bot flag mimics it exactly.
