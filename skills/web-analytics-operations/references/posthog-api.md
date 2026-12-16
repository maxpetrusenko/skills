# PostHog API — keys, scopes, endpoints, HogQL

## Key types

| Prefix | Kind | Read? | Use for |
|---|---|---|---|
| `phc_` | project API key (public) | **no** | client-side capture, flag evaluation, `/decide`. Safe in HTML. |
| `phx_` | personal API key | yes, per scope | scripts, cron, agents. Tied to a user account. |
| `phs_` | project secret API key (beta) | per scope | server-to-server; currently only `endpoint:read` is supported, so it **cannot query**. |

Private endpoints answer on both the private host (`https://us.posthog.com`) and the ingest host
(`https://us.i.posthog.com`) — `/api/projects/:id/query/` works on either. An invalid key returns
`403 authentication_error: Personal API key ... is invalid`, which is the cheapest key check there
is. `/api/projects/@current/` resolves with a personal key, so the numeric project id is optional.

## Scopes

Named `resource:read` / `resource:write`. A key can be edited after creation; a project has a cap
on personal keys (~10). Read scopes worth granting: `query:read`, `project:read`, `insight:read`,
`dashboard:read`, `session_recording:read`, `event_definitions:read`, `property_definitions:read`,
`person:read`, `annotation:read`, `cohort:read`, `action:read`, `feature_flag:read`,
`experiment:read`. Write scopes are for interactive use only — never on an unattended host.
Granting `*` (unscoped) is equivalent to full account access.

## Read endpoints

```
GET  /api/projects/:id/                     project meta (name, timezone, ingested_event)
GET  /api/projects/:id/insights/            saved insights
GET  /api/projects/:id/dashboards/          dashboards (tiles ride on the dashboard object)
GET  /api/projects/:id/session_recordings/  returns results/has_next, not count
GET  /api/projects/:id/event_definitions/   event catalogue
GET  /api/projects/:id/property_definitions/
GET  /api/projects/:id/persons/             DISTINCT-id identities
GET  /api/projects/:id/annotations/         deploy markers
GET  /api/projects/:id/alerts/              threshold alerts (trends, funnels, SQL/HogQL insights)
GET  /api/projects/:id/cohorts/
GET  /api/projects/:id/actions/
GET  /api/projects/:id/feature_flags/
GET  /api/projects/:id/experiments/
POST /api/projects/:id/query/               HogQL
```

`GET /api/personal_api_keys/` returns **403 "This action does not support personal API key
access"** — a personal key can never read or edit keys, so scope changes and key creation are a
UI job. Say that instead of retrying with a different credential.

## Non-mutating scope probe

`PATCH /api/projects/:id/<resource>/999999999/` → **403** = scope absent, **404** = scope present.
Do NOT probe by POSTing an empty or partial body to a create endpoint: the serializers accept it
and you end up with probe annotations, dashboards and cohorts in a production project.

Soft delete: `DELETE` returns 405 on most resources; use `PATCH {"deleted": true}`, then re-list
(`?limit=100`) and confirm the count returned to baseline.

## Project settings — the switches that decide behaviour

`GET /api/projects/:id/` returns ~90 fields. The ones that change what is stored:

| field | meaning |
|---|---|
| `anonymize_ips` | discard client IPs. Also suppresses GeoIP enrichment — country/city/coords disappear from events, so keep a CDN/zone source for country before enabling. |
| `cookieless_server_hash_mode` | **required** for any client `cookieless_mode` flag; with it off, cookieless events never land. Enable this BEFORE shipping the snippet, or capture goes to zero. |
| `session_recording_opt_in` | project-wide replay switch; a client `disable_session_recording` is belt-and-braces on top. |
| `autocapture_opt_out` | server-side override of client autocapture. |
| `capture_console_log_opt_in`, `capture_performance_opt_in`, `capture_dead_clicks` | extra capture surfaces. |

`PATCH /api/projects/:id/` with a JSON body works with a `project:write` scope and returns the
updated object — but confirm with an independent `GET` afterwards, because a settings write is
invisible in the data until the next event arrives. Reverting a privacy setting later does not
retro-actively change how already-stored events were handled.

## Alerts

Threshold alerts exist (`POST /api/projects/:id/alerts/`, scope `alert:write`) on **trends, funnels
(steps/trends views) and SQL/HogQL insights** — not retention, paths or lifecycle; one condition
per alert; no custom webhook payload. They are conditional and cheap, so they belong on the
conversion stream. Subscriptions are the non-conditional backstop and the only thing that can
track a whole dashboard.

## Querying

```json
POST /api/projects/:id/query/
{"query": {"kind": "HogQLQuery", "query": "SELECT ..."}}
```

`kind: "SQL"` is rejected (400 parse_error, "Input tag 'SQL' ... does not match 'HogQLQuery'").

