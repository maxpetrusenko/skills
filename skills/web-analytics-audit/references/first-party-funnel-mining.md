# First-party funnel mining

Analytics carries the top of the funnel. The app's own store carries the stages that decide whether the
site makes money: leads, handoffs, enrollments, bookings.

## Reading the store read-only

- Find the state blob or lead table from the app's env (`*_STATE_TABLE`, `*_SUPABASE_URL`, a local
  `data/*.json` mirror). The local file is usually a dev mirror — read the production row.
- Self-hosted Supabase behind Cloudflare answers `error code: 1010` to a default Python/urllib user agent.
  Send a browser-like `User-Agent` header on the REST call and the same request succeeds.
- A state-blob table commonly holds one row per environment (`development`, `production`, sometimes more).
  List the ids first, then read the row the ask is about — the first row returned is often the dev mirror.
- Summarise counts by collection and by date before reading any content. For PII-bearing stores
  (conversations, contacts) report aggregates only and never dump message bodies.

## Filter synthetic records before counting

CI and eval runs write real rows. They carry tell-tale visitor/lead id prefixes (a golden-path gate
creating a handoff per run, an agent harness id). Enumerate the prefixes you see, exclude them, and state
how many you excluded — an unfiltered count inflates the funnel by a large multiple on an actively tested
property.

A spike confined to one day is usually an import/backfill endpoint rather than organic demand; look for an
import route in the app before celebrating the jump.

## Diagnosing a lane that rests at `pending`

A record at `handoff_pending` / `projectionStatus: pending` / `queued` is often working as designed: the
user-facing step writes an idempotent packet and a downstream worker is supposed to project it. From the
record alone, a stalled lane and a healthy one look identical. Check, in order:

1. **Is the worker running in dry-run?** Schedulers set dry-run via env prefixes; grep the crontab for
   them. A dry-run lane writes nothing and its log returns a per-record `{"status":"disabled"}` — which
   reads exactly like a stalled queue from the outside.
2. **Has the worker ever run?** Log file freshness, not just its presence.
3. **How many real users does the stuck count represent?** Count stuck records excluding test rows, then
   translate into the user's currency (warm leads, lost bookings) rather than rows.

The fix order that follows: enable the advancing lane, then add an age-based alert for records still
pending past the lane's SLA — recovery beats acquisition when consented leads are sitting unprojected.

## Attribution you can read without any analytics key

Group per-row `referrer` / `utm_source` / `observedSource` across leads or handoffs to get a source share.
Check the row's own confidence field where one exists: referrer-less internal navigation lands in a
low-confidence bucket that is not a channel, and assistant referrals show up as a high-confidence bucket
with no referrer header at all. Pair the share with a real-browser pageview count so it is per-session,
not per-request.

## Answer shape for a funnel audit

```text
Readable:      <each number + its source>
NOT readable:  <blocker + the exact credential that unblocks it>
Traffic:       <real-browser vs raw total, bot share>
Funnel:        <stage counts, test rows excluded, stuck stages and what they trap>
Fixes, ranked: disabled lanes and broken handoffs first, then growth tactics
```

Write the audit into the project's `docs/` and point the project runbook at it; keep the pullers as small
labelled scripts so the next session re-runs them instead of re-deriving the queries.
