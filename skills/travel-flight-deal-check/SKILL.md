---
name: travel-flight-deal-check
description: Check whether a found flight is a good deal, including +/- date search, baggage-adjusted prices, nearby airports, credit-card/points sanity, and final buy/wait recommendation.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [travel, flights, airfare, baggage, credit-cards]
---

# Travel Flight Deal Check

## Trigger

Use when Max asks if a flight fare is good, whether to buy/wait, how baggage changes the price, whether nearby dates/airports are better, or whether a credit card/points play makes sense.

## Current research reference

See `references/bali-aug2026-multiagent-fanout.md` for the streamlined 5-agent/5-source fare-refresh process (2026-08-03 field test): subagent fan-out lanes, booking-stage verification, FlightPowers query syntax + 20-night limit, OTA quality tiers, Venture X facts, and the Bali MIA/FLL→DPS results.

See `references/flight-deal-tools-2026-07-06.md` for the latest checked tool stack, Google Flight Deals default-card recovery nuance, 2026 airline bag-fee updates, Venture X partner-ratio notes, and Axel authorization reminder.

See `references/flight-deal-tools-2026-08-24.md` for the verified April-2026 six-carrier checked-bag fee wave (Iran-war fuel spike): JetBlue/AA/Delta/United/Southwest current bag fees with peak/off-peak dynamic and late-payment penalties, Google Flight Deals 200+ country expansion + exclude-basic-economy option, and the Capital One/Venture X no-change confirmation.

See `references/flight-deal-tools-2026-09-07.md` for the 2026-09-07 update: Capital One Travel price-drop protection is a **10-day / $50-max travel credit** (only when Capital One Travel recommends the buy); **AwardHacker shut down 2026-03-30** (PointsYeah free tier is the closest replacement); Axel fires only on price drops (no cancellation/delay/IRO monitoring) — sourcing for each.

See `references/flight-deal-tools-2026-09-14.md` for the 2026-09-14 update: **Spirit Airlines ceased operations 2026-05-02** (the ULCC lane is Frontier-only; treat any lingering Spirit result as a stale/phantom listing); **Axel's $35/yr plan is retired** (free to use, membership $15 first month then $10/month, first repricing free); Capital One Travel price prediction is **Hopper-powered**, with purchasable cancel-for-any-reason (3h before departure) and flight-disruption-assistance (“not travel insurance”) services; a **live 30% Capital One → Japan Airlines transfer bonus runs through 2026-09-30**; Venture X **lounge guest fees since 2026-02-01** ($45/adult, $25/child 2-17, $75K calendar-year spend for free guests, authorized users no longer comped); Google **AI Mode** now carries Flights price alerts and points/miles cost display (2026-08-27); Southwest bag-fee date correction to 2026-04-09; JetBlue bag numbers re-verified correct.

See `references/flight-deal-tools-2026-05-18.md` for the prior checked tool stack, Reddit/X/community signal, Venture X points notes, and weekly update watchlist.

See `references/middle-east-airspace-and-family-routing-2026-05-18.md` for the AUS-DPS case study: Qatar/Doha limited-corridor risk, Dubai vs Doha distinction, and Pacific/Alaska/EVA alternatives for family travel when war/airspace risk matters.

See `references/capital-one-points-award-travel-2026-05-18.md` for the current Venture X / Capital One points workflow, including Reddit/X/YouTube signal, JetBlue 5:3 transfer gotcha, Qantas bonus note, and domestic-economy cash-vs-points rules.

See `references/business-class-upgrade-strategy-2026-05-18.md` for buy-economy-then-upgrade pitfalls, actual JetBlue FLL-AUS no-business finding, AUS-DPS business cash options, and the preferred full-business-award search workflow.

See `references/polar-antarctica-arctic-monitoring-2026-05-18.md` for North/South Pole, Antarctica, Svalbard, Greenland, gateway-fare, and expedition-promo monitoring rules.

See `references/weekly-radar-cron-html-localhostrun-2026-06-02.md` for a successful weekly cron pattern using Google Flight Deals DOM extraction, family-of-3 scoring, mobile HTML output, localhost.run verification, and cron-final-response delivery.

