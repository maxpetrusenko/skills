# Weekly radar tooling state — 2026-06-16

Symptom-and-recovery notes for the weekly family travel deal radar when
the browser-based fare lanes are all bot-blocked. Read this file first
when the cron returns no fares and the logs show "Oops, something went
wrong" / 0 results / captcha walls.

## Symptom checklist (any one is enough to switch lanes)

- Google Flight Deals Beta loads, intro modal dismisses, AI search
  accepts input, but the results area shows **"Sign in to your Google
  Account to access this feature"** with no deal cards rendered. The
  Search button works; the backend requires auth.
- Google Flights classic deep links
  (`/travel/flights?hl=en&q=Flights+from+...+on+...+through+...`) load
  the form with the right origin/destination/dates, but the search
  results area shows **"Loading results" → "Oops, something went
  wrong"** with `main [role="listitem"]` count = 0. The Oops message
  is not per-route — it reproduces on AUS-YYZ, JFK-FAE, and the
  Explore map alike.
- Kayak returns `/help/bots.html` ("What is a bot?").
- Skyscanner returns a captcha iframe on any deep-link.
- DuckDuckGo HTML search returns a captcha after the first request.
- SecretFlying / SecretFares return a Cloudflare "verify you are not
  a bot" interstitial.
- Reddit `.rss` returns 403 to curl; authenticated JSON also blocked.

If three or more of these fire in the same run, the Browserbase
session is being detected as proxy-flagged or bot-flagged and **no
browser-based fare lane will return data this session**.

## Root cause

Browserbase session is "Running WITHOUT residential proxies" (the
first navigation's `stealth_warning` field states this). Sites that
gate hard on residential-IP reputation (Google Travel search backend,
Kayak, Skyscanner, Reddit, Cloudflare-protected feeds) all fail in
the same way. The 2026-06-09 reference's React value-setter trick is
still mechanically correct but is now insufficient on its own —
Flight Deals Beta requires a signed-in Google account in addition.

## What to do (in order)

1. **Stop retrying Google Flights.** Two consecutive "Oops" responses
   on distinct routes is enough; further retries waste tool budget.
2. **Stop retrying Kayak / Skyscanner / SecretFlying / Reddit.** The
   blocks are session-level, not per-request. Move on.
3. **Switch primary lane** to one of:
   - **Signed-in Browserbase profile** with a Google cookie persisted
     (one-time setup). Re-enables Flight Deals Beta + Google Flights
     classic simultaneously.
   - **Paid API lane**: Duffel, Kiwi Tequila, or Skyscanner Partner,
     called via Hermes-side `curl` with a real key. No browser, no
     captcha, no residential-proxy requirement. The skill's existing
     extraction/grading patterns still apply to the resulting JSON.
   - **Email/feed digest lane**: ingest a Going / Scott's Cheap
     Flights / Thrifty Traveler email feed or RSS locally and parse
     from disk. This is the fastest path to a non-empty weekly
     report and works without any browser access.
4. **If none of the above is configured for the current run**, deliver
   a no-real-deals digest with a watchlist of routes that produced
   strong deals in the last 2-3 weekly runs (so Max can validate them
   manually on his phone). Do not invent deals from prior runs. The
   cron contract explicitly allows this: "If there are no real deals,
   still send a short weekly digest saying no obvious killers and list
   1-2 watchlist notes."

## What NOT to do

- Do not write a "Top 3" with fares that were not retrieved this run.
  The skill is explicit: "Always include a baseline/typical-price
  field when available" — when it's not available, the field is
  absent, and the deal grade cannot be computed honestly.
- Do not claim the browser lane is permanently broken. The lane is
  gated, not gone. The 2026-06-09 reference still works in a
  residential or signed-in context; treat this file as the
  proxy-blocked fallback, not a replacement.
- Do not stack 5+ Google Flights retries hoping for a transient. The
  "Oops" pattern in 2026-06-16 was stable across 6+ distinct
  deep-link variants in the same session.
- Do not switch the report shape to a verbose retrospective when the
  live data is empty. A tight no-deals digest + 4-5 watchlist priors
  is more useful to a phone-glance reader than a long apology.

## Recovery setup checklist (for the next run)

- [ ] Add a one-time Browserbase session-cookie import for a signed-in
  Google account. (Or: import Going/Scott's email credentials and
  point the radar at the inbox.)
- [ ] Provision at least one paid API key (Duffel sandbox is free;
  Kiwi Tequila has a free tier) and store in Doppler / shell env.
- [ ] Add a `cron/tooling-healthcheck.sh` step before the radar runs
  that probes Google Flights with a single cheap deep link; if it
  returns "Oops" in 10s, skip the browser lane entirely and run the
  API/email lane directly.
- [ ] When the API/email lane is wired, the `weekly-radar-cron-html-
  localhostrun-2026-06-02.md` and `weekly-radar-react-combobox-and-
  rotation-2026-06-09.md` patterns resume working unchanged — the
  mechanical delivery is fine; the gap has always been upstream data.

## Worked example: the 2026-06-16 no-deals report shape

This is the deliverable shape used when every browser lane was
blocked. Keep it tight; the user wanted a phone-glance answer, not a
debug log.

```
# Weekly Family Travel Deal Radar — 2026-06-16

No real deals this week. Every live-fare lane I tried failed before
returning a price, so there is nothing verified to put in a
buy/wait table. Reporting honestly instead of papering over the gap
with old data.

## Why no findings
- Google Flight Deals Beta: sign-in gated.
- Google Flights classic: 0 results / "Oops" on every search.
- Kayak / Skyscanner / SecretFlying: captcha or bot page.
- Thrifty Traveler: newest article April 2026 — retrospective.

## What would unblock next week
1. Sign into Google once in Browserbase; persist the cookie.
2. Or add a paid API (Duffel / Kiwi Tequila) and run from Hermes-side
   curl.
3. Or digest a Going / Scott's email feed server-side.

## Watchlist (validate manually if you don't want to wait)
- AUS ⇄ YYZ — last 2 weeks ~$267–$281 pp nonstop, 49–52% off usual.
- AUS ⇄ NAN (Fiji) — ~$799 pp, 45% off, cleanest Pacific long-haul.
- JFK ⇄ FAE (Faroe Islands) — ~$417 pp, 57% off, positioning play.
- MIA / FLL ⇄ BOG / LIM / SCL — Avianca/LATAM summer family escape.

SENT_WEEKLY_TRAVEL_RADAR — 2026-06-16, no artifact, no URL
(intentionally).
```
