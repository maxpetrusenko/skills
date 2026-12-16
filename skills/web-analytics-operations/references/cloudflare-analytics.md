# Cloudflare analytics — datasets, sampling, free-tier limits

## Tokens

A Cloudflare API token is exactly 40 characters. A truncated value fails with
`6003 Invalid request headers` / `6111 Invalid format for Authorization header` rather than an auth
error, which reads like a malformed request instead of a short secret. When a token fails that way,
check its length and re-pull the value from the secret store — the same token is often correct in
one config and truncated in another.

Separate tokens carry separate permissions. The one that can list `/zones` may still lack zone
analytics read, and vice versa: a working token for one dataset is not evidence for another.

## Two datasets, two questions

| Dataset | Scope | Answers | Sampled? |
|---|---|---|---|
| `httpRequests1dGroups` | zone | daily requests / page views / uniques | no |
| `httpRequestsAdaptiveGroups` | zone | breakdowns by path, host, UA, status, country | **yes** |
| `rumPageloadEventsAdaptiveGroups` | account | real-browser page loads and visits, keyed by `siteTag` | >7 days is ~10% |

GraphQL endpoint: `POST https://api.cloudflare.com/client/v4/graphql`, bearer token.

## Weight every adaptive row

Adaptive rows expose `avg { sampleInterval }` (observed ~1.02–1.13). `count` is the sampled count,
so the estimate is `count * sampleInterval`. Summing raw `count` understates the total by several
percent, and the error is not uniform across rows.

```graphql
httpRequestsAdaptiveGroups(limit: 200, filter: {datetime_geq: $a, datetime_leq: $b}, orderBy: [count_DESC]) {
  count
  avg { sampleInterval }
  dimensions { clientRequestHTTPHost clientRequestPath edgeResponseStatus clientDeviceType userAgent }
}
```

## Free-tier caps (they look like query errors)

- Adaptive datasets: a range wider than about a day is refused ("cannot request a time range wider
  than 1d"), and data older than about eight days is refused ("cannot request data older than
  1w1d"). **Loop day by day and aggregate in code.**
- `httpRequests1dGroups` takes `Date` values formatted `YYYY-MM-DD`, not timestamps — a full
  timestamp fails with a format error.
- Dimensions `clientRefererHost` and `clientRequestQuery` are unavailable on lower plans ("does not
  have access to the field"). Get source attribution from the event store instead.
- `httpRequestsAdaptiveGroups` has no `sum { pageViews }`; page views come from `1dGroups` or RUM.

## Zone totals are not site traffic

A zone covers every subdomain. Break down by `clientRequestHTTPHost` before concluding anything
about a site: on one property the apex was ~52% of zone requests, the app subdomain ~45% and www
~3%. Raw request counts are also dominated by automation — headless browsers, `curl`, scanners,
uptime probes — so a zone page-view number is not a visitor count.

Real-user numbers come from the RUM dataset keyed by the site's `siteTag`. Find the tag by grouping
account-level RUM by `siteTag` and matching the paths to the property. RUM caveats:

- Only the last 7 days are unsampled; older data is aggregated to roughly 10%, so long-range
  per-page counts are directional.
- Low-volume per-page counts round to multiples of ten, so a page showing `0` may have had a
  handful of visits. Quote totals, not single-page figures, on a small site.
- With automatic setup there is no beacon tag in the HTML (the edge injects it), so grep the network
  log for `POST /cdn-cgi/rum` rather than the files.
- Ad blockers drop the beacon entirely, while edge request counts still see the page load — another
  reason the two numbers will not agree.

## Cloudflare Pages hostnames

A DNS record is not a claimed hostname. A proxied `CNAME <host> -> <project>.pages.dev` serves
nothing until the Pages project claims that hostname as a custom domain; the edge then returns
**522** for that host while the apex is a fast 200. Confirm with curl, then fix it at the platform:

```
GET  /accounts/{account_id}/pages/projects/{project}          -> source, build_config, latest_deployment
GET  /accounts/{account_id}/pages/projects/{project}/domains  -> hostnames actually attached
POST /accounts/{account_id}/pages/projects/{project}/domains  {"name": "www.example.com"}
```

`latest_deployment` is also the fastest way to learn what is actually live: it carries
`deployment_trigger.metadata.commit_hash` and `branch`, and `source: null` means direct upload
rather than a git-connected build.
