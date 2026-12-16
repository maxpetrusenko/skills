# Weekly radar tooling state — 2026-06-23

Update on the 2026-06-16 / 2026-06-22 tooling-blocked reports. The
lane state is **partially recovered** for this run — meaningful, but
not a full reset of the 2026-06-16 failure mode. Capture the shape
so the next run does not over- or under-react.

## What changed vs. 2026-06-22

- **2026-06-16 finding:** Google Flights classic deep links
  (`/travel/flights?hl=en&q=...`) all return "Loading results" →
  "Oops, something went wrong." with `listCount=0` from the
  proxy-flagged Browserbase session. Symptom is upstream, not
  per-route. The lane was effectively dead for the cron.
- **2026-06-22 finding:** no change from 06-16 on the Flights side;
  the 06-22 note refined the Flight Deals Beta gate shape only.
- **2026-06-23 finding (this run):** Google Flights classic
  deep links are returning **real data** for every probed route:
  AUS ⇄ YYZ, FLL ⇄ BOG/MBJ/CUN/PUJ/SDQ/LIM/SCL/EZE/UIO/NAS,
  JFK ⇄ FAE/DUB, LAX ⇄ AKL/DPS, AUS ⇄ NAN/LIS/BCN/HNL/LIR, FLL ⇄ GIG.
  All routes returned a 200 with full result lists and per-card
  "Price insights" text. AUS ⇄ BCN and AUS ⇄ HNL and JFK ⇄ DUB and
  AUS ⇄ DPS variants returned empty result blocks (no flights for
  the specific date/region pair, not a tooling block — those lanes
  just had no inventory for the searched window). The lane is
  back to functioning.

## What still might be wrong

- We did not re-test **Kayak, Skyscanner, SecretFlying, Reddit,
  DuckDuckGo** in this run. The 2026-06-16 lane failure noted that
  all of those were captcha / Cloudflare-blocked in the same
  Browserbase session where Google Travel was blocked. If the
  underlying cause was a temporary IP reputation issue, those
  secondary lanes may have recovered too. If the cause was a
  longer-term Browserbase fingerprint flag, they may still be
  blocked. **Do not assume — probe one before relying on it.**
- Google Flight Deals Beta is still sign-in gated per the
  2026-06-22 note. Not re-tested this run because the cron cannot
  satisfy the gate; treat as still dead.
- Capital One Travel / `capitalone.com/travel/` may still be
  soft-404'ing in the same Browserbase context per the 2026-06-22
  note. Not re-tested this run.

## Implications for the next radar cron

- **Treat the lane as "recovered, but probe before each run."**
  Do not bake in either "all lanes work" or "all lanes dead" as
  the default assumption. The 2026-06-16 symptom checklist still
  applies: probe one Google Flights deep link first. If it returns
  real data, the rest of the lane is probably good. If it returns
  "Oops," switch to the no-deals-digest shape per the 2026-06-16
  reference.
- The recovery lanes (signed-in Browserbase cookie, paid API,
  Going/Scott's email feed) from the 2026-06-16 reference remain
  the durable fix. The 2026-06-23 success is **not** a guarantee
  for next week.
- When the lane is working, prefer parallel `mcp_scrapling_bulk_get`
  fan-out (4-6 routes per batch) for speed. This run's flow was:
  preflight one route → confirm data → fan out 4-6 routes per
  batch → stop on first 2 Strong / Killer finds → build HTML
  artifact.

## Useful patterns surfaced this run

- **"Currently typical" is the default label.** Most probed routes
  returned "Prices are currently typical" in the Price insights
  block. That is **not a deal** — it is the baseline. Do not
  promote these into "fair" or "strong" grades. The skill already
  requires a baseline/typical price field; for these, the
  field says "typical" and the grade is "Watch" or "Meh."
- **"Currently low — $X cheaper than usual"** is the action
  signal. Compute baseline = current + (low delta), then
  calculate the % off. Example: AUS ⇄ YYZ returned "Prices are
  currently low — $204 cheaper than usual" on a $334 fare →
  baseline ~$538 → ~38% off → Strong.
- **"Currently high"** is a *do-not-buy* signal. Do not propose
  positioning plays on these; if the user has flexibility, suggest
  shifting the date window. Examples this run: FLL ⇄ MBJ Aug 15–22
  (prices high), FLL ⇄ CUN Aug 15–22, FLL ⇄ PUJ Aug 15–22.
- **The 6-day vs 7-day window can flip a deal.** JFK ⇄ FAE
  Aug 22–28 (6 days) was $431 with "currently low — $308 cheaper
  than usual" → ~41% off → Killer. The 7-day Aug 22–29 window for
  the same carrier was $711 with "currently typical." Always probe
  ±1 to ±3 days when the headline window is "typical" — the
  shorter window often surfaces the deal.
- **"Loading results" rendering with actual flight data in the
  initial 200 OK response is the healthy state.** The 2026-06-16
  failure showed "Loading results" but the result list was
  empty (`listCount=0`). When the result list is populated and
  the "Top departing flights" or "Departing flights" header has
  cards under it, the lane is working. Do not re-probe just
  because the page still says "Loading results" in the sidebar —
  read the main panel.

## What to do next

- Add the "6-day vs 7-day window probe" trick to the skill's
  default workflow as a tactical note (already partially covered
  by step 1's "+/- 1 to 3 days" — make it explicit that shorter
  windows often unlock deals when the headline window is typical).
- Keep the 2026-06-16 recovery setup checklist active. The
  recovered lane is a reprieve, not a cure.
- Next run, probe **one** Google Flights deep link first. If 200
  with results, fan out. If "Oops" / empty list, follow the
  2026-06-16 no-deals-digest shape.
