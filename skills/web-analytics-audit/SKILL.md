---
name: web-analytics-audit
description: Use when auditing site traffic, CTA and funnel analytics.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [analytics, traffic, funnel, posthog, cloudflare, measurement, web-audit]
    related_skills: [public-web-property-ops, seo-geo-discovery-audit, tantrastudio-project]
---

# Web Analytics Audit — traffic, CTA, funnel

## When to Use

Use when the ask is "check the analytics", "what is the traffic", "what do people click", "is the
pixel working", or "how do we get more of it" for a live public site or web app — and when a funnel
number has to be reported to the user as truth.

The deliverable is a measured funnel with named sources. Not a plan, not a dashboard tour, and not a
number estimated from a request count.

## Order of Operations

1. **Establish which analytics layer is actually live.** Grep the deployed HTML and JS for the vendor
   snippet and its key prefix. Check each layer separately — a repo's tracking-plan doc is routinely
   stale, and a CDN's analytics beacon can be injected at the edge with no matching markup anywhere in
   the repo (`POST /cdn-cgi/rum` with zero `cloudflareinsights` strings in the source).
2. **Check the read path before quoting anything.** Write keys and read keys are different credentials.
   If only a write key exists, say the funnel is unreadable and name the exact credential to add.
3. **Verify the tag end to end from a bot-clean browser.** See the pitfalls below — this is the step that
   produces confidently wrong answers in both directions.
4. **Separate human from bot traffic before any traffic claim.** Quote a real-browser number next to the
   raw request total and state the gap.
5. **Mine first-party records** for the funnel stages analytics does not carry (leads, handoffs,
   enrollments), filtering synthetic test rows out.
6. **Check that anything sitting in a `pending` state has a worker that advances it.** A designed resting
   state and a stalled queue look identical from the record.
7. **Report, then rank fixes.** Recovery actions outrank acquisition tactics.

## Always-On Rules

**A public write key cannot read data.** PostHog's `phc_` project key ingests only; querying events
(HogQL via `/api/projects/@current/query/`) needs a personal API key (`phx_`, scope `query:read`). Before
reporting "analytics is broken", confirm the blocker is not simply read access.

**Credential discovery order**, then ask the user to store it — never have them paste a secret into chat:

1. `doppler secrets get <NAME> --project <p> --config prd --plain`
2. `~/.hermes/.env` on **every** host the job runs on (the always-on box is often the one holding the key)
3. the deploy platform's app env (Coolify / Pages / Vercel)
4. OS keychain / password manager

**Never diagnose a front-end tag from an automation browser.** Bundled analytics SDKs detect automation
(`navigator.webdriver`) and silently refuse to capture. A headless session showing zero captures proves
nothing about the live site; shipping a snippet "fix" from that result breaks a working install.

**Prove the event was sent, not that the SDK loaded.** Read the site's own event bus if it exposes one
(`window.__events`-style arrays), enable SDK debug logging, and confirm a real capture request in the CDP
network log. Do not monkey-patch `window.fetch`/`sendBeacon`/`XHR` to observe captures — bundled SDKs
cache their transport reference, so the patched global reports zero while captures leave normally.

**A watchdog with no key is not monitoring.** A commented-out cron entry, or a script that exits early on
missing credentials, produces no log line and no alert. Confirm the heartbeat's log file exists before
telling anyone they are covered.

**Traffic counts are not visitors.** Raw CDN request counts are dominated by crawlers, path scanners
(`/wp-admin/*`, `/xmlrpc.php`), uptime checks, SEO tools, and the owner's own CI. Always report the
real-browser number alongside and name the bot share. A device split that is implausibly desktop-heavy on
a consumer site is itself evidence of automation.

**Self-generated traffic pollutes both the numbers and the origin.** If one API endpoint carries
thousands of requests of which most are `403` (headless browsers) or `499` (client aborts), that is the
owner's own automation plus scanners on a loaded origin — say so, and separate it from user behaviour.

**Mine first-party attribution before adding instrumentation.** Lead/handoff rows frequently already
carry `referrer` / `utm_source` / an `observedSource` classification per row. That is the most precise
attribution available, it is free, and it is the only practical way to size assistant referrals (they
land with `utm_source=chatgpt.com` and no usable referrer header). Exclude synthetic records — CI/eval
rows carry tell-tale id prefixes.

**Report what you could not read.** State the blocker, the exact credential or permission that unblocks
it, and what the readable data does show. Never fill the gap with an estimate presented as measurement.

## Pitfalls

- **Bot detection disables capture silently.** posthog-js logs
  `[WebExperiments] Refusing to render web experiment since the viewer is a likely bot` and then sends
  nothing. Mask `navigator.webdriver` via an init script and pass
  `--args "--disable-blink-features=AutomationControlled"` before running any capture test.
- **A synthetic event you fired yourself is not evidence the site sends.** `POST /i/v0/e/` returning
  `{"status":"Ok"}` proves the endpoint and key work; only a page-load capture in the network log proves
  the site is wired.
- **A loaded SDK with a blank token looks identical to a dead one.** Check `posthog.__loaded`,
  `posthog.config.token`, `posthog.config.api_host`, `posthog.get_distinct_id()` from the page.
- **`persistence: 'memory'` + `person_profiles: 'identified_only'` on an anonymous site** logs a
  distinct-id churn warning. That is an identity warning, not the cause of missing events.
- **Free-tier CDN query limits look like permission errors.** Cloudflare adaptive-group datasets cap the
  span at 1 day and the history at ~8 days on free plans; loop day-by-day instead of widening the filter.
- **Don't quote a per-request metric as a session metric.** `sum{visits}` and raw `count` are different
  audiences; conflating them overstates traffic.
- **A stale tracking-plan doc is worse than none.** If it contradicts the code, correct it in place with a
  dated banner pointing at the fresh audit rather than leaving both to be believed.

## References

- `references/posthog-audit.md` — key types (`phc_` vs `phx_`), the HogQL query form, key discovery,
  three-step write-path verification, and the bot-detection capture trap.
- `references/cloudflare-traffic-data.md` — token scopes, zone vs account-level RUM datasets, free-plan
  limits, working dimension names, and how to read the resulting numbers.
- `references/first-party-funnel-mining.md` — reading app state / lead tables read-only, filtering test
  rows, diagnosing a lane that rests at `pending`, and the answer shape for a funnel audit.

Worked example of this whole lane on a client property: `tantrastudio-project` →
`references/funnel-and-analytics.md`. Discovery-surface (SEO/GEO) concerns belong in
`seo-geo-discovery-audit`; deploy and infra verification belong in `public-web-property-ops`.

## Report Shape

```text
Readable:      <what you could measure, with the source of each number>
NOT readable:  <blocker + the exact credential/permission that unblocks it>
Traffic:       <real-browser number vs raw total, bot share named>
Funnel:        <stage counts, test rows excluded, stuck stages + how many real users they trap>
Fixes, ranked: recovery first, then acquisition
```

Lead with the blocker — a user who believes the funnel is measured will make decisions on a number that
never existed.
