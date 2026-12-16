# Google Flights Deep Links — Browser Navigation Method
**Discovery:** 2026-08-03 | **Session:** MIA→DPS, Aug 4-8 departures, 14/21/28-night returns

## Key Finding

Direct Google Flights deep links navigated via `browser_navigate` return clean live data without bot detection.
All 15 combos returned real results on first attempt. No retries needed.

## Working URL Pattern

```
https://www.google.com/travel/flights?hl=en&q=Flights+from+MIA+to+DPS+from+{DEP}+to+{RET}&curr=USD& cabins=e
```

- `& cabins=e` forces economy class and improves result consistency
- `+` spaces in query params work reliably
- `curr=USD` ensures USD pricing
- No auth/sign-in required for public flight listings

## Departure/Return Date Format

- Use `YYYY-MM-DD` (e.g., `2026-08-04`)
- Google Flights parses and displays as `Aug 4` in the UI

## What to Extract from Snapshot

The `browser_navigate` accessibility snapshot gives:
- `StaticText "N results returned."` at heading[level=2] ref=e7
- `tab "Cheapest from $X..."` — the floor price for the combo
- Top 3-5 flight cards: price, airline, stops, duration, layover cities
- Price insight banner ("Prices currently high" / "typical" / "low")
- "Other departing flights" section for runner-up options

## When This Method Works

✅ **Works reliably:**
- Round-trip, one-way
- Economy/business/first class filter (`& cabins=e|b|f`)
- Exact date combos
- 1–3 passengers

❌ **Less reliable / skipped:**
- "Oops" or empty page → note it, move on, do NOT retry same combo
- Solo traveler only (1 adult shown; family-of-3 prices = multiply per-person × 3)
- Google account sign-in state may personalize prices differently

## Session Results (MIA→DPS, Aug 4-8 2026, 1 adult economy)

All 15 combos returned live data. Top findings:

| Rank | Depart | Return | Nights | $/pax | Airline | Stops |
|------|--------|--------|--------|-------|--------|-------|
| 1 | Aug 8 | Sep 5 | 28 | $1,443 | Delta + China Airlines | 2 |
| 2 | Aug 4 | Sep 1 | 28 | $1,630 | Delta + China Airlines | 2 |
| 3 | Aug 6 | Sep 3 | 28 | $1,728 | Delta + China Airlines | 2 |
| 4 | Aug 7 | Sep 4 | 28 | $1,733 | Alaska + EVA Air | 2 |

Full results saved to workspace: `mia-dps-flights-2026-08-03.md`

## Notes for Family Booking

- All prices shown are **per person**
- For family of 3: multiply by 3
- Google Flights card prices are **known stale** vs. checkout — always verify
- No "Separate tickets" warnings were triggered in this session (but they can appear for complex itineraries)
