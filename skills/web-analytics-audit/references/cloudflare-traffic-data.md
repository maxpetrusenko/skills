# Cloudflare traffic data — zone datasets vs account-level RUM

## Token scopes — probe, don't assume

Zone listing and zone analytics are separate permissions, and one vault usually holds several tokens:

- `GET /client/v4/zones?per_page=50` → needs account-level Zone:Read.
- Analytics GraphQL → needs `com.cloudflare.api.account.zone.analytics.read`.

A token that lists every zone can still be denied every analytics dataset, and a token that cannot list
zones may be the one that can read analytics. Probe each candidate with one cheap query and record the
winning secret name in the project runbook.

- Endpoint: `POST https://api.cloudflare.com/client/v4/graphql`, header `Authorization: Bearer <token>`.
- GraphQL validation errors return before auth errors, so a wrong field name is a free probe.
- A 39-character token is a truncated 40-character token; the resulting
  `Invalid format for Authorization header` reads like a permissions problem but is not one.

## Which dataset answers which question

| Question | Dataset |
|---|---|
| daily totals (requests / pageviews / uniques) | `httpRequests1dGroups` |
| breakdown by path / user agent / status / country / device | `httpRequestsAdaptiveGroups` |
| real-browser (human) traffic | `rumPageloadEventsAdaptiveGroups` — **account level** |

Free-plan limits:

- `httpRequests1dGroups` takes plain dates: `filter:{date_geq:"YYYY-MM-DD", date_leq:"YYYY-MM-DD"}`.
  ISO timestamps fail with `date format should be '2006-01-02'`.
- `httpRequestsAdaptiveGroups` allows at most a **1-day span per query** and roughly the **last 8 days**
  (`cannot request a time range wider than 1d`, `cannot request data older than 1w1d`). Loop one day at a
  time in Python and sum — do not try to widen the filter.
- `sum{pageViews}` exists on `httpRequests1dGroups` but not on the adaptive groups; `sum{visits}` exists
  on the RUM dataset only.

## Dimensions

The referrer dimension is `clientRefererHost` — `refererHost` does not exist. Verified working:
`clientRequestPath`, `clientRequestHTTPHost`, `clientRequestQuery` (often denied by scope), `userAgent`,
`edgeResponseStatus`, `clientDeviceType`, `clientCountryName`, `clientAsn`, `botScore`, `date`, `datetime*`.

Introspect instead of guessing:

```
{ __type(name:"ZoneHttpRequestsAdaptiveGroupsDimensions"){ fields{ name } } }
```

## Real humans: Cloudflare Web Analytics (RUM)

RUM is an account-level dataset — under `viewer.zones` it returns `unknown field`:

```
viewer { accounts(filter:{accountTag:$acct}) {
  rumPageloadEventsAdaptiveGroups(limit:200,
    filter:{date_geq:$s, date_leq:$u},
    orderBy:[count_DESC]) {
    count sum{visits} dimensions{siteTag requestPath}
  }
}}
```

Group by `siteTag` first to find the property's tag, then filter on it. The dimension set is narrower than
the zone datasets (`referrerHost` is not available here).

Use RUM for "how many people", zone datasets for "what is hitting the server". Expect RUM to be roughly an
order of magnitude below the zone total; report both numbers and name the gap.

Do not conclude a site has no RUM because no beacon markup exists in the repo — Cloudflare injects it at
the edge. Confirm by loading a page and looking for `POST /cdn-cgi/rum` in the network log.

## Reading the numbers

- One API path carrying thousands of requests where most are `403` (headless browsers) plus `499` client
  aborts and `504`/`522` origin timeouts means automation hammering that endpoint on a loaded origin —
  not user behaviour. Report it as an operational problem, not as engagement.
- Quiet `404`s on `/wp-admin/*`, `/wp/*`, `/xmlrpc.php`, `/dashboard`, `/account` are path scanners; they
  burn crawl budget and pollute every count.
- A consumer site showing an overwhelmingly desktop device split is an automation tell; do not quote that
  split as the audience.
