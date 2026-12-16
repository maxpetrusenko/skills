---
name: web-analytics-operations
description: Use when reading, verifying or auditing web analytics.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [analytics, posthog, cloudflare, measurement, funnel, watchdog, verification]
    related_skills: [uptime-monitoring-operations, website-build-and-edit, public-web-property-ops, seo-geo-discovery-audit]
---

# Web analytics operations

## Trigger

Use when asked what the numbers are, whether traffic or conversions moved, where people click, or
whether tracking works; when building a funnel/CTA/pages report; when wiring or auditing an
analytics watchdog; and when auditing analytics for any Max property (marketing site, app, or
both). Also use it before quoting a dashboard number in a reply.

Depth lives in `references/`: `posthog-api.md` (endpoints, scopes, HogQL recipes, rate limits),
`cloudflare-analytics.md` (datasets, sampling, free-tier caps, Pages hostnames),
`funnel-verification.md` (proving an event actually reaches the store),
`posthog-identity-and-privacy.md` (which identity mode is actually in force, the preconditions
that decide whether events land at all, and what each mode costs).
`scripts/posthog_probe.py` is a runnable, non-mutating capability probe.

## Non-negotiable rules

1. **A write key cannot read, and a missing read key is not broken tracking.** An ingest key
   (PostHog `phc_`, a GA measurement id) is public and write-only. Reading needs a separate
   credential with a read scope. Never report "analytics is broken" because you could not read
   it; report that the read credential is missing. Name the two separately in every reply.

2. **Prove the ingest path in a bot-masked browser before believing a negative.** Client SDKs
   detect automation and withhold events, so a headless run shows zero captures and looks like a
   wiring failure. Mask `navigator.webdriver` and launch with
   `--disable-blink-features=AutomationControlled` before concluding anything, then confirm a real
   `POST` to the capture endpoint returned 200. A tracking conclusion drawn from an unmasked
   headless browser is worthless in BOTH directions.

3. **Read with HogQL, and use the query kind the API currently accepts.** `kind: "HogQLQuery"`.
   A stale `kind: "SQL"` is rejected with a 400 parse_error — and a script that has never had a
   working credential can carry that bug invisibly, because the credential error masks it. When
   you provision a key into a script that has never run, run it by hand immediately and read the
   output; that run is the first time the rest of the script is exercised.

4. **Check identity before trusting any per-user metric.** Compare `count()` with
   `count(DISTINCT distinct_id)`. If they match, the SDK mints a new id per page load (session
   persistence set to memory), so sessions, retention and user-level funnels do not exist no
   matter what the dashboard shows. Say that before anyone optimises against them.

5. **A partial break looks exactly like a healthy dashboard.** A count of "any event" keeps
   passing while the conversion events go silent, because page views never stop. Always read a
   per-day, per-event table for the same window, and treat "views firing, conversions at zero" as
   the finding it is. This is also why a liveness watchdog must watch the conversion events
   themselves — see `uptime-monitoring-operations`.

6. **Never divide a zone total by a site total.** A CDN zone covers every subdomain, so a zone
   request count includes the app and its API. Split by hostname before drawing any
   bot-versus-human conclusion, and take real-user numbers from the RUM dataset rather than
   differencing two different measurements.

7. **Weight sampled data, and know the free-tier caps.** Row counts from adaptive datasets are
   sampled — multiply by the row's sample interval. Free plans restrict those datasets to a short
   per-query range and a short history, so a wide date range fails outright; loop per day and
   aggregate in code. Long-range RUM data is aggregated down, so it is directional only.

8. **A credential that arrives as a screenshot is not "read" until the server accepts it.** A
   long random string has ambiguous letter case and several OCR passes will disagree. Take
   multiple passes with different preprocessing, then confirm with one authenticated call — a 200
   proves the string, nothing else does. Never hand-guess a variant, and write the value from a
   file into the secret store instead of echoing it.

9. **Unattended hosts get read-only credentials, and scope probes must not mutate.** A key living
   on a shared always-on box and running on cron should carry read scopes only. Probe write scopes
   with a request that cannot create anything (PATCH a non-existent id: 403 = scope absent, 404 =
   scope present) — posting a partial body to a create endpoint often SUCCEEDS and leaves probe
   objects in a production project. If you do create something, delete it and prove the counts
   returned to baseline in the same reply.

10. **Name the source and the window on every number you quote.** "312 page views, last 7 days,
    PostHog" beats "traffic is up". When two sources disagree, report both and say which you trust
    and why.

11. **The event layer and the SDK snippet are a pair; a page with one and not the other loses
    everything, silently.** A helper that pushes to `window.posthog` *and* to a local array keeps
    working when the SDK is absent: no error, no network request, nothing in the store, and the
    page still looks instrumented. Audit every page for the pairing (loads the helper AND
    initialises the SDK), and make the CI gate assert **both** directions — the one-directional
    gate is exactly how a whole product surface reports zero events for a month while looking
    wired. Generators are the usual culprit: a hand-pasted snippet is simply absent from the
    template that renders the page, so hand-fixing pages without fixing the template re-breaks
    them on the next generator run.

