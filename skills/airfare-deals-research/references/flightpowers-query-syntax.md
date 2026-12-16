# FlightPowers: Confirmed Query Syntax & Constraints
**Session:** MIA/FLL → DPS, Aug 20–Sep 14, 2026 | **Date:** 2026-08-03

## Working Query Patterns

```
✅ "Miami to DPS August 20 to September 14"           ← parses; flex window used (unknown nights)
✅ "Miami to DPS depart Aug 20 return Aug 27"         ← explicit roundtrip; works
✅ Airport code DPS recognized as Bali destination
✅ City names work for origin ("Miami", "FLL")
```

## Rejected Patterns

```
❌ "25 nights from Miami to DPS August 20 to September 14"  ← REJECTED
❌ "Miami to Bali August 20 to September 14"                ← REJECTED: "Bali doesn't have airport code"
❌ FLL as origin + date range > 20 nights                   ← REJECTED: same 20-night limit
```

## Hard Constraints Discovered

### 20-Night Max Flex Window
```
Error: "The difference between max_nights (25) and min_nights (1) must be less than or equal to 20 days"
```
- **Cannot be overridden via query syntax** — no workaround found
- Workaround: search Aug 20 → Sep 9 (20 nights) as proxy, then verify exact dates on OTA
- The exact 25-night query fell back to a default flex window (unknown duration) — price may not reflect 25-night trip

### Airport Code Required for Destination
- "Bali" → "Please specify the airport code for Bali (DPS)"
- Always use DPS (Denpasar) not city/region names

## Live Results Observed

### MIA → DPS (Aug 20, flex window)
- **$681** | Alaska + China Airlines | 2 stops | 32h 13m
- ⚠️ Suspicious price for a 32h 2-stop; verify before booking
- Only 1 result returned (likely due to 25-night constraint falling back to narrow window)

### MIA → DPS (Aug 20–27, 7-night sample)
- **$2,156** | Emirates | 1 stop | 28h 40m
- More realistic anchor; Emirates is a known MIA→DPS carrier

## Other Tools: Status

| Tool | URL | Status |
|------|-----|--------|
| Google AI Flight Deals | https://www.google.com/travel/flights/deals | ❌ No Bali cards; all domestic |
| Hopper | https://www.hopper.com | 🚫 Bot wall; URL params don't auto-populate |
