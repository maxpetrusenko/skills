# tantrastudio.app — traffic, CTA, and funnel measurement

## What is instrumented

- **PostHog is the event layer** (not Cloudflare Web Analytics as the old
  `docs/analytics-tracking-plan.md` claimed — that file now carries a correction banner). The snippet
  lives in every HTML file in `site/` with the `phc_` project key and `api_host: https://us.i.posthog.com`.
- `site/assets/chat.js` is the site concierge; the PostHog capture endpoint it talks to is
  `https://app.tantrastudio.app/api/public/chat` (one POST per chat open + one per user message; no polling loop).
- `site/assets/analytics.js` is the stable `window.__track` API behind the pixel. It namespaces every
  event `ts_*` and exposes the in-page bus `window.__events` (inspect it to prove an event fired).
  - `ts_page_view`, `ts_cta_clicked` (fired by document-level delegation on any `wa.me`, `/inquiry`,
    `/referral` anchor, with `cta_type` + inferred `section`; there is **no** `name` property — check
    `location`/`cta_type` when asserting completeness), `ts_chat_opened`, `ts_chat_message_sent`,
    `ts_chat_whatsapp_handoff`.
  - UTM (first-touch, sessionStorage) and the pricing A/B `variant` cookie are attached to every event.
  - Course/magnet/practitioner pages also carry `data-track="..."` hooks (22 distinct values across
    `/courses`, both guides, both online-course pages) which `analytics.js` turns into `ts_*` events.
- Cloudflare injects the Web Analytics RUM beacon **at the edge** (`POST /cdn-cgi/rum`). There is no
  beacon markup in the HTML and no `REPLACE_WITH_CF_SITE_TOKEN` to replace — do not add one.

## The wiring rules (these have failed silently more than once)

- **The snippet and `assets/analytics.js` are a pair.** `analytics.js` writes to `window.posthog` *and*
  to a local array, so a page that loads it without the snippet keeps working, logs nothing, sends
  nothing, and still looks instrumented. 29 pages (every course/guide/online-course page, `/team` + 5
  profiles, all 18 Zarya pages, `/terms`) ran blind for a month; the course and ebook surfaces had
  **zero** events in the store their entire life. `site-tools/check-analytics-wiring.py` now asserts the
  pairing in **both** directions in CI — the one-directional check is how it happened.
- **Never hand-paste the snippet.** `site-tools/_tracking.py` holds the single snippet plus
  `with_tracking()`; `gen-courses.py` and `generate-zarya.py` call it, and `_assets.py:
  sync_asset_versions()` keeps generated `?v=` tokens aligned to `site-tools/asset-version.lock.json` so
  a regenerate cannot quietly revert a cache-bust.
- **Both site generators are stale versus the shipped pages.** They rewrite live nav/footer copy
  (price guide, area calendar, leave-a-review links, the booking-rate line) and revert asset versions.
  Always `--check --diff` first and treat the generator, not the page, as the bug: fix the template or
  the copy deck, then regenerate, then re-run the gates.
- **Identity is cookieless**, deliberately: `cookieless_mode:'always'` + `person_profiles:'never'`.
  It requires the PostHog project settings `cookieless_server_hash_mode=1` (**without it cookieless
  events are ignored outright — flipping the snippet first takes capture to zero**) and
  `anonymize_ips=1`. Do not "fix" the residual `persistence:'localStorage+cookie'` in the resolved
  config — it writes nothing under cookieless (measured: 0 cookies, 0 storage keys). Replacing the old
  `persistence:'memory'` mode was the whole point: it gave 1 page view = 1 distinct id, so no sessions
  and no funnels. `ip:false` in the old snippet was a deprecated no-op — 100% of events still carried
  `$ip` and GeoIP, EU visitors included, so the switch is the project setting, not the snippet.
- **A `variant` cookie for pricing A/B is documented as attached to events.** That is a first-party
  cookie, so the "cookieless needs no banner" claim carries that caveat — verify whether it is still
  set before repeating the claim to anyone.

## Verifying analytics changes (do this before calling anything fixed)

Round trip, in this order: serve `site/` locally or wait for the deploy → load the page in a
bot-masked browser (`navigator.webdriver` masked, `--disable-blink-features=AutomationControlled`,
otherwise the SDK refuses to capture) → trigger the action → confirm the dispatch in `window.__events`
and a 200 `POST` to `us.i.posthog.com/i/v0/e/` → **read the event back** with `POSTHOG_QUERY_API_KEY`
and match the properties you sent, plus `$session_id` present and `$ip` absent.

Prefer a surface that was broken or is new: the first-ever `ts_courses_guide_tantra` is stronger
proof than one more page view.