See `references/weekly-radar-react-combobox-and-rotation-2026-06-09.md` for the React-controlled origin-combobox quirk (use the `HTMLInputElement.prototype` value-setter via `browser_console` when `browser_type` doesn't fire `onChange`), the 2026-06-09 card/HTML pattern, and a reproducible localhost.run verification snippet.

See `references/weekly-radar-2026-06-16-tooling-blocked.md` for the 2026-06-16 finding that **Google Flight Deals Beta is now sign-in gated** and that **Google Flights classic deep links return 0 results from Browserbase sessions running without residential proxies** (Kayak/Skyscanner/SecretFlying/Reddit are all captchaed in the same lane). The React-combobox rotation trick is still valid for the form, but is no longer enough on its own to surface cards. Read this file first when the radar hits the no-deals / "Oops something went wrong" wall, and follow its setup-recovery section.

See `references/weekly-radar-2026-06-22-flight-deals-beta-gate-shape.md` for a 2026-06-22 refinement of the Beta failure mode: the empty-query state now shows a "0 deals from <origin> for a trip in the next 6 months" placeholder with suggestion chips instead of the sign-in gate, and the gate only collapses the cards once a real query is fired (suggestion chip click or typed search). The gate is still there; the cron preflight should click through before declaring the lane healthy.

See `references/weekly-radar-2026-06-23-google-flights-classic-recovered.md` for a 2026-06-23 confirmation that **Google Flights classic deep links are returning real data again** after the 2026-06-16 lane failure. The lane is "recovered, not cured" — probe one route at the start of each run, do not assume the recovery persists. Also captures the "currently typical / currently low / currently high" Price-insights labeling pattern, the 6-day vs 7-day window flip trick, and the "Loading results" sidebar label is not a failure signal when the main panel has cards.

See `references/weekly-radar-2026-06-30-partial-classic-and-low-volume-report.md` for a 2026-06-30 cron run where Google Flights classic was partially healthy: some routes returned valid cards and price insights while others returned empty/Oops states. It captures the rule to keep the lane alive when some routes work, promote only explicit `currently low — $X cheaper than usual` findings, and skip HTML/tunnel output when there are only 2–3 real findings.

## Default workflow

0. If the user asks about AI tools, Reddit/X signal, points, or ongoing travel optimization, use the current stack:
   - Primary cash fare search: Google Flights classic + Date grid/Price graph/Bags filter + Google Flight Deals Beta for flexible natural-language discovery. Current nuance: official AI/custom Flight Deals queries are still signed-in-only, but the bare/default Flight Deals page can expose unauthenticated default-origin cards via Scrapling/browser extraction; preflight both the bare page and one real query/chip before declaring the lane healthy. Flight Deals is now live in 200+ countries; a newer option can exclude basic-economy fares from U.S./Canada results, which helps bag-adjusted comparisons (basic economy elsewhere often charges for carry-on/checked bags) — as of 2026 it is an official permanent feature: switch the cabin selector from “Economy (includes basic)” to “Economy (exclude basic)”; since 2026-08-27 Google AI Mode in Search also carries Google Flights price alerts and points/miles cost for flights and hotels (official blog) — use AI Mode as discovery only and verify cash fares in classic Flights and award space with the loyalty program.
   - Secondary comparison: Capital One Travel, Skyscanner, Kayak/Momondo, Hopper predictions, Going/Scott’s Cheap Flights-style deal feeds.
   - Award/points: PointsYeah, Points Path, Seats.aero, point.me, Rooms.aero/AwardWallet for hotels, Roame/AwardTool/AwardFares, then verify directly with the loyalty program before transfer.
   - AI/repricing agents: Axel/helloaxel is a post-booking price-drop/rebooking/refund agent, not a replacement for Google Flights/direct-airline verification. Treat as optional monitoring after risk review.
   - Community signal: Reddit/search/Nitter/X snippets are weak signal, not fact; use them to discover tactics/tools, then verify against official/product pages.

1. Parse the trip:
   - origin/destination airports and nearby airport region;
   - one-way/round-trip/open-jaw;
   - exact travel date plus +/- 1 to 3 days;
   - passenger count, child passengers, cabin, required bags, seat needs, arrival-time constraints;
   - if Max asks generally without specifying passengers, default discovery to family travel for 3 people: Max, his wife, and Theo. For award/premium-cabin searches, require 3 bookable seats unless Max explicitly says solo/2-person trip.
2. Open the provided booking/search URL first, if any. Record:
   - airline, flight number if visible, departure/arrival time, duration, stops;
   - base total price for all passengers;
   - whether price includes required taxes/fees;
   - fare family restrictions: basic economy, changes, seat selection, boarding;
   - included carry-on and checked bags.
2.5. If the route touches a war/disruption-sensitive region, perform an explicit airspace/operations check before recommending:
   - identify actual connection airports and airspace exposure; do not conflate nearby hubs (e.g. Dubai/DXB is not Doha/DOH);
   - check official airline travel alerts first, then official airport/authority notices where available;
   - label whether flights are normal, expanding/recovering, limited-corridor, waiver-eligible, or schedule-subject-to-regulatory/airspace conditions;
   - for family travel with Theo, prefer a geographically safer route when the price premium is modest, even if the pure cheapest route technically meets price/duration;
   - keep a non-Middle-East/Pacific alternative in the comparison when Gulf routing is disrupted (e.g. Alaska/EVA via SEA/TPE, Southwest/EVA via LAX/TPE, China Airlines via TPE, Philippine Airlines via MNL, Singapore via SIN).
3. Use Google Flights live UI as primary source:
   - set the actual passenger count, including child if relevant;
   - use date grid/price graph for +/- dates;
   - search nearby airports when reasonable (e.g. Miami region can include FLL/MIA/PBI, but label airport changes clearly);
   - use the Bags filter for 1 and 2 checked bags so comparisons are baggage-adjusted;
   - extract top flights and cheapest flights with times, stops, airline, airports, and total price.
4. Adjust economics:
   - compare base fare, 1 checked bag total, and 2 checked bags total;
   - for 2026 domestic/family scans, do not use old bag-fee heuristics. The April 2026 Iran-war fuel spike triggered a checked-bag fee wave across six major U.S. carriers (American, Delta, United, JetBlue, Southwest, Alaska). Current spot-checks (verify at checkout/airline bag calculator for route/date/fare/status/card): Southwest U.S. mainland tickets ticketed or voluntarily changed on/after 2026-04-09 (Basic/Choice/Choice Preferred — official Southwest newsroom “Checked Bag Fee Update Effective April 9”; the 2026-04-18 date that used to be in this skill was wrong) $45 first / $55 second, with Choice Extra, A-List, A-List Preferred, and Rapid Rewards cardmember exceptions; AA common domestic/nearby-region $50 first ($45 online) / $60 second ($55 online), Basic Economy +$5 (domestic Basic $55/$65 at airport, $50/$60 prepaid); Delta common U.S./Canada/Caribbean/Mexico $45 first / $55 second / $200 third; United U.S./Mexico/Canada/LatAm $45 first / $55 second (co-brand card, elite, premium-cabin, and military get a free first bag; paying at the airport adds ~$10, so prepay online); JetBlue — carry-on + one personal item are free on every fare incl. Blue Basic, but checked bags are now dynamic (current official spot-check: $45 1st / $59 2nd off-peak, $49 1st / $69 2nd peak when prepaid online, 3rd bag $200, plus a $10 penalty if added within 24h of departure or at the airport; JetBlue Plus card = 1st check bag free for cardmember + up to 3 companions, Mint/Mint Flex checked bags included); Frontier is personal-item-only until proven otherwise. **Spirit Airlines ceased all operations on 2026-05-02** — the ULCC lane is Frontier-only; never quote a Spirit fare or treat a lingering Spirit listing as bookable (say it is a stale/phantom result).
   - reject false savings from bad layovers, early departures with kids, or airport switches unless the savings is meaningful;
   for ultra-low-cost carriers, treat bag/seat fees and irregular-ops risk as part of the real price; Spirit's 2026-05-02 shutdown (filed bankruptcy twice, then the fuel shock) is the concrete case that an ULCC’s low fare is not worth the solvency/irregular-ops exposure on a kid-sensitive trip;
5. Credit-card/points sanity:
   - current Venture X: useful for 5X flights via Capital One Travel when portal price matches, 2X general purchases, travel protections, portal credits, and lounge benefits, but it does not itself waive airline checked-bag fees; since 2026-02-01 lounge guests are no longer complimentary ($45/adult, $25/child ages 2-17, under 2 free, per visit; free guests require $75K calendar-year spend; authorized users lost complimentary access), so for a family of 3 the lounge is ~$70/visit — price it in rather than assuming the benefit;
   - Capital One Travel price-match lane: if Capital One Travel has the same flight/hotel/car or close, book there for 5X only after checking exact airline/fare/bag rules; if a cheaper exact itinerary is found elsewhere within 24 hours, Capital One Travel's official terms indicate a price-match travel credit may apply. Save screenshots/URLs/timestamps and verify current terms before relying on it;
   - Capital One Travel's price-drop protection only applies when Capital One Travel itself recommends buying a given flight and you book it; it monitors that itinerary for just **10 calendar days after booking** and pays at most a **$50 travel credit** on a drop. Treat price-drop/protection as modest, itinerary-dependent upside — not a reason to overpay materially or use a weak itinerary;
   - Capital One miles transfer rules matter: minimum 1,000 miles, loyalty account name must match, and transfers are final/irreversible;
  - for cheap domestic economy, cash/portal/eraser usually beats points unless redemption value is clearly >~1.5 cpp after taxes/fees and schedule still works;
  - JetBlue is a Capital One transfer partner but the 5:3 ratio is weak: 1,000 Capital One miles -> 600 TrueBlue points, so TrueBlue must redeem above ~1.67 cpp before taxes/fees just to beat the 1 cpp Venture travel eraser. Treat JetBlue transfers as top-off/exception-only for cheap domestic fares;
  - other non-1:1 Capital One airline partners need the same ratio sanity: current official spot-check lists Emirates Skywards, EVA Air, and Japan Airlines Mileage Bank at 2:1.5, so their award cpp must clear the conversion haircut before transferring;
  - check the live transfer-bonus list before any non-1:1 transfer and recompute the cpp at the bonused rate (as of 2026-09-14: a 30% Capital One bonus to Japan Airlines Mileage Bank through 2026-09-30 lifts 1,000 miles from 750 to 975 JAL miles) — bonuses are temporary, so a stale ratio check misstates value;
  - Capital One Travel’s price prediction is Hopper-powered (official Capital One help center), and its purchasable services include “cancel your flight for any reason” (buy at booking, exercise up to 3 hours before first departure, refunds base fare + related taxes/fees only) and “flight disruption assistance” (once per booked trip; officially not travel insurance) — worth pricing on kid/family trips;
  - use Points Path/PointsYeah/Seats.aero/point.me/Roame/AwardTool only as discovery; verify award space directly with the airline/loyalty program before recommending a transfer;
- airline cards only matter if the checked-bag benefit applies to this airline and arrives/attaches before travel; do not recommend opening a card for one small fare unless the sign-up bonus or repeat-use value is clear;
   - broader 'travel free' strategy: sign-up bonuses beat tiny fare optimizations, but require planned minimum spend, no debt, annual-fee math, and a target redemption before applying. Prefer flexible currencies (Capital One/Chase/Amex/Bilt/Citi) over orphan airline miles unless there is a known use;
   - compare any annual fee against realistic bag savings for this trip and future trips.
6. Deal-hunting tactics to check when time allows:
   - Search 1 passenger, then all passengers, to detect fare-bucket cliffs. Warn if booking separate PNRs would split family/disruption protection. For award travel with Max + Theo, search for the actual two seats early; one-seat saver space can make an award look possible when it is not family-bookable.
   - Compare nearby airports on both ends; for South Florida include FLL/MIA/PBI when reasonable and label drive/hassle tradeoffs.
   - Cross-check Google Flights results against airline-direct checkout; book direct when price is close.
   - Use Kayak/Momondo as a secondary scrapeable fare-discovery lane when Google Flights misses OTA/package fares or natural-language Google URLs underperform. Kayak text pages can expose duration, baggage flags, direct-airline price, OTA total, and self-transfer/hacker-fare warnings quickly; treat any large OTA-vs-direct gap as provisional until checkout confirms the exact fare family, baggage, ticketing carrier, and support/refund terms.
   - Cross-check Capital One Travel when Venture X is in play: if same fare/fare family/bags, portal may be better because of 5X + 24-hour price-match travel-credit option; if Capital One is higher, compare whether price match can realistically recover the delta before choosing portal.
   - Use Google Flight Deals Beta for flexible/vibe trips, not as final truth. It explicitly warns AI results may include mistakes.
   - Use Hopper/Capital One predictions as timing aids, not guarantees.
   - Use Axel only as a price-drop monitor for simple bookings after reading its authorization/payment model. It fires only on price drops — it does not monitor cancellations, delays, or irregular operations, and repricing is not guaranteed. Do not treat it as disruption protection, and do not let it modify kid/family/irregular-ops-sensitive trips without explicit review. Pricing as of 2026-09-14 (official page, updated 2026-09-10): free to search/book/get help, first repricing free, then Axel Membership at $15 for the first month and $10/month; the old $35/yr “Axel One” plan is officially retired, so do not quote $35/yr. Member prices are not independently auditable — never present one as a verified fare.
   - Treat RatePunk as optional/weak for flights; stronger community/product signal exists for hotels.
   - Avoid hidden-city/skiplagged tactics with checked bags, round trips, kid travel, or when account risk matters.
7. Award/free-travel workflow:
   - First decide the trip target and constraints; do not hoard points blindly.
   - Check cash price on Google Flights/hotel direct first.
   - Search awards with PointsYeah, Seats.aero, point.me/Roame; for hotels include Rooms.aero/AwardWallet and manually check Hyatt/Marriott/Hilton/IHG direct.
   - Compute cents-per-point: (cash price minus taxes/fees still paid) / points used. For Max, call out when cash is simpler for cheap domestic economy.
   - Verify award seats/rooms directly with the airline/hotel loyalty program before any transfer.
   - Transfer only the exact amount after confirming availability, names, taxes/fees, cancellation rules, and transfer time. Transfers are usually irreversible.
   - Hotel note: World of Hyatt is often the highest-value hotel-transfer pattern in community consensus, but Capital One does not transfer directly to Hyatt; Chase/Bilt do. Do not imply Venture X alone unlocks Hyatt transfers.
   - Portal alternative: Capital One portal/eraser is simpler but usually fixed-value; use it when cpp is mediocre, flexibility/support matters, or a portal credit/5X/price-match makes the all-in deal better.
7.5. Business-class / upgrade workflow:
   - Do not recommend buying economy with the assumption that it can later be upgraded with points. Treat that as a fragile airline-specific exception, not the default strategy.
   - Prefer searching full business-class award space first for the actual passenger count. For Max + Theo, require two seats; one-seat saver space is not enough.
   - Compare: cash economy, premium economy, cash business, business award, and post-booking cash/bid upgrade.
   - For each upgrade idea, verify exact carrier, ticketing carrier, fare class, Basic Economy exclusions, upgrade inventory, copays/surcharges, one-cabin limits, segment limits, and whether both passengers can clear together.
   - Capital One miles generally cannot directly upgrade a cash ticket; they can cover travel at fixed value or transfer to airline programs whose own upgrade rules apply.
   - For mixed-carrier itineraries, assume upgrades are ugly until proven otherwise. A long-haul business award is usually cleaner than upgrading a cheap mixed-carrier economy ticket.
   - Confirm the premium cabin is on the long-haul segment, not merely first class on a short domestic feeder plus economy long-haul.
   - For domestic JetBlue-style routes, distinguish real Mint/business from EvenMore/extra-legroom economy; do not burn transferable points for pseudo-upgrades unless the cpp math is clearly good.
8. Recommendation shape:
   - `Verdict: buy / wait / only buy if constraint X`;
   - `Best actual option` with all-in bag-adjusted price;
   - `Nearby-date options` table;
   - `Why not the alternatives`;
   - `Card/points move`;
   - `Airspace/geopolitical risk` when route crosses a disruption region;
   - `Uncertainties` if source data was dynamic or airline rules need direct confirmation.
8.5. Deal-radar scoring/reporting:
   - Always include a baseline/typical-price field when available: Google Flights price insight/date-grid norms, Kayak/Momondo/Hopper historical or prediction text, Going/Thrifty Traveler-style published normal-price framing, or an explicitly labeled “estimated normal” from several current nearby-date samples.
   - Compute and show savings: `typical/baseline price`, `current all-in price`, `$ saved`, `% off`, and a simple deal grade: Killer (≈40%+ off or unusually rare route), Strong (≈25–40% off), Fair (≈10–25% off), Meh (<10% or high hassle).
   - Keep baggage-adjusted totals for family of 3 when possible; if a public deal source is per-person, still show estimated family total and bag caveats.
   - Include killer deals from non-home airports when they are worth positioning: NYC area (JFK/EWR/LGA), LA area (LAX/BUR/SNA/ONT), South Florida (FLL/MIA/PBI), and other obvious U.S. hubs when the discount is large enough to justify a separate positioning flight/hotel.
   - For non-home airports, label positioning cost/hassle separately and do not call it a true saving unless the fare gap plausibly beats positioning costs.
   - Weekly reports should be short: top 5–10 deals max, grouped by “easy from home” and “worth positioning,” plus one points/credit-card note only when actionable.
9. If Max asks for a shareable/table view:
   - create a mobile-first local HTML comparison page with summary cards plus a desktop table;
   - include direct search links, airline baggage links, official travel-alert links, and a checkout checklist;
   - use light theme by default for Max;
   - if phone access is needed, load `temporary-subdomain-hosting`, serve the static file locally, expose it through a short-lived tunnel, verify the exact URL, persist `~/.hermes/tmp-hosts/<name>/state.json`, and schedule cleanup.

## Pitfalls

- **Currency/region bug (2026-08-25):** Google Flights renders prices in **IDR** when the session/geo resolves to Indonesia (Max lives in Bali) — footer warns "Displayed currencies may differ." Always append **`&gl=us`** to classic deep links (`.../travel/flights?hl=en&gl=us&q=...`). `&cur=USD` alone does nothing. Verify the first result shows `$`, not `IDR`, before reading baselines. See `references/weekly-radar-2026-08-25-toronto-deepens-killer-idr-fix.md`.
- **Compact extraction driver (2026-08-25):** the MCP `bulk_get` output spills to disk (~97KB/6 routes). A locally installed `scrapling`/`curl_cffi` can replicate the lane with Chrome TLS impersonation + Google referer and return a compact JSON summary; Google server-renders the flight prices into `aria-label="From 325 US dollars round trip total. 1 stop flight with United. Leaves <origin> at <time> on <date> and arrives at <dest> at <time> on <date>. <duration>"`. Driver at `~/.hermes/tmp-hosts/travel_radar_driver.py` (+ `travel-radar-run.py` batch runner). The price-insight line is split by a `<span>` around "low/typical/high" — strip HTML tags before matching it.
- Google Flights search results show total for all passengers but bag icons may be per-party; use the Bags filter to force baggage-adjusted totals.
- Booking-page selected fare can differ from date-grid/search prices because the selected flight/fare changed; verify from both booking page and search results before concluding.
- Google Flight Deals Beta is useful for natural-language discovery, but the official page says AI results may include mistakes. Also: the Search button stays disabled even after selecting an origin airport — you must click one of the suggestion buttons (e.g. "Food lovers") to trigger results. Typing text alone won't enable it.
- Google Flight Deals Beta's origin combobox is a React-controlled input. `browser_click` + `browser_type` sometimes does not fire React's `onChange`, so the dropdown never opens and Enter silently bounces back to the previous origin. Workaround: drive it from `browser_console` with `Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(target,'JFK')` + `dispatchEvent(new Event('input',{bubbles:true}))`, then `browser_click` the matching `<option>` (or ArrowDown+Enter). Verify with `document.querySelector('h2').innerText`. The same pattern bites on most Google search UIs (Travel, Flights, Maps, Hotels).
- Google Flight Deals Beta has had a shifting gate shape. 2026-06 runs showed custom/typed query results collapsing to a signed-in-only gate, and official Google help still says AI-powered Flight Deals is available only to signed-in users. However, a 2026-07-06 unauthenticated Scrapling GET of the bare `/travel/flights/deals` page rendered default-origin deal cards (`30 deals from Denver`) with current/usual prices. Operational rule: probe the bare default page first, then one real query/chip/custom-origin path before declaring the lane healthy; use default cards as discovery only and verify shortlists in classic Google Flights/airline direct.
- Google Flights classic deep-link searches (`/travel/flights?hl=en&q=...`) can return the form correctly with the right origin/destination/dates but still show "Loading results" → "Oops, something went wrong." with `listCount=0` in the main panel. This is most often the Browserbase session being flagged as "Running WITHOUT residential proxies" in the initial navigation warning, with Google Travel's search backend bot-blocking the call. Symptom is identical across AUS-YYZ, JFK-FAE, and Explore-map; the cause is upstream, not per-route. If two or more distinct Google Flights calls all return 0 with "Oops," stop calling Google Flights for that run and switch lanes; do not retry hoping for a transient.
- Kayak returns a "What is a bot?" page, Skyscanner returns a captcha, DuckDuckGo HTML returns a captcha, SecretFlying/Reddit RSS return 403/Cloudflare interstitial in the same proxy-flagged Browserbase context. If Google Travel is also blocked, **none of the usual browser-based fare lanes will work** in the current session. The honest deliverable is a no-real-deals digest with watchlist priors, not a fabricated Top 3 — see `references/weekly-radar-2026-06-16-tooling-blocked.md` for a worked example of that report shape.
- Recovery path when the browser lane is dead: (1) persist a signed-in Google cookie in the Browserbase profile (one-time setup, re-enables Flight Deals Beta + classic); (2) add a paid API as the primary lane (Hermes-side curl with a real key, no browser needed); (3) digest a Going/Scott's-style email feed server-side. Pick one of these before the next cron, otherwise expect repeat no-data weeks.
- Reddit/X signal is useful for tactics and tools but often blocked/partial; label it as community signal and verify key facts against product/official pages.
- Community consensus heavily favors booking direct with airlines when price is close; third-party/OTA savings must be large enough to justify support/refund disruption risk.
- Capital One Travel is not a normal OTA decision when Venture X is in play: 5X and 24-hour price-match travel credit can make portal booking rational if the itinerary/fare/bags are exactly equivalent and screenshots are saved.
- Do not confuse credit-card portal point prices with airline transfer award prices. Portal prices are usually cash-price-derived; transfer awards require real loyalty-program availability and may vanish.
- **AwardHacker shut down 2026-03-30** — dynamic award pricing (Delta, United, American, JetBlue, Aeroplan, Flying Blue, Iberia, Avianca, Etihad) broke its published-chart model, so it no longer works. Do not route to it; PointsYeah's free tier is the closest current replacement (NerdWallet's 2026 best award-search tool), with Seats.aero Pro / point.me for specific jobs. Use PointsYeah free tier as the award-space discovery default and always verify directly with the loyalty program before transferring.
- Do not buy economy with the assumption that points can later upgrade it to business. Mileage upgrades are airline-, fare-class-, ticketing-carrier-, and inventory-specific; Basic Economy/cheap fares and mixed-carrier itineraries are common traps. For business class, search confirmed business awards or cash business first.
- Axel requires broad authorization to act as agent, access/monitor/modify reservations, process refunds/credits, and may collect fees from savings. It also only triggers on price drops — it does not monitor cancellations, delays, or irregular operations, and repricing outcomes are not guaranteed. Use it as an optional price-drop monitor, not as the source of truth, not as disruption protection, and not as an unchecked autopilot for sensitive family trips.
- Southwest baggage rules changed from the old universal “bags fly free” mental model; verify current booking-date/route/fare/status/card policy before treating Southwest as checked-bag-inclusive. As of the 2026-07-06 official spot-check, U.S. Mainland tickets changed on/after 2026-04-09 showed Basic/Choice/Choice Preferred at $45 first bag / $55 second bag, while Choice Extra, A-List Preferred, A-List, and Rapid Rewards cardmember benefits alter the math.
- Spirit Airlines ceased operations 2026-05-02: a Spirit fare is not a real option, and its collapse is the standing caution against ULCC fares for family/irregular-ops-sensitive trips.
- For trips with Theo, a nonstop at a good time is worth real money over a small savings with a stop or 6am departure.
- Label airport changes loudly: FLL vs MIA can erase savings via drive/parking/hassle.
- Do not treat a cheap Middle East/Gulf connection as safe just because it is bookable. When official alerts mention limited corridors, schedule waivers, or regulatory/airspace conditions, mark the fare as risk-adjusted and compare Pacific/Southeast Asia alternatives even if they are slightly more expensive.
- Do not conflate Dubai/DXB and Doha/DOH. Emirates/Dubai operations can be improving while Qatar/Doha remains limited, or vice versa.
- The Google Flights "Price insights" label is the grading signal, not the headline price. Treat "Prices are currently low — $X cheaper than usual" as the *only* legitimate "this is a deal" tag. "Prices are currently typical" means **baseline, not a deal** — grade as Watch / Meh, do not promote to Fair / Strong. "Prices are currently high" means **do not propose this fare** — if the user has date flexibility, suggest shifting the window instead. Most routes probed in a healthy run return "typical"; do not over-report.
- The Price insights dollar delta (`$X cheaper than usual`) is the *cleanest* baseline source available: it is Google Flights' own comparison of this date window against recent same-route history. Compute baseline = current + low-delta, then % off = low-delta / baseline. Do not derive baseline from a single nearby-date sample; the insight is already the right anchor.
- A ±1 to ±3 day probe around a "typical" headline window often surfaces the actual deal. Concrete pattern observed 2026-06-23: JFK ⇄ FAE Aug 22–29 (7 days) was $711 / typical; the same carrier on Aug 22–28 (6 days, one day shorter return) was $431 / "$308 cheaper than usual" → Killer. Shortening the trip is the unlock, not a price mistake. Probe shorter windows first when the headline is "typical" before giving up on the route.

