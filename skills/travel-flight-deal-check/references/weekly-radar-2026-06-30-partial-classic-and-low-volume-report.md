# Weekly radar note — 2026-06-30: partial Google Flights classic, low-volume digest

## Context

Scheduled weekly family travel radar for Max, default party of 3 (2 adults + Theo), economy, home-ish origins AUS and South Florida plus positioning hubs.

## Durable workflow lessons

- If Google Flights classic is partially healthy, keep probing, but only promote routes with explicit Google price-insight support (`currently low` + dollar delta) or unusually strong route rarity. Do not inflate a digest with `currently typical` fares.
- When there are only 2–3 real findings, skip the mobile HTML/tunnel artifact even if the generic cron template says to create one “if enough findings.” A terse final digest is the right output; the artifact is justified only when a comparison table materially reduces cognitive load.
- Treat Google’s `currently low — $X cheaper than usual` as the clean baseline. Compute: `typical = current + delta`; `% off = delta / typical`.
- Keep `currently typical` results in a short watchlist only when useful for contrast; never grade them Fair/Strong just because the raw fare looks cheap.
- Partial failures (`Oops`, empty content, no result list) appeared alongside valid results in the same batch. Do not declare the whole lane dead unless the cron preflight and multiple distinct routes all fail with the known empty/Oops pattern.

## Verified notable findings from this run

### Easy from home

- **AUS ⇄ YYZ, Aug 14–21, 2026**: $847 family total (~$282 pp), Air Canada + United, 1 stop ~7h35m. Google: `currently low — $698 cheaper than usual`. Baseline $1,545; 45.2% off; Killer. Bag fees may apply.
- **AUS ⇄ YUL, Aug 14–21, 2026**: $1,113 family total (~$371 pp), Air Canada Rouge nonstop ~3h58m. Google: `currently low — $354 cheaper than usual`. Baseline $1,467; 24.1% off; Fair/almost Strong due to nonstop family-friendly itinerary. Bag fees may apply.

### Worth positioning

- **JFK ⇄ FAE, Aug 22–28, 2026**: $1,279 family total (~$426 pp), Icelandair via KEF, 1 stop ~9h15m. Google: `currently low — $1,010 cheaper than usual`. Baseline $2,289; 44.1% off; Killer/rare route. Positioning cost/hassle from AUS/FLL must be treated separately.

## Watchlist / rejected examples

- **AUS ⇄ DEN, Aug 8–15**: Google `currently low`, but $246 family total was Frontier with no carry-ons/check bags and early timing. Keep as watchlist/no-bags-adult fare, not a clean family recommendation.
- **FLL ⇄ YYZ, Aug 14–21**: $690 family nonstop, but Google `currently typical`; watch only.
- **AUS ⇄ HNL, Sep 5–12**: Google `currently high`; do not promote.
- **LAX ⇄ NAN, Nov 7–14**: $3,495 family nonstop Fiji, but Google `currently typical`; not worth positioning unless Fiji is the actual target.

## Reporting pattern used

Final response grouped into:

1. Easy from home / realistic for family
2. Worth positioning
3. Watchlist / not deals
4. Card/points move
5. Airspace/risk

No `send_message` was used because the cron delivery contract said final response is auto-delivered. No HTML was created because the finding count was too low.
