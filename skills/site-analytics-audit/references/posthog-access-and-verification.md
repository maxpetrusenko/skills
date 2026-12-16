# PostHog access and event verification

## Three key types — only one can query

| Prefix | What it is | Can it read events? |
|---|---|---|
| `phc_` | Project API key, ships in the public page source | **No** — write-only (capture/decide) |
| `phs_` | Project secret API key, server-to-server | **Not today** — beta, currently supports only `endpoint:read` |
| `phx_` | Personal API key | **Yes**, with the `query:read` scope |

So: capture verification needs only the `phc_` key, but any question about
*counts* needs a `phx_` key with `query:read`. Asking for "the PostHog key" is
ambiguous — ask for a personal API key scoped `query:read` (+ `project:read`).

Store it as `POSTHOG_QUERY_API_KEY` where the reader runs: the host env file that
the job loads (e.g. the mini's `~/.hermes/.env`), plus the secret manager for
durability. Never through chat.

## Query call (HogQL)

```python
query = {"query": {"kind": "SQL",
         "query": "SELECT count() FROM events WHERE event LIKE 'x_%' AND timestamp > now() - INTERVAL 1 DAY"}}
# POST <host>/api/projects/@current/query/  with Authorization: Bearer <phx key>
```

`@current` works for a project-scoped key. Rate limits apply (low hundreds per
hour) — batch your questions into one query rather than looping per event name.

## Is the site actually sending? Verify in this order

1. **Snippet present in the SERVED html** — `curl -s <page> | grep -c posthog`
   and read the embedded `phc_` token. Repo grep counts copies in build artifacts;
   the live page is the truth.
2. **Project key alive** — `POST <host>/decide/?v=3` with
   `{"token":"phc_...","distinct_id":"healthcheck"}`; `HTTP 200` means the
   project exists and the key is valid.
3. **Client-side events fire** — drive the page and read the site's own event
   buffer (`window.__events` in the usual adapter pattern). Seeing
   `page_view` / `cta_clicked` objects here proves the tracking LAYER works.
4. **A capture request actually leaves the browser** — watch the network log for
   `POST <host>/i/v0/e/` (or `/e/`) after firing a real CTA click. This is the
   only step that proves ingestion.
5. **Endpoint independent of the page** — POST one event directly to
   `<host>/i/v0/e/` with `{api_key, event, distinct_id, properties}`; `200
   {"status":"Ok"}` proves key + endpoint work regardless of site code.

## The headless false negative (read this before declaring anything broken)

posthog-js runs its own bot detection. Under automation-controlled Chrome it logs

```
[PostHog.js] [WebExperiments] Refusing to render web experiment since the viewer is a likely bot
```

and then emits **no `capture` call and no network request at all**, even with
`posthog.debug(true)`, even after `opt_in_capturing()`, even with
`send_instantly: true`. Every symptom of a dead funnel is present and real
traffic is fine.

Make automation look human before testing:

- `--init-script <file>` defining `Object.defineProperty(navigator,'webdriver',{get:()=>undefined})`
  (plus `languages`, `plugins`, and a `chrome` stub),
- `--disable-blink-features=AutomationControlled`,
- a normal desktop `--user-agent`.

With those applied the same click produced `[PostHog.js] send "ts_cta_clicked"`
and a `200` on `/i/v0/e/`. Do not "fix" a snippet on the strength of a headless
run.

Useful in-page probes when a capture seems missing:

- `window.posthog.__loaded`, `posthog.config.token`, `posthog.config.api_host`
  (a missing token/host on the instance explains silent drops),
- `posthog.get_distinct_id()` (non-null means the SDK is functional),
- monkey-patching `fetch`/`sendBeacon`/`XMLHttpRequest.prototype.open` is NOT
  reliable here — the SDK may hold earlier references, so trust the CDP network
  log over your own instrumentation.
