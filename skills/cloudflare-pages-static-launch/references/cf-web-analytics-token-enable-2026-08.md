# Enabling CF Web Analytics on a Pages static site (2026-08-11, tantrastudio.app)

Worked example: taking a static Pages site from ZERO analytics to a live beacon +
custom events, end to end, using tokens already sitting in Doppler.

## The token model (the thing that trips you up)

Cloudflare Web Analytics has THREE distinct tokens/keys. Do not mix them:

| What | Looks like | Where it lives | Use |
|------|-----------|----------------|-----|
| **Site token** | `ba49437aa7e142328a413b0c8724df88` (32-hex) | Created via dashboard "Analytics & Stats → Web Analytics → Settings → Reporting Script" (the `?pa=` value); ALSO retrievable via RUM API (below) | The beacon tag `data-cf-beacon='{"token": "..."}'`. THIS is the one you paste into HTML. |
| **API bearer** | `LrTvM8-GUws-IqmxRTORWGit6mOaM9FbrP2WlWZ0` (40-char, dashes) | Doppler `CLOUDFLARE_API_TOKEN` / `CLOUDFARE_USER_TOKEN` | Pages-Edit scoped. Can deploy Pages + read zone, but **CANNOT** create RUM sites or read site_info (auth error 10000). |
| **Global API key** | `07037a3b2d211027bb97595919481fee91217` | Doppler `CLOUDFARE_API_KEY_GLOBAL` + `CLOUDFLARE_EMAIL` | Full account access via `X-Auth-Email` + `X-Auth-Key` headers (not Bearer). This is the one that CAN list RUM sites. |

Pitfall hit: `CLOUDFARE_API_KEY_ANALYTICS` in Doppler (`0u5o4i1lbGTSrySFzX4U17lrznr8NS_radpbYA1G`) is
NOT an API bearer and NOT the site token — it fails auth on `rum/site_info/list` and
is not accepted by the beacon. Don't burn time trying it.

## Retrieving the real site token via API (no dashboard click needed)

If a Web Analytics site already exists for the zone, you can pull its token:

```bash
EMAIL="max.petrusenko@gmail.com"
GKEY="$(doppler secrets get CLOUDARE_API_KEY_GLOBAL -p api_keys -c dev --plain)"
ACC="f56dca6ee3b28dba800f82fb63f548e0"

curl -s "https://api.cloudflare.com/client/v4/accounts/$ACC/rum/site_info/list" \
  -H "X-Auth-Email: $EMAIL" -H "X-Auth-Key: $GKEY"
```

Response: array of sites, each with `ruleset.zone_name` and `site_token`.
Match `zone_name` == your domain, take `site_token`. (Do NOT rely on the top-level
`id`/`domain` fields — they come back null in this endpoint; zone_name + site_token
are the reliable fields.)

Creating a NEW RUM site also needs the global key (or a token with Web Analytics
permission): `POST /accounts/{acc}/rum/site_info` with `{"auto_install":false}` —
the Pages-Edit bearer token gets auth error 10000 on this too.

## Beacon + custom events pattern (what worked)

Beacon tag in `<head>` of every page:

```html
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "ba49437aa7e142328a413b0c8724df88"}'></script>
```

Custom events use the beacon's official API — `window._cf.push({event, props})`:

```js
if (typeof window._cf !== 'undefined' && typeof window._cf.push === 'function') {
  window._cf.push({ event: eventName, props: event });
}
```

Do NOT hand-roll a `/cdn-cgi/rum?pa=...` pixel unless you've verified that path —
the documented custom-event API is `_cf.push`. The beacon also accepts
`data-cf-analytics` attributes on elements.

## Best pattern: read the token from the beacon tag at runtime

Keep ONE source of truth. Instead of baking the token into analytics.js, parse it
from the already-present beacon script so a future token rotation is a single
HTML replace:

```js
var s = document.querySelector('script[data-cf-beacon]');
var raw = s && s.getAttribute('data-cf-beacon') || '';
var m = raw.match(/"token"\s*:\s*"([^"]+)"/);
var token = m && m[1] !== 'REPLACE_WITH_CF_SITE_TOKEN' ? m[1] : '';
```

Then gate all CF sending on `if (!token) return;` — events still accumulate in a
session array (`window.__events`) so the site never breaks and the bus is
inspectable, but nothing is persisted to CF until a real token exists. Important
for A/B tests: without a real token, `__track` writes go nowhere persistent — the
experiment is armed but blind until the token lands.

## Swap + verify recipe

```python
# swap placeholder across all html
for f in glob.glob('**/*.html', recursive=True):
    if 'REPLACE_WITH_CF_SITE_TOKEN' in open(f).read():
        ... replace with real token ...
# verify
assert no file still contains 'REPLACE_WITH_CF_SITE_TOKEN'
```

Then after deploy: `curl -s https://site/ | grep -o "data-cf-beacon='[^']*'"` must
show the real token. Also check `site/_headers` / Pages project
`build_config.web_analytics_tag` — the project-level fields stay null until Web
Analytics is enabled from the dashboard; the manual beacon works independently.

## Notes

- CI "cancelled" run next to a success is the GitHub concurrency group
  (`concurrency: group: publish-site-...`) superseding the previous push — not a
  failure. Check the LAST run for the real result.
- The RUM API token lookup means you never need Max's dashboard login for the
  token itself; his manual steps are only GSC re-crawl + GBP/Trustpilot
  verification (identity-gated, cannot be automated).
