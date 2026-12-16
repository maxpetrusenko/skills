# Cloudflare analytics via GraphQL

Two different datasets answer two different questions. Do not mix them.

| Question | Dataset | Level | Sampling |
|---|---|---|---|
| How many requests/pageviews hit the zone | `httpRequests1dGroups` | zone | unsampled |
| Which paths / UAs / statuses / countries | `httpRequestsAdaptiveGroups` | zone | **sampled** (`sampleInterval`) |
| What real browsers loaded | `rumPageloadEventsAdaptiveGroups` | **account** | unsampled 7 days, ~10% after |

Endpoint: `POST https://api.cloudflare.com/client/v4/graphql`, header
`Authorization: Bearer <token>`, body `{"query": ..., "variables": {...}}`.

## Finding a token that can actually read analytics

Tokens are per-purpose and a zone-read token is NOT an analytics-read token.
List names without values first, then probe each by making the call you need:

```bash
doppler secrets --project <p> --config prd --only-names | grep -iE 'cloudflare|cf_|analytics|dns|zone'
```

Working pattern: pull the value inside a short-lived child process and never
print it —

```python
subprocess.run(["doppler","secrets","get",NAME,"--project",P,"--config",C,"--plain"],
               capture_output=True, text=True).stdout.strip()
```

Probe results seen in practice: the *analytics* token reads zone analytics but
cannot list DNS or Pages; the *user*/*DNS* tokens list zones and Pages but answer
`does not have permission 'com.cloudflare.api.account.zone.analytics.read'` on
the analytics datasets. Keep them as separate variables and pick per call.

A malformed token (e.g. a repo `.env` copy one character short of the real 40)
fails with `Invalid format for Authorization header`, which reads like a scope
problem and is not — always compare the token's length against the secret-manager
copy before reasoning about permissions.

## Free-plan range and retention caps (hit these or waste turns)

- `httpRequestsAdaptiveGroups`: **max 1-day range per query**. A wider range
  returns `cannot request a time range wider than 1d`. Loop day by day and
  aggregate in Python.
- Adaptive-group data older than ~8 days returns
  `cannot request data older than 1w1d` — a 7-day loop is the practical window.
- `httpRequests1dGroups` takes `date_geq` / `date_leq` as `YYYY-MM-DD` (a full
  ISO timestamp errors with `date format should be '2006-01-02'`).
- `clientRequestQuery` is plan-gated on free zones
  (`does not have access to the field 'clientrequestquery'`). UTM analysis must
  come from the app/product layer instead.

## Sampling: weight every adaptive total

Adaptive rows expose `avg{sampleInterval}` (observed ~1.02–1.12). Query it and
multiply, or totals are undercounts:

```graphql
query($z:String!,$a:Time!,$b:Time!){
  viewer{zones(filter:{zoneTag:$z}){
    httpRequestsAdaptiveGroups(limit:200, filter:{datetime_geq:$a, datetime_leq:$b}, orderBy:[count_DESC]){
      count
      avg{sampleInterval}
      dimensions{clientRequestHTTPHost edgeResponseStatus clientRequestPath}
    }
  }}
}
```

`estimate = count * (avg.sampleInterval or 1)`. State the inflated number and
say it is weighted; a raw sum quoted as the total is the classic error.

## Dimension gotchas

- Referrer host is `clientRefererHost` (and `clientRequestReferer` for the full
  URL) — `refererHost` is an **unknown field** and aborts the whole query.
- Adaptive groups have no `sum{pageViews}`; only `count` (+ `sum{visits}` on RUM
  datasets).
- Introspect rather than guess:
  `{__type(name:"ZoneHttpRequestsAdaptiveGroupsDimensions"){fields{name}}}`.
- One bad field name fails the entire query with `unknown field` — read the first
error before retrying variants.

## Always split by hostname

A zone covers every subdomain, so a zone total is not the marketing site:

```graphql
dimensions{clientRequestHTTPHost edgeResponseStatus}
```

Then per host, rank the status codes. This is the difference between "2,000 5xx,
looks like a flaky origin" and "one hostname is 99% 522 and it is the one people
type". Apex vs `www` vs `app.` routinely differ by an order of magnitude in
success rate.

## RUM (real browsers) at account level

```graphql
query($a:String!,$s:Date!,$u:Date!,$tag:String!){
  viewer{accounts(filter:{accountTag:$a}){
    rumPageloadEventsAdaptiveGroups(limit:300, filter:{date_geq:$s, date_leq:$u, siteTag:$tag}, orderBy:[count_DESC]){
      count sum{visits} dimensions{date requestPath}
    }
  }}
}
```

- The dataset lives under `viewer.accounts`, not `viewer.zones`.
- Every property has a `siteTag`; list sites with `dimensions{siteTag}` first and
  match the site by its paths, since the tag is opaque.
- `referrerHost` is not a valid RUM dimension.
- Unsampled for the most recent 7 days; older data is aggregated to roughly 10%
  (Cloudflare Web Analytics FAQ), and per-page counts are rounded. Pull the last
  7 days for a quotable number; treat longer ranges' per-page rows as indicative.
- The beacon is injected at the edge for proxied zones, so its absence from the
  site's HTML files tells you nothing — look for `POST /cdn-cgi/rum` in the
  browser network log instead.