## Verification checklist

- [ ] Provided URL opened and key fare facts recorded.
- [ ] Google Flights date grid checked for +/- dates.
- [ ] Baggage-adjusted result checked for the needed number of checked bags.
- [ ] Nearby airports considered or explicitly rejected.
- [ ] 1-passenger vs group fare-bucket check considered for 2+ travelers.
- [ ] Airline-direct checkout or booking page verified before buy recommendation.
- [ ] War/airspace/geopolitical exposure checked when routing through disruption-sensitive regions, using official airline/airport alerts first.
- [ ] Safer geographic alternative compared when risk matters, even if slightly more expensive.
- [ ] Card/points advice separates this-trip savings from long-term strategy.
- [ ] If points are considered, cash-vs-points value and irreversible transfer risk are stated.
- [ ] If business class/upgrades are considered, cash business and full business-award options are checked before any buy-economy-then-upgrade idea.
- [ ] Upgrade assumptions are verified against fare class, carrier, inventory, copays, and two-seat family availability.
- [ ] Final answer gives a decisive buy/wait recommendation.

## Weekly family deal radar cron notes

When running this as a scheduled cron job, obey the cron delivery contract over any older embedded task text: if the prompt says the final response is auto-delivered, do not call `send_message`; put the digest in the final response. If the run hits tool-call/time limits, prioritize a concise verified digest over optional HTML/tunnel hosting. The HTML artifact is useful when there are many findings, but the first deliverable is always the phone-glance deal context: top deals, baseline/current/savings/grade, baggage caveats, and buy/wait note.

