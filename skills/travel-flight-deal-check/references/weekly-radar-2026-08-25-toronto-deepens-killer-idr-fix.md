# Weekly radar note — 2026-08-25: Toronto deepens to Killer (Nov), classic lane healthy; IDR currency fix found

## Lane status

- Preflight healthy: AUS ⇄ YYZ returned real cards + `currently low` insight.
- **NEW PITFALL / FIX (important):** Google Flights now renders prices in **IDR** by default because the session location resolves to Indonesia (Max lives in Bali). Prices came back as `IDR 5,746,324`, and the page footer even warns "Displayed currencies may differ." **Fix: append `&gl=us` to the Google Flights deep link** (`.../travel/flights?hl=en&gl=us&q=...`) to force USD. `&cur=USD` alone does nothing; `&gl=us` is the working param. Do this for every deep link in a radar run or you will either get IDR floats or wrong baselines.
- Extraction approach that works and stays compact: use the locally installed `scrapling`/`curl_cffi` to fetch Google Flights deep links with Chrome TLS impersonation + Google referer (replicates the scrapling MCP `bulk_get` lane), then parse the server-rendered `aria-label` flight descriptors. Prices are embedded as `aria-label="From 325 US dollars round trip total. 1 stop flight with United. Leaves <origin> at <time> on <date> and arrives at <dest> at <time> on <date>. <duration>"`. Driver saved at `~/.hermes/tmp-hosts/travel_radar_driver.py` + `travel-radar-run.py` (batch runner). The MCP `bulk_get` output spills to disk at ~97KB/6 routes; the local driver returns a compact JSON summary instead. Caveat: the MCP `bulk_get` apparently runs a full browser render (JS) — plain `curl_cffi` returns the rendered HTML too (2MB) but only because Google server-renders the initial results; the price INSIGHT and per-flight aria-labels are both present in the raw HTML, so no JS needed for this lane.
- Partial empties this run: none (all 22 probed routes returned 200 + insight). No `high`-router issues beyond normal.

## Verified findings (family of 3, economy, per-person USD)

### Easy from home

- **AUS ⇄ YYZ, Nov 6–13 — KILLER (best this week).** $267 pp Air Canada nonstop 12:05p–4:28p (3h23m); Porter $321 nonstop 5:40p–9:55p. Google: `currently low — $241 cheaper than usual`. Baseline $508; **47.4% off**. Family ≈ $801 (before bags). Carry-on flag showed "0 carry-on bags included" on the $267 fare — verify AC Basic carry-on/checked policy at checkout.
- **AUS ⇄ YYZ, Oct 16–23 — KILLER.** $275 pp Air Canada nonstop 11:40a–4:05p (3h25m); Porter $291 nonstop 4:30p–8:55p (better family time). `low — $214 cheaper than usual`. Baseline $489; **43.8% off**. Family ≈ $825.
- **AUS ⇄ YYZ, Oct 9–16 — STRONG (fallback window).** $325 United 1-stop / $340 Porter nonstop 4:30p–8:55p (3h25m). `low — $164 cheaper than usual`. Baseline ~$489; ~33.5% off.
- **FLL ⇄ SJU, Oct 16–23 — FAIR warm no-passport backup.** `low` (no $ delta rendered). JetBlue nonstop $278 pp (6:25a / 12:45p / 7:35p, carry-on + personal item free on every JetBlue fare); Southwest nonstop $260; Frontier nonstop $138 pp but **personal-item only** — fake saving once checked bags + seats added. JetBlue family ≈ $834 base.

### Watch / Meh (baseline, NOT deals — do not promote per skill rule)

- AUS ⇄ SEA: Southwest nonstop $337 (`typical`). AUS ⇄ SFO: United nonstop $269 (`typical`). LAX ⇄ HNL: $326 nonstop (`typical`, improved from last week's `high` — still not worth positioning from home). FLL ⇄ TPA: $88 Breeze nonstop (`typical`; intra-FL hop, not a family trip).

### Do not propose (all `high`)

- JFK ⇄ MAD ($673, 35h layover; AA nonstop $686), JFK ⇄ LIS ($746), JFK ⇄ CDG ($730 Condor 1-stop / AF nonstop $779), MIA ⇄ CDG ($957 RAM / AF nonstop $1072), FLL ⇄ BOS ($324 Frontier 1-stop / JetBlue nonstop $387), FLL ⇄ PUJ (JetBlue nonstop $487), FLL ⇄ CUN Nov ($428, `high`), JFK ⇄ FAE ($996/33h55m, faded hard from the June $431 Killer).

## Card/points

None actionable. Toronto is cheap cash — buy cash (or Capital One Travel portal for 5X if the exact AC fare/family is portal-priced the same, within 24h price-match). No transfer worth it: AC Aeroplan isn't a strong 1:1 Capital One partner for a $267 fare; JetBlue 5:3 transfer is a non-starter here. Do not open an airline card for one fare.

## Artifact + delivery

- Low-volume week (2 real deal sources: Toronto across 3 windows + FLL⇄SJU warm backup): per 2026-06-30 rule, **skipped HTML/tunnel artifact**, digest delivered in cron final response.
- Cron delivery contract honored: no `send_message`; digest in final response.

## Bottom line for Max

Toronto is the buy and it's only getting better — the deepest it's been in weeks. Book now: Nov 6–13 is cheapest ($267 AC nonstop, ~47% off), Oct 16–23 is the next best ($275, ~44%). San Juan (JetBlue $278) if you want a no-passport warm trip. Everything else this week is normal-priced or expensive — wait.