## Reading the numbers

- **PostHog queries need `POSTHOG_QUERY_API_KEY` (`phx_`, scope `query:read`).** It now exists in Doppler
  (`api_keys/prd`, also `tantra-studio/dev`) and on `mini`'s `~/.hermes/.env`; the heartbeat cron on
  `mini` is live and alerts on a bad key, so "tracking is unmonitored" is no longer the default answer —
  check the heartbeat log before claiming silence.
- **Cloudflare token:** in Doppler `api_keys/prd`, `CLOUDFLARE_API_KEY_ANALYTICS` carries zone
  analytics; `CLOUDFLARE_USER_TOKEN` / `CLOUDFLARE_API_TOKEN` list zones but are denied
  `zone.analytics.read`. Zone `tantrastudio.app`; RUM `siteTag` `b6ee9a3568704c6d84ff8c328a4e051c`
  (re-verify by grouping RUM by `siteTag`).
- **Always quote RUM, not zone totals.** Zone pageviews run ~1,200–1,750/day while real browsers are
  ~26 visits/day — roughly 90–95% of zone volume is crawlers, scanners, and our own CI. Weight adaptive
  rows by `sampleInterval` before quoting any of it.
- **Country/geo data now comes from Cloudflare, not PostHog.** Discarding IPs removed `$geoip_*` from
  events, which is the accepted cost of the identity mode.
- Funnel stages analytics cannot show live in the app state: Supabase `tantra_state` table on
  `supabase.maxpetrusenko.com`, rows `development` and `production` (read `production`). The REST call
  needs a browser-like `User-Agent` header or Cloudflare answers `error code: 1010`.
  Collections: `threads` (site chat), `messages`, `clients`/leads, `websiteHandoffs`, `enrollments`.
- **Filter CI records before counting:** visitor ids prefixed `ci-golden-` and `hermes-` are synthetic
  (the live golden-path gate creates handoffs on every run).

## Shipping a site change safely

PR → required checks green on the self-hosted mini runner → merge → `Publish Marketing Site` deploys.
Two things bite:

- **One red gate stops EVERY deploy** before the deploy step, so production drifts behind `main` while
  runs show as queued or cancelled. The courses-generator proof (`test-courses-generator.py`) is the one
  that fails this way. Fix the gate; do not hand-deploy around it.
- **The runner is a single serial self-hosted box**, so a `pending` queue is normal. Merging while checks
  are pending is how an asset-version miss (a content change with no `?v=` bump, leaving cached visitors
  on the old file) reaches production.

## The handoff funnel and its known leak

`handoff_pending` is the **designed** resting state after a visitor consents to the WhatsApp handoff
(`src/public-handoff.js`: `recordWebsiteHandoffConsent` records consent + an idempotent packet and
waits for the visitor to press Send in WhatsApp). The record only becomes actionable when the projection
lane flips `projectionStatus.{tickets,clients,whatsapp}`.

That lane runs on `mini` with dry-run env prefixes — check them before diagnosing a "broken" funnel:

```
TANTRA_WORKFLOW_ADAPTER=dry-run          wa-cli-loop.sh
TANTRA_NOTION_PROJECTION_SYNC=dry-run    tantra_whatsapp_notion_tick.sh
TANTRA_WORKFLOW_ESCALATION=dry-run       tantra_whatsapp_operator_alert_tick.sh
```

With those set, `~/.hermes/logs/tantra-whatsapp-notion-tick.log` returns `{"status":"disabled"}` for
every handoff, so consented handoffs accumulate at `handoff_pending` and nothing reaches clients,
tickets, or WhatsApp on our side. Confirm the projection env before telling anyone the pipeline works.

## Attribution you can read today (no analytics key required)

Each handoff packet carries `packet.source_metadata.observedSource` / `sourceConfidence`
(`chatgpt`, `google`, `referral`, `direct`), plus `known_fields` / `missing_fields` for routing
completeness. This is the cheapest source-share measurement available and it is where the site's
AI-search share shows up (`utm_source=chatgpt.com`, high confidence). Cities are `Ubud`/`Bali`-heavy
and the traffic is mobile — treat desktop-heavy zone splits as automation, not audience.

## Repro scripts

`work/` in the `tantraStudio/` repo holds the throwaway pullers: `cf_token_test.py`, `cf_aggregate.py`,
`cf_rum_tantra.py`, `prod_state.py`, `funnel.py`, `funnel2.py`, `handoff_sources.py`,
`chat_api_callers.py`. Findings doc: `docs/analytics-funnel-audit-2026-09-14.md`.

Project-wide rules for analytics work live in `web-analytics-operations`; the runnable capability probe
is its `scripts/posthog_probe.py`.
