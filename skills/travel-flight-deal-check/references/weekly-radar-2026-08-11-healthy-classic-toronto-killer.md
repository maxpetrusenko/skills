# Weekly radar note — 2026-08-11: healthy classic lane, partial empties, Toronto Killer

## Lane status

- Preflight healthy: AUS ⇄ YYZ Sep 18–25 returned 9 results with real cards + price insight (`currently low — $191 cheaper than usual`).
- `mcp_scrapling_bulk_get` (plain GET, `extraction_type=text`) still works for Google Flights classic deep links — no need for playwright fetch per route. Preflight with one fetch, then fan out via bulk_get 6 URLs per batch.
- Google Flight Deals bare page (`/travel/flights/deals`) rendered only the AI-beta hero ("Try AI-powered Flight Deals Beta") — no default cards this run. Classic deep links are the lane.
- Partial empties (200 but "Search results" with no cards) on: AUS⇄CUN, AUS⇄LAS, AUS⇄DEN, AUS⇄SFO, AUS⇄LHR, AUS⇄MSY, AUS⇄MCO (Sep 16–25), and first AUS⇄SEA probe. Same URL on retry/next batch often worked (SEA did). Do not declare lane dead on isolated empties; retry once in a later batch, then move on.

## Verified notable findings (family of 3, economy)

### Easy from home

- **AUS ⇄ YYZ, Sep 18–25**: $285 pp / $855 family, Porter nonstop 4:25p–8:50p (3h25m). Google: `currently low — $191 cheaper than usual`. Baseline $476; 40.1% off; **Killer**. Carry-on included; checked bags extra (~$60–80 RT pp at Porter).
- **AUS ⇄ YUL, Sep 18–25**: $487 pp / $1,461 family, 1 stop (Delta DTW ~10h / AC YYZ ~6h / Delta ATL ~5h45m). Google: `currently low — $89 cheaper than usual`. Baseline $576; 15.5% off; **Fair**.
- **FLL ⇄ SJU and MIA ⇄ SJU, Sep 18–25**: `currently low` (no dollar delta rendered in text extraction). Frontier nonstop $110 pp (personal-item only), JetBlue nonstop $288 pp (carry-on incl), AA nonstop $384 pp. No-passport beach trip; bag-adjusted family ~$650–900 on Frontier.
- **AUS ⇄ MCO, Sep 18–25**: Google `typical` but date hint `Travel Sep 16–25 for $99` (Frontier nonstop $133 pp Sep 18–25; Delta nonstop $297 pp). Treat as cheap ULCC, not a low-signal deal.

### Positioning / watch

- **JFK ⇄ KEF, Sep 17–25**: $439 pp Delta via MSP but 19h50m with 10.5h layover; Icelandair nonstop $679–699. Headline window Sep 18 flagged `high`. Not worth positioning from AUS (~$430 pp AUS→JFK each way on top).
- **JFK ⇄ FAE, Sep 18–25**: $614 pp, `typical` — was Killer ($431) on 2026-06-23; faded.
- Watch only: AUS⇄SEA Sep 17–25 $169 Frontier via LAS (12h38m, ULCC), FLL⇄YYZ $242 WestJet nonstop (`typical`), AUS⇄HNL/OGG ~$480 (`typical`), MIA⇄MAD $867 nonstop (`typical`).

## Artifact + delivery

- Mobile-first HTML created at `~/.hermes/tmp-hosts/travel-radar-2026-08-11/index.html`, served on 127.0.0.1:8947, localhost.run tunnel `https://c2107820b53dc3.lhr.life/index.html` — 200 verified, no interstitial, content needles OK.
- State persisted with 48h TTL; cleanup cron job `tmp-hosts-cleanup-radar-2026-08-11` (28e92f31bc91) scheduled 2026-08-13 10:00 EDT.
- Cron delivery contract: no `send_message`; digest goes in final response.

## Bottom line for Max

Toronto is the buy this week ($855 family, nonstop, 40% off). San Juan if warm no-passport beach trip wanted (JetBlue for sanity). Everything else: wait.