12. **Trust the project settings, not the snippet.** Client-side privacy flags get deprecated into
    no-ops: `ip: false` does not stop `$ip` and GeoIP being stored (measured: 100% of events in
    the window carried both, including EU visitors on a site with no banner) — the switch that
    works is the project-level IP-discard setting. The reverse trap is worse: a client cookieless
    flag is **ignored entirely** unless the matching project setting is enabled first, so shipping
    the snippet alone can take capture to zero. Read the project object, confirm each setting by
    an independent GET after writing it, and prove one real event end-to-end before calling the
    config live. Full decision table: `references/posthog-identity-and-privacy.md`.

13. **Verify a config change on a locally served page before production.** Serve the site
    directory, load it in a bot-masked browser, then read the emitted event back from the store:
    assert the device stored nothing, the session id is present, and the fields you expect gone are
    gone. It costs one command and catches the silent-zero-capture case above without a deploy.
    See the recipe in `references/posthog-identity-and-privacy.md`.

14. **A merged fix is not a live fix: confirm the deploy, not the merge.** A red gate earlier in the
    deploy workflow stops the deploy entirely, so the site keeps serving the last good build while
    runs read as queued or cancelled and the fix looks like it "did not work". Check the deploy
    workflow's own conclusion for the merge commit, then fetch the deployed file and grep for a
    marker only the new build contains. On a single self-hosted runner a long `pending` queue is
    normal — separate `queued` from `failed` before escalating — and never merge while required
    checks are pending: the gate catches what a local run missed, and a content change shipped
    without its cache-bust bump is the classic one.

## Procedure — answering a numbers question

1. Resolve a read credential (env first, then the secret store). If none exists, stop and ask for
   one; do not substitute a write key.
2. Confirm the project and its timezone, then pull the event inventory for the window before any
   aggregate: event name, count, distinct-id count. This is where a silently dead event shows up.
3. Pull the funnel in order — views, opens, messages, clicks, handoffs — per day AND by the
   property that attributes them (CTA type, section, path, source). A total without a per-day
   breakdown hides a break that started mid-window.
4. Pull acquisition separately: `utm_source` when the link carries it, referrer when it does not.
   One dominant AI-search referrer is a strategy input, not a curiosity.
5. Cross-check against the backend that owns the same outcome (the app's own records of consent,
   signups, orders). Click counts and record counts differ legitimately; a large gap is a finding,
   so state it as one and go find where the clicks died.
6. Report counts at each step with source and window. Never present a dashboard total you have not
   re-derived.

## Procedure — is analytics actually live?

1. Confirm the SDK loads on the live page and the capture request leaves the browser (rule 2).
2. Confirm the ingest endpoint accepts a synthetic event for this project (200 `status: Ok`).
3. Confirm the store holds data for the last 24h and the last 7d, per event.
4. Only then attribute a gap to the site rather than to the read path.

## Pitfalls

- **Auto-injected analytics leave no markup to grep for.** A CDN that injects its beacon at the
  edge means the HTML has no beacon tag at all; absence of markup is not absence of collection.
  Look for the beacon's own request (e.g. `POST /cdn-cgi/rum`) instead.
- **Deleting analytics objects is usually a soft delete.** A `DELETE` that returns 405 means the
  resource only supports `PATCH {"deleted": true}`. Verify by re-listing, not by the status code.
- **Referrer and query-string dimensions are commonly gated on lower plans.** An "does not have
  access to the field" error is a plan limit, not a typo — fall back to the fields you do have
  (path, hostname, user agent, status) and get attribution from the event store instead.
- **An events *definition* list is not the event data.** Its "last seen" can lag. Confirm a
  suspected stop with raw rows ordered by timestamp, not with the catalogue.
- **An aggregate can return a stale or partial view.** When a per-day table contradicts a raw
  listing, believe the raw listing, re-run the aggregate in a different shape, and report the
  resolved answer — never report the first confusing table as a finding. A false "tracking died"
  alarm costs more than the extra query.
- **A generator run can revert a cache-bust and no reviewer notices.** A template that hardcodes
  `?v=N` on an asset reference silently undoes a version bump on the next render: the repo looks
  correct, the new file is deployed, and returning visitors keep the stale asset the bump was meant
  to replace. Make generators read the token from the version lock file at render time, and treat an
  unexplained `?v=` change in generated output as this bug rather than a flake.
- **Never run a page generator without diffing what it intends to write.** Generated output drifts
  from the shipped page over time (copy, nav, footer, asset versions), so a plain regenerate
  deletes live content and can REVERT the very fix you are shipping. Always run the generator's
  `--check --diff` first, read the hunks, and only then decide between fixing the template/deck and
  regenerating.
- **Required properties are per event; a completeness matrix is not.** Checking every property on
  every event reports ~100% "missing" for properties that event never carried, and a monitor that
  cries wolf gets ignored. Assert each property only against the event that owns it (a message
  event owns its character count; a page-view event does not).
- **Scope a per-surface silence check to surfaces that should convert.** Unscoped, every article
  page with traffic and no conversion reports as broken, and the real finding — a product surface
  emitting nothing at all — drowns in the noise.
