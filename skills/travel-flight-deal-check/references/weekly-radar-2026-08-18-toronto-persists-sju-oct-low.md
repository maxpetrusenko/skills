# Weekly radar note — 2026-08-18: classic lane healthy, Toronto persists into Oct, SJU Oct low, MIA→Europe partial empties

## Lane status

- Preflight healthy: AUS ⇄ YYZ Sep 18–25 returned real cards + `currently low — $129 cheaper than usual` (Porter nonstop $323; cheapest $301 1-stop).
- `mcp_scrapling_bulk_get` plain GET (extraction_type=text) still the working lane. 4 batches × 6 URLs all returned 200.
- Partial empties (200, form rendered, no cards): MIA→CDG (2 attempts), MIA→LIS, JFK→MAD, FLL→SJU Dec 19–26. Pattern this run: **MIA→Europe non-MAD routes and the Christmas window came back empty** while MIA→MAD worked. Do not treat as lane-dead; log and move on.
- Google Flight Deals bare page not probed this run; classic deep links carried the scan.

## Verified notable findings (family of 3, economy)

### Easy from home

- **AUS ⇄ YYZ, Oct 9–16**: Porter nonstop 4:25p–8:50p (3h25m) $313 pp / ~$939 family. Google: `currently low — $178 cheaper than usual`. Baseline $491; 36.3% off; **Strong** (was Killer $285/40% on 2026-08-11 — deal persists into October, slightly softer). Same route Sep 25–Oct 2: Porter $308, `low — $134` (30% off).
- **FLL ⇄ SJU, Oct 9–16**: Frontier nonstop $129 pp (personal-item only), JetBlue nonstop $262 pp (carry-on incl, 6:25a dep), Southwest nonstop $285 pp (5:25p dep). Google: `prices currently low` (no dollar delta rendered); cheap-to-book window until Sep 25. Estimated baseline ~$300 pp from Sep 25–Oct 2 window ($277–321 typical). JetBlue family ~$786; bag-adjusted ~$960 with 1 checked each. **Fair**, no-passport beach trip.

### Watch / Meh

- **AUS ⇄ MCO, Sep 25–Oct 2**: Delta nonstop $277 pp (typical, family $831); Frontier nonstop $188 pp ULCC (bags/seat fees erase savings). Cheap-to-book window now–Sep 11.
- **FLL ⇄ YYZ, Sep 25–Oct 2**: Air Canada Rouge nonstop $244 pp but 10:35p dep (bad with Theo) + no carry-on incl; Delta 1-stop $269. Typical.
- **JFK ⇄ KEF, Sep 25–Oct 2**: Icelandair nonstop $551 typical (weaker than 2026-08-11's $439 via MSP). Positioning not worth it from FLL/AUS.
- **JFK ⇄ FAE**: $696–721 with 26h+ layover, typical. Skip.
- **LAX ⇄ HNL, Sep 25–Oct 2**: `prices currently high` ($405–430 nonstop). Do not propose.

## Artifact + delivery

- Low-volume week (2 real findings + watchlist): per 2026-06-30 rule, **skipped HTML/tunnel artifact**; digest delivered in cron final response only.
- Cron delivery contract honored: no `send_message`; digest in final response.
