# Ranking snapshots: Search Console API + SERP probe

Depth layer for `seo-geo-discovery-audit`. Use when the ask is "how is our ranking?" — for one property or
the whole portfolio. Impressions alone cannot answer it; position data can.

## Instrument 1: Search Console API via the fleet service account

The service-account JSON is already in Doppler (`GSC_SERVICE_ACCOUNT_JSON`). Pull it inside a script with
`doppler secrets get <NAME> --plain`; never print it.

Flow:

1. Sign a JWT (RS256) with the SA private key: `aud=https://oauth2.googleapis.com/token`,
   `scope=https://www.googleapis.com/auth/webmasters.readonly`, `iat` now, `exp` ~1h.
2. Exchange at `https://oauth2.googleapis.com/token` with
   `grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer`.
3. `GET https://www.googleapis.com/webmasters/v3/sites` → every property the SA can READ.
4. `POST https://www.googleapis.com/webmasters/v3/sites/<siteUrl>/searchAnalytics/query` with
   `{startDate, endDate, dimensions: ["query","page"], rowLimit: 25}` (URL-encode the site in the path).

Traps that cost a round trip each:

- **The scope is the auth scope, not the API's base URL.** Sending
  `https://www.googleapis.com/webmasters/v3/` as the scope returns `invalid_scope`; the accepted values are
  `https://www.googleapis.com/auth/webmasters.readonly` or `.../auth/webmasters`.
- **Site URL form matters**: a URL-prefix property is passed exactly as configured (scheme, and the trailing
  slash if the user configured one); a domain property is `sc-domain:<domain>`.
- **Step 3 is the access check and must run first.** A property absent from a 200 response means the SA has
  no access — NOT that the domain has no data. Do not report "no GSC data" without listing what the SA sees.
- **A `google-site-verification=...` TXT on the apex proves a property EXISTS** under whichever Google
  account created it, even when the SA cannot read it. That is one human step from measurable (Search
  Console → Settings → Users and permissions → add the SA's `client_email`); request it rather than answering
  the ranking question from SERP probes alone.

## Report shape

Per property: clicks, impressions, CTR, average position over the window; then the top queries with their
own positions and clicks. Compute CTR from the two integers rather than trusting a displayed percentage, and
read the companions before calling a number good:

- High CTR at a mediocre average position = the impressions are largely branded/navigational. Restate the
  absolute (a spectacular CTR on a small base is a small number of visits) and do not call it a ranking win.
- Average position is an impression-weighted mean across every query in the property, so it moves for reasons
  unrelated to the money query. Always pull the money query's own row before drawing a conclusion.
- A property absent from the SA's site list gets no verdict from this instrument: say `access missing` and
  fall through to instrument 2.

## Instrument 2: Brave SERP position probe

`export BRAVE_API_KEY=$(~/.hermes/scripts/brave-key)` then, per query,
`https://api.search.brave.com/res/v1/web/search?q=<urlencoded>&count=20`, parsing `web.results[].url`.

- **Pace the queries.** A batch fired back-to-back returns 429; sleep ~1s or more between queries and rotate
  to another key from the helper on a persistent 429. A 429 is not "not ranked".
- **`site:` is unsupported here** — it returns 0 even for an indexed domain, so the absence of a `site:`
  result is never evidence of de-indexing. Use plain queries and look for the host in the top N.
- Probe the head term AND the long-tail/how-to tier separately. A property at #3 for the head term can be
  absent from the entire "how do I …" tier, which is where the volume sits.
- **For an extension/browser product the store listing is a SERP occupant too.** Resolve the extension id to
  `chromewebstore.google.com/detail/<id>` and check whether the listing, not the domain, holds the head slot.
  Own-listing occupancy is part of the ranking picture and changes what the site's own pages should target.

## Sitemap coverage against the content source

A ranking report without the discovery gap is incomplete. Count `<loc>` entries in the live sitemap and
compare against the content source's own inventory (post array, CMS export, file list). A blog of ~110 posts
whose sitemap carries 12 URLs — blog index plus two posts — means the rest have no crawl path, and no amount
of copy work fixes that. Report the two counts side by side and name which surface is incomplete.

## Claiming a property for the service account — and why a 200 does not mean access

If the goal is to make a property the service account cannot read become readable, the DNS-TXT route looks
like it closes the gap. It does not, and knowing where it stops saves a false "GSC connected" report. Flow:

1. Sign a JWT for the same SA with scope `https://www.googleapis.com/auth/siteverification` (the `auth/...`
   form again — the API's base URL is not a scope).
2. `POST https://www.googleapis.com/siteVerification/v1/token` with
   `{"verificationMethod":"DNS_TXT","site":{"type":"INET_DOMAIN","identifier":"<domain>"}}`
   → returns a `google-site-verification=...` value.
3. Add it as a TXT record on the apex through the owner's DNS API (Cloudflare: `GET /zones?name=<domain>`, then
   `POST /zones/{zone}/dns_records` with `type: TXT`, `name: @`). Multiple `google-site-verification=` TXT
   values coexist, so this does not disturb the account that already verified the domain. Confirm with
   `dig +short TXT <domain>`.
4. `POST https://www.googleapis.com/siteVerification/v1/webResource?verificationMethod=DNS_TXT` with the same
   `site` object → **HTTP 200**.
5. Now run the test that actually matters: `GET /webmasters/v3/sites` must list the property, and
   `searchAnalytics/query` for `sc-domain:<domain>` must not 403.

**Measured outcome: step 4 returns 200 and step 5 still fails** with `403 User does not have sufficient
permission for site 'sc-domain:<domain>'`. Ownership in Google's verification system does not create a
Search Console property owned by a service account, and the Webmasters API no longer exposes `sites.add`
(deprecated and removed), so there is no API-only path. The TXT record is harmless and can stay. The gap
closes only when a human with access adds the SA's `client_email` under that property's Settings → Users and
permissions, or creates the property themselves. Report it as: verification layer done, access still
`missing`, one user-add from measurable — never as connected.
