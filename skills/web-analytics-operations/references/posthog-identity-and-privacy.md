# PostHog identity and privacy — which mode is actually in force

The client snippet is a *request*, not a fact. The mode that decides whether events land, whether
they can be stitched into sessions, and whether personal data is stored is negotiated between the
snippet and the project settings. Read both, then prove one event end-to-end.

## The configurations

| | `persistence:'memory'` | `persistence:'localStorage+cookie'` | `cookieless_mode:'always'` |
|---|---|---|---|
| writes to the device | no | yes (cookie + storage) | **no** (verified: 0 cookies, 0 storage keys) |
| consent banner needed | **undocumented** — do not claim it is exempt | yes, in the EU | no (that is the documented claim) |
| sessions, multi-page funnels, retention | **no** — a new id per page load | yes | **yes** (`$session_id` is assigned server-side) |
| cross-domain (site ↔ app subdomain) | no | yes | no |
| `identify()` / `alias()` | allowed | allowed | not usable — `alias()` is dropped at ingestion |
| session replay, surveys | break (new session per load) | yes, with masking | **impossible** — they need device storage |
| `$ip` / GeoIP | stored unless the project discards them | same | same (governed by the project setting, not the mode) |

`bootstrap.distinctID` is the escape hatch for keeping device storage out while still getting
continuity: you supply your own id (typically minted at the booking/auth boundary) instead of
letting the SDK keep one on the device. A *persistent* id is personal data either way, so it is a
product decision, not a free win.

## Traps, in the order they bite

1. **Cookieless with the project setting off captures NOTHING.** `cookieless_mode` is ignored unless
   the project's cookieless hash mode is enabled. Enable the setting first, then ship the snippet —
   the other order silently takes the site to zero events while the network tab still shows
   requests. This is the most expensive ordering mistake in the class.
2. **`ip: false` in the snippet is a deprecated no-op.** Measured on a live project: every event in
   the window carried `$ip` and `$geoip_country_code` with it set, a slice of them EU geos, on a
   site with no consent banner. The switch that actually discards IPs is the project-level setting,
   and it also suppresses GeoIP — line up a country source (CDN/zone analytics) before enabling it.
3. **Do not infer "no sessions" from the client API.** Under cookieless `get_session_id()` returns
   `null` while the stored events carry a non-empty `$session_id` assigned server-side. Judge
   sessions from the stored event, never from the client object.
4. **The resolved client config can disagree with reality.** `config.persistence` may still read
   `localStorage+cookie` while the mode writes nothing to the device. Verify by inspecting storage
   keys and cookies, not by reading the config object.
5. **Flipping modes does not rewrite history.** Data already collected keeps the identity semantics
   it was collected under, so "we can change it later" is cheap but not retroactive.
6. **Picking a mode is a data-volume decision, not only a privacy one.** A consent-gated cookie
   setup measures only the visitors who accept the banner; on a privacy-sensitive service site that
   is the smallest slice. Cookieless measures sessions and funnels for **every** visitor including
   the EU, so for the usual goal (more usable data, no banner) it is the higher-volume option, not
   the lower one.

## Pre-production verification recipe

Run this on a locally served copy before the config reaches production. Every step is cheap and
one of them has caught a real defect.

```bash
cd <site-dir> && python3 -m http.server 8971 --bind 127.0.0.1   # background
```

Then, in a bot-masked browser (mask `navigator.webdriver`, launch with
`--disable-blink-features=AutomationControlled` — see the ingest-verification note in
`posthog-api.md`), load a page that carries the snippet and assert:

```js
// 1. nothing was written to the device (only meaningful for a cookieless claim)
Object.keys(localStorage).filter(k => /ph_|posthog/i.test(k)).length === 0
  && Object.keys(sessionStorage).filter(k => /ph_|posthog/i.test(k)).length === 0
  && document.cookie.length === 0
// 2. the SDK initialised with the mode you intended
window.posthog && window.posthog.config.cookieless_mode === 'always'
```

```sql
-- 3. read the event back out of the store and check the fields that matter
SELECT event, count() AS n,
       countIf(coalesce(properties.$session_id,'') != '') AS with_session_id,
       countIf(coalesce(properties.$ip,'') != '')         AS with_ip,
       any(properties.distinct_id)                        AS sample_distinct
FROM events WHERE timestamp >= now() - INTERVAL 15 MINUTE
  AND coalesce(properties.$host,'') LIKE '127.0.0.1%'
GROUP BY event ORDER BY n DESC
```

Success looks like: the expected events present, `with_session_id` non-zero, `with_ip` zero, and
`distinct_id` showing the cookieless marker. A zero row set means the project setting is missing
(trap 1), not that the test is broken.

## Test-event hygiene

A local verification run lands real events in the production project with `$host` of `127.0.0.1`.
Exclude them from every later analysis and say so in the reply:

```sql
AND coalesce(properties.$host,'') NOT LIKE '127.0.0.1%'
```
