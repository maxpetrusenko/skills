---
name: precious-metals-selling
description: Use for selling physical bullion and checking spot prices.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [precious-metals, silver, gold, bullion, spot-price, coins]
    related_skills: [stock-analysis]
---

# Precious Metals: Spot Checks and Selling

## When to Use

- Max asks "where to sell american eagle near me / best price" or anything about selling physical gold/silver (eagles, bars, coins, junk silver)
- Checking live silver/gold spot before buying or selling bullion
- Comparing online buyback vs local coin shops vs peer-to-peer

## Live spot price (free, no API key)

Yahoo chart API works with a Mozilla UA header (verified 2026-08-06). Other free endpoints (goldprice.org, metals.live) were blocked/unavailable from Max's IP that day — re-probe before relying on them.

```bash
curl -s -A "Mozilla/5.0" "https://query1.finance.yahoo.com/v8/finance/chart/SI=F?range=1d&interval=1d" | python3 -c "import sys,json; m=json.load(sys.stdin)['chart']['result'][0]['meta']; print('silver', m['regularMarketPrice'], '52wHi', m.get('fiftyTwoWeekHigh'), '52wLo', m.get('fiftyTwoWeekLow'))"
```

- `SI=F` = COMEX silver futures (front month ≈ spot); `GC=F` = gold futures.
- Cross-check with a second source: the nav ticker on APMEX or JM Bullion buyback pages (e.g. "Silver $62.28") via web-extract.

## Premium check before advising

Check the retail premium first: findbullionprices.com product pages show random-year ASE at melt+%. When premium ≈ 0 (Aug 2026: ASE ~0.03% over spot), "best price" = whoever pays closest to spot — dealer brand affinity for eagles barely matters.

## Sell-channel ranking (best price → worst)

1. **Online dealer buyback** — APMEX, JM Bullion, SD Bullion, Money Metals, Bullion Exchanges. ~spot to spot-$1 for common-date BU eagles; free insured shipping label; ACH in days; ~$500 minimum (~8 oz). Quotes are phone/login-gated — get 2-3 and use the best as the local negotiation baseline. Do this FIRST even if selling local.
2. **Local coin shops** — cash same day; expect spot -$1.50 to -$3, negotiable. Get 2-3 quotes and cite your online quote to push toward spot. Call ahead for hours.
3. **Peer-to-peer** — r/PMSforsale, local PM Facebook groups. ~spot to spot+$2; max dollars but shipping/meetup risk; use the sub's feedback/middleman or a police-station meetup for cash.
4. **Pawn shops / "we buy gold" kiosks** — 70-85% of spot, avoid.

## Rules of the road

- Bullion coins are "collectibles" for tax: gains up to 28% federal (Schedule D). Keep purchase receipts for cost basis.
- Cash sales of $10k+ trigger Form 8300 (dealer records identity) — normal; warn the user it's coming on big sales.
- Verify dealer listings (address/hours/phone) before sending Max — only cite listings updated within ~6 months (Yelp/MapQuest/JM local directory).
- Flag volatility: silver's 52-week range can be enormous (e.g. $37-$121 in 2025-26). Selling into a pullback vs holding is the user's call — present the range, don't decide for them.
- Distinguish silver vs gold eagles: if unclear, cover both with one branch line rather than a clarifying round-trip.

## Local dealer shortlist (FLL, near 33315)

See `references/fort-lauderdale-dealers.md`. Re-verify before sending Max there.

## References

- `references/fort-lauderdale-dealers.md` — FLL-area coin shops with addresses/phones/hours and verification dates.
