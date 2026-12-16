# Streamlined Multi-Agent Fare Refresh — Bali MIA/FLL→DPS 2026-08-20 → 09-14

Field-tested 2026-08-03. Use this as the canonical "refresh fares" process for Max.

## Process (5 sources / 5 agents fan-out)

1. Dispatch 5 parallel subagents (delegate_task, batch mode):
   - **Agent 1 — Google Flights primary**: deep links
     `https://www.google.com/travel/flights?hl=en&q=Flights%20from%20MIA%20to%20DPS%20from%202026-08-20%20to%202026-09-14&curr=USD`
     (vary origin/dates). Extract cheapest 3-5 with airline/stops/duration/price. Flag "Separate tickets" itineraries.
   - **Agent 2 — Kayak/Momondo/Skyscanner comparison**: `kayak.com/flights/FLL-DPS/...`, momondo flight-search URL, skyscanner transport URL. Expect bot walls; note them, don't burn time retrying.
   - **Agent 3 — AI/alt discovery**: FlightPowers (natural-language), Google AI Flight Deals page, Hopper. Debug query syntax here.
   - **Agent 4 — Capital One Travel + Venture X**: public research ONLY (login is parent's job). Verify 5X, price-drop policy, transfer ratios.
   - **Agent 5 — OTA quality**: Trustpilot live scrape for FlightHub/Justfly/Adam Vacations/Kiwi/Trip.com/eDreams/Gotogate/MyTrip/Priceline/Expedia/CheapOair/FlightNetwork. BBB and Reddit usually blocked — Trustpilot is the reliable lane.
2. Parent verifies headline fare at booking stage (see below).
3. Consolidate into one ranked table; grade by price + provider quality + itinerary risk (separate tickets).

## Verification at booking stage (parent, not subagent)

- Open the Google Flights deep link, click the cheapest card, then the return flight, and read the "Booking options" panel — this shows REAL providers and their checkout prices (card price ≠ checkout).
- Example 2026-08-03: card showed $1,221 (Alaska+China Air outbound) but the $1,221 return was **Etihad+American with "Separate tickets"** warning (self-transfer risk). The same-alliance $1,366 itinerary was clean and its booking options were: FlightHub $1,366 / Justfly $1,366 / ScholarTrip $1,373 / Ovago $1,379 / China Airlines direct-phone $1,406.
- Google "Price insights" on the selected itinerary ("$X is low for Economy — $Y cheaper than usual") is the deal-grade signal. 2026-08-03: $1,366 was "$732 cheaper than usual" (usual range $1,800–3,100).

## FlightPowers syntax (debugged 2026-08-03)

- ✅ `"Miami to DPS August 20 to September 14"` — works (uses flex window)
- ✅ `"Miami to DPS depart Aug 20 return Aug 27"` — works (explicit dates)
- ✅ Airport code DPS required; city name "Bali" → rejected ("Bali doesn't have an airport code")
- ❌ **20-night max flex window** — `max_nights - min_nights ≤ 20 days`. The user's 25-night query FAILED because of this. Workaround: search ≤20-night window, then verify exact dates on Google Flights/airline.
- ❌ FLL as origin also triggers the 20-night error; MIA works.
- ❌ Multi-origin `(MIA and FLL)` syntax not supported.
- FlightPowers $681 result (Alaska+China Air) was single-result and used a shorter flex window — treat as suspicious/needs checkout verification.

## OTA quality tiers (Trustpilot live, 2026-08-03)

- **RECOMMEND**: Trip.com (4.4, 194K reviews, 99% reply rate, 24/7 support)
- **USE WITH CAUTION**: eDreams (subscription trap — auto-enrolled Prime), Kiwi.com (unexpected charges), JustFly (0% complaint reply), CheapOair (mixed)
- **AVOID**: FlightHub (hidden charges, 0% reply — Canadian co), Adam Vacations (no verifiable presence), MyTrip (2.9, unreachable), FlightNetwork (2.9, bait-and-switch), Gotogate (2.6, refund battles), Priceline (2.6), Expedia (1.2, catastrophically low)
- Max rule: for family trips, book Trip.com or **airline-direct**; never the AVOID tier.

## Capital One / Venture X facts (verified 2026-08-03, public pages)

- Capital One Travel booking app = `travel.capitalone.com` (SPA), **login-gated**; `capitalonetravel.com/flights` is a 404. No public fare search.
- Venture X: **5X** miles on Capital One Travel flights (confirmed on capitalone.com/credit-cards/venture-x/).
- Price-drop protection is NOT a 24-hour price match: 10-day monitoring window, travel credit **up to $50**, only when Capital One recommends that specific flight.
- Transfer partners for DPS awards: Turkish Miles&Smiles 1:1, Qatar Privilege Club 1:1, Etihad 1:1 (all viable for Bali); Emirates Skywards **2:1.5** (penalized). Transfers one-way/final.
- Log in at `https://verified.capitalone.com/auth/signin` — username `wymaxer_ks`, password secret `MY_PW_ADI` in Doppler project `api_keys` config `dev_personal`. Never echo the value.

## Pitfalls captured

- Kayak/Skyscanner/Momondo/BBB/Reddit all bot-wall in the Browserbase lane — do not burn subagent time on them; one attempt then move to Google Flights / Trustpilot.
- Google Flights "Loading results" then "Oops" = upstream block, switch lane (see travel-flight-deal-check references for recovery).
- Google Flights card prices are frequently stale vs checkout (known: $1,321 card → $1,433 checkout). Always verify at booking stage.
- One-way date-grid numbers on Google Flights are NOT round-trip totals — do not add them.