Limits: 100 rows by default, 50k with an explicit `LIMIT`. `OFFSET` is rejected for personal keys —
paginate by keyset on `timestamp`. `/query` is explicitly **not** an export mechanism: bulk or
recurring pulls must use batch exports or they get rate-limited and rejected. Rate limits are
240/min and 1200/hour for analytics endpoints (`events/values` is 60/min, 300/hour).

### Recipes

```sql
-- event inventory with the identity check baked in
SELECT event, count() AS n, count(DISTINCT distinct_id) AS uniq
FROM events WHERE timestamp > now() - INTERVAL 30 DAY
GROUP BY event ORDER BY n DESC LIMIT 40
-- n == uniq on a high-volume event => no cross-page identity (memory persistence)

-- per-day per-event: the table that exposes a partial break
SELECT toDate(timestamp) AS d, event, count() AS n
FROM events WHERE timestamp > now() - INTERVAL 21 DAY
GROUP BY d, event ORDER BY d ASC

-- where a CTA is clicked
SELECT properties.cta_type, properties.location, count() AS n
FROM events WHERE event = 'ts_cta_clicked' AND timestamp > now() - INTERVAL 30 DAY
GROUP BY properties.cta_type, properties.location ORDER BY n DESC

-- acquisition: first-touch UTM, then referrer
SELECT coalesce(properties.utm_source, '(none)') AS src, count() AS n
FROM events WHERE event = 'ts_page_view' AND timestamp > now() - INTERVAL 30 DAY
GROUP BY src ORDER BY n DESC

-- is a conversion stream dead while traffic is alive? the check that catches a silent
-- break; counting "any event" never will, because page views keep firing throughout
SELECT day, pageviews, conversions,
       multiIf(pageviews = 0,'no_traffic', pageviews < 5,'low_traffic',
               conversions = 0,'CONVERSION_SILENT','ok') AS status
FROM (SELECT toDate(timestamp) AS day,
             countIf(event = 'ts_page_view') AS pageviews,
             countIf(event IN ('ts_chat_whatsapp_handoff','ts_chat_message_sent')) AS conversions
      FROM events WHERE timestamp >= now() - INTERVAL 14 DAY
        AND event IN ('ts_page_view','ts_chat_whatsapp_handoff','ts_chat_message_sent')
      GROUP BY day)
ORDER BY day DESC LIMIT 30
-- tune the low-traffic floor to the site's real median. A floor borrowed from a busier site
-- marks every healthy day low-traffic and hides the silence.

-- required properties are PER EVENT. Checking every property on every event returns 100%
-- "missing" for events that legitimately lack it (chars is correctly absent on every
-- page view) — that version produces alert noise and gets the watchdog ignored.
SELECT event, count() AS total,
       countIf(event = 'ts_chat_message_sent'
               AND coalesce(properties.chars, '') IN ('', 'null')) AS msg_missing_chars,
       countIf(event = 'ts_cta_clicked'
               AND coalesce(properties.location, '') IN ('', 'null')) AS cta_missing_location
FROM events WHERE timestamp >= now() - INTERVAL 7 DAY
GROUP BY event HAVING total > 0 ORDER BY total DESC LIMIT 50
```

Missing-property idiom: `coalesce(properties.x, '') IN ('', 'null')` (unset returns SQL `NULL`,
JSON null returns the literal string). `has(properties, 'key')` is the ClickHouse **array** helper
and is wrong here. Count **events**, not `uniq(distinct_id)`, on a low-volume or cookieless project.
A reserved word used as an alias (e.g. `AS last`) fails the parser as a 400 — but note that a
parse error and a genuine zero both look like "no rows" in a script that swallows the status code.

Per-surface silence check: a `HAVING views > 0 AND conversions = 0` table over every path returns
blogs and hubs as false positives. Scope it to the surfaces that are supposed to convert, or pair
each path with an expectation, before alerting on it.

## Ingest verification

```bash
# project key alive?
curl -s -X POST https://us.i.posthog.com/decide/?v=3 -H 'Content-Type: application/json' \
  -d '{"token":"phc_...","distinct_id":"healthcheck"}'

# does the capture endpoint accept an event for this project?
curl -s -X POST https://us.i.posthog.com/i/v0/e/ -H 'Content-Type: application/json' \
  -d '{"api_key":"phc_...","event":"probe","distinct_id":"healthcheck"}'
# => {"status":"Ok"}
```

That proves the endpoint and the project key, not that the site is sending. For that, load the live
page in a bot-masked browser and watch for the capture request.

## Client-side capture does not always leave the SDK

posthog-js withholds work when it detects automation — the console shows
`[WebExperiments] Refusing to render web experiment since the viewer is a likely bot`. A headless
browser therefore reports zero captures and invites a false "tracking is dead" conclusion. Mask
`navigator.webdriver` with an init script and pass `--disable-blink-features=AutomationControlled`
before testing. Batching also delays the request; force it with
`capture(event, props, {send_instantly: true})` rather than waiting.