If a `send_message` tool is *not* exposed to the agent in the cron context (which is the common state — Telegram / Discord / X / iMessage gateway tools are usually unavailable to a scheduled job), do not invent one. Treat the cron preamble's "DELIVERY: Your final response will be automatically delivered to the user" as the contract: put the full digest in the final response and let the cron system deliver it. If the cron preamble is silent on delivery but the embedded task text says `send_message(target='telegram')` or similar, **the cron preamble wins** — the embedded task is often a leftover template from an earlier interactive run.

**Cron preflight (do this first, every run):** probe **one** Google Flights deep link (e.g. AUS ⇄ YYZ on a known-good date pair) before fanning out. If it returns 200 with a populated result list, fan out via `mcp_scrapling_bulk_get` (4-6 routes per batch). If it returns "Oops, something went wrong." with `listCount=0` or a 0-results state, **stop** and follow the no-deals-digest shape from `references/weekly-radar-2026-06-16-tooling-blocked.md`. Do not retry hoping for a transient. If the lane is partially healthy (some routes return data, others return empty), treat as healthy but log the empty-route set; only routes with data go in the digest.

Google Flight Deals Beta can provide the fastest baseline/current context for broad weekly scans. First try a bare/default page extraction before manipulating the origin/query, because the default page may render public cards even when AI/custom query search remains signed-in-only. Use the accessible card text/DOM directly when possible: each card often includes destination, percent less than usual, dates, current price, usual price, airline, stops/duration, and route. Preserve the Google link for each card. For follow-up validation, click only the shortlist; do not spend the whole run drilling into every raw cheap fare. A practical extraction snippet is `Array.from(document.querySelectorAll('a')).map(a => ({href:a.href, text:a.innerText})).filter(x => x.text.includes('Current price'))`; rotate origins through home regions plus NYC/LA positioning hubs only after confirming the custom-origin lane is not gated, then select for family usefulness rather than percent-off alone.

See `references/weekly-radar-google-flight-deals-dom-2026-05-19.md` for a session note on extracting broad deal cards and handling cron/tool-limit constraints.

See `references/weekly-radar-cron-html-localhostrun-2026-06-02.md` for the mobile HTML + localhost.run artifact pattern and an example of obeying final-response delivery when older task text mentions `send_message`.

## Weekly update agent

A weekly cron job may update this skill when travel tooling changes. It should:
- research official/product sources first: Google Flight Deals, Capital One Travel/Venture X, airline baggage policies, major award-search tools;
- sample community/X/Reddit signal only as weak signal;
- patch the skill or add a dated `references/` note only when something materially changes;
- stay quiet when no change is found; do not spam routine “no update” reports.
