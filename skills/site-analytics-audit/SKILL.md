---
name: site-analytics-audit
description: "Use when auditing a site's traffic, events, or funnel."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [analytics, posthog, cloudflare, traffic, funnel, measurement, audit]
    related_skills: [analytics-tracking, prod-app-infra-triage, cloudflare-pages-static-launch, seo-geo-discovery-audit]
---

# Site Analytics Audit

Use when asked what a live property's traffic is, what people click, how the
funnel performs, or "check PostHog" / "why is traffic up". The deliverable is
numbers that each name their source and layer, plus the leaks those numbers
imply — not a dashboard tour and not a guess dressed as a total.

## Rules that apply to every audit

1. **Establish READ access before promising any number.** Every analytics stack
   splits write keys from read keys, and only the write key is usually lying
   around (it ships in the public page source). PostHog: `phc_` project keys are
   write-only; `phs_` project secret keys are server-to-server but currently
   support only `endpoint:read`, so they cannot query; `/api/projects/:id/query/`
   needs a `phx_` personal key with `query:read`. Search every place a key can
   live before declaring a blocker — Doppler (list NAMES only), the host env
   files on each machine that runs the job, the repo `.env*`, the keychain, the
   orchestrator's own env — and say which of them you checked. If the read key is
   genuinely absent, state which credential type is needed and WHERE to store it
   (Doppler / the owning host's env file). Never ask for or accept a secret in chat.

2. **Never call analytics broken off a headless-browser test.** Browser SDKs
   detect automation and refuse to send: posthog-js logs
   `Refusing to render web experiment since the viewer is a likely bot` and emits
   no capture request at all, which is byte-for-byte identical to a dead funnel.
   Mask `navigator.webdriver` (init script) and launch with
   `--disable-blink-features=AutomationControlled` before judging, then confirm
   from the other side by POSTing one event to the ingest endpoint — a `200`
   proves key + endpoint independently of the page.

3. **Every number carries its layer.** Zone/edge traffic (all requests, bots
   included), RUM (real browsers, consent- and adblock-affected), product events
   (the event SDK), and app-side state (the database) measure different things.
   Label each figure with its layer and never divide one layer by another to
   derive a ratio — "zone requests vs RUM pageviews = bot share" is invalid
   because the zone also carries subdomains, APIs, and static assets.

4. **A zone is not a site.** A Cloudflare zone includes every subdomain and its
   API. Split by hostname (`clientRequestHTTPHost`) before quoting a site-level
   figure, and split error codes the same way — a single hostname can be ~100%
   broken while the zone-wide error rate looks like background noise.

5. **Weight sampled data, and never quote a figure you cannot reproduce.**
   Adaptive analytics datasets return a `sampleInterval`; multiply by it or the
   totals are undercounts. If you cannot regenerate a number from the API on
   demand, do not put it in the report — say what you measured instead.

6. **Your own automation is traffic.** CI gates, uptime checks, synthetic
   monitors, SEO crawlers, and agent browsers hit the same property you are
   auditing. Identify them by user-agent and status (`403`/`499` floods on a
   private API are usually your own harness) before reporting growth, and note
   that they also distort any conversion rate computed from raw requests.

7. **A `pending` state is a question, not a result.** When the app-side store
   shows records stuck in a pending status, do not assume a stall and do not
   assume by-design: read the writer. `pending` is often the designed resting
   state immediately after a user action, with a separate projection/sync lane
   responsible for advancing it — and that lane may be running in dry-run mode.

8. **An unindexed or de-indexed page is not a broken funnel.** Check
   `<meta name="robots">` and `robots.txt` before flagging a page's conversion as
   anomalous; a deliberately `noindex` page converting at ~zero is expected, and
   instrumentation there is wasted until the indexing decision changes.

9. **A funnel you are asked to "A/B test" may not have the traffic to test.** Do the
   power math (`n_per_arm = (1.96*sqrt(2*pbar*(1-pbar)) + 0.84*sqrt(p1*(1-p1)+p2*(1-p2)))^2 / (p2-p1)^2`)
   on the **real** in-arm denominators before promising an experiment, then say what is
   actually detectable in the time available instead of starting a test that can only end
   inconclusive. On thin traffic: pre-register **n, not a date** (read at a fixed count per
   arm), report n and the window with every number, and label the outcome directional — a
   null at this size is not evidence of no effect. If the change is wanted on first
   principles anyway, say so and prefer a 100% rollout with a pre/post read, labelled as the
   confound-prone design it is — and snapshot the pre-period baseline (count, active days,
   by-day list, synthetic ids excluded) from the clean app collection **before** the deploy
   ships; a baseline computed afterwards is worthless.

10. **Read the decision metric from the app, and assign the arm server-side.** At low volume
   the client event layer is both noisy and incompletely wired (a funnel can show opens
   arriving while the downstream conversion events go quiet for days), so a variant decision
   must rest on records the server wrote: persist the arm on the visitor's own server-side
   state, stamp it onto the records the outcome is read from, and resolve it by hashing a
   stable visitor id rather than adding a client script. In-page A/B tooling also reproduces
   the classic blind-run failures (unversioned asset cache, init-order dependency, a
   write-only key) — check the repo's own gates for what is banned before proposing one.

11. **Your CI gates are traffic in the app store too, and you usually cannot filter them.**
   Contract gates that drive a real funnel create records with a fresh synthetic id per run, so
   a drop-off histogram built off the raw store is an **upper bound, not a measurement**. Look
   for the one collection that does carry a usable identity prefix (a handoff/lead record rather
   than the thread itself — threads often store only a hashed client id), use the
   real-vs-synthetic split there to bound the rest, and label the raw figure accordingly.

## Procedure

1. **Map the layers and find the readable credentials** (rule 1). Note which
   dashboards/keys exist even when you cannot use them.
2. **Pull edge/zone traffic** for the window: daily totals, top paths, status
   codes, and the hostname split. Daily totals come from the unsampled
   aggregated dataset; per-path/per-UA detail comes from the adaptive dataset,
   which is sampled and often range-capped. Recipes and limits:
   `references/cloudflare-analytics-api.md`.
3. **Pull RUM for the real-human number.** Beacon data is unsampled only for the
   most recent 7 days and aggregated down to roughly 10% beyond that, so pull the
   recent window for a quotable figure and treat older page-level numbers as
   indicative only (per-page counts round, and low-traffic pages read as 0).
4. **Verify the product event layer end to end** — snippet present in the served
   HTML, SDK initialised with the expected token, the event fires in
   `window.__events`-style client state, AND a capture request actually leaves the
   browser (rule 2). See `references/posthog-access-and-verification.md`.
5. **Pull the app-side funnel** from the production store: threads/conversations,
   messages, leads, handoffs, purchases. Aggregate counts and statuses; never
   dump message bodies or contact fields. See
   `references/app-state-funnel-querying.md`.
6. **Attribute sources from the app, not the dashboard.** Handoff/lead packets
   often carry an observed source (referrer host, UTM) with a confidence label —
   that is more actionable than a referrer table, and AI-assistant referrers show
   up there long before they show up anywhere else.
7. **Assemble the funnel stage by stage**, naming the source and layer of each
   stage and its drop-off, and separate "could not measure" from "measured zero".
8. **Write the audit into the repo** (`docs/<topic>-audit-<date>.md`) with the
   reproduce scripts in a `work/` dir, then report the leaks ranked by leverage.
   Fix what is safe to fix in the same pass (a broken hostname, a watchdog that
   cannot alert) and say exactly what you changed.

## Pitfalls

- **Quoting a sampled total as exact.** Adaptive-group `count` is a sample; weight
  it. Cross-check a weighted total against the unsampled daily dataset before
  trusting either.
- **Assuming a dimension name.** Cloudflare's adaptive datasets differ from its
  docs and from each other (`clientRefererHost`, not `refererHost`; some datasets
  have no `sum{pageViews}`; query-string dimensions can be plan-gated). Introspect
  or fail fast rather than silently retrying.
- **A truncated or malformed token reads as a permissions problem.** A `.env`
  copy of a 40-character API token short by one character fails its request-form
  validation (`Invalid format for Authorization header`) — not a scope error. Take
  credentials from the secret manager, not from a stale copy in a repo.
- **Reporting a self-hosted API as down because of a bot-block page.** A
  Cloudflare-fronted self-hosted backend answers a script's default user agent
  with an edge error page (e.g. `error code: 1010`), which parses like an auth
  failure. Send a browser-like `User-Agent` before diagnosing.
- **Reading the orchestrator's logs for a job that runs elsewhere.** Rule the
  owning host in or out before concluding anything about a cron, a log, or a
  credential.
- **"Traffic's up" without a bot/automation split.** The growth is often a CI
  gate or monitor that was added that week; check the user-agent mix first.
- **Instrumentation that works but is unreadable** is a real finding — report the
  credential gap as its own blocker, not as a caveat under the numbers.

## References

- `references/low-traffic-experiment-design.md` — sizing an A/B on a thin funnel
  (the power formula, minimum detectable effect, pre-register-n), the metric roles
  with the app store as the decision layer, the server-side assignment contract, and
  the checklist of what a funnel-step change couples.
- `references/cloudflare-analytics-api.md` — zone vs RUM GraphQL recipes, the
  free-plan range/retention caps, `sampleInterval` weighting, dimension gotchas,
  hostname splitting, and where the analytics token actually lives.
- `references/posthog-access-and-verification.md` — the three PostHog key types
  and which one can query, proving a page really sends events, the headless
  bot-detection false negative, and the HogQL query call.
- `references/app-state-funnel-querying.md` — reading the production store
  (self-hosted Supabase behind Cloudflare) for funnel stages, aggregate-only,
  including the env-keyed state-row and the block-page User-Agent fix.
