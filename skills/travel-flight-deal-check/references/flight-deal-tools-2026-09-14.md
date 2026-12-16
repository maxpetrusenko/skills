# Flight deal tools — 2026-09-14 update

Weekly travel-flight-deal-check accuracy scout. Official/product sources first; third-party and community signal labeled where used.

## 1. Spirit Airlines no longer exists (material — skill was stale)

Spirit Airlines **ceased all operations on 2026-05-02** after its second bankruptcy and a failed bailout push. Carrier statement: "It is with great disappointment that on May 2, 2026, Spirit Airlines started an orderly wind-down of our operations, effective immediately." All flights cancelled, customer service closed, and `www.spirit.com` no longer resolves (verified this run: `curl https://www.spirit.com/` → could not resolve host).

Sources: AP (apnews.com/article/spirit-airlines-trump-bailout-bankruptcy-37a4818e1b71c0905d022f669d85948c), CNN Business 2026-05-02, NPR, NYT, CNBC.

Implications for the skill:
- Never present Spirit as an option or as a live ULCC price comparison. The skill previously said "Frontier/Spirit are personal-item-only until proven otherwise" — Spirit is now **gone**, not merely stingy.
- Treat any Spirit fare still surfacing in an aggregator/search lane as a stale or phantom listing, and say so instead of quoting it.
- The ULCC lane is Frontier-only. Frontier's model is unchanged (personal item free; carry-on and checked bags paid; bundle fares / elite status are the only ways around it).
- Spirit's collapse is the concrete answer to "is a $39 ULCC fare worth it for family travel": the bankruptcy/fuel-shock runway that killed Spirit is the same shock that drove the April-2026 six-carrier bag-fee wave. Weigh irregular-ops and solvency risk, not just price.

## 2. Axel pricing changed — the $35/yr figure is officially retired

Official Axel pricing/membership page (`helloaxel.com/en/pricing`, "Updated September 10, 2026") now says:
- **Axel is free to use.** No membership needed to search, book, or get help; **your first repricing is free**.
- **Axel Membership: $15 for the first month, then $10 per month**, cancel anytime. Adds member prices (deeper discounts) and repricing on every booking; **one membership covers everyone on the booking**.
- Their own FAQ kills the old number: "Is the $35 per year Axel One membership still available? ... Older sources may describe an 'Axel One' membership at $35 per year or call the product 'Ascend'. **Those are out of date. The $35/year plan was replaced**."

Unchanged and still the reason to be careful: repricing triggers **only on price drops** (no cancellation/delay/irregular-ops monitoring), outcomes are not guaranteed, and the terms still grant broad agency authorization (act as agent, access/monitor/modify reservations, process refunds/credits, store travel credentials). Member prices are not independently auditable, so do not treat them as a verified fare.

Net: Axel is now a cheap optional price-drop monitor, not a $35/yr commitment — but the authorization model, not the price, remains the gating concern for kid/family trips.

## 3. Capital One Travel — prediction is Hopper-powered; more purchasable services than the skill listed

Official Capital One help center: "Capital One Travel partners with **Hopper** to provide a powerful tool that makes price predictions based on past data and current trends. When you search for a flight on Capital One Travel, you'll see a recommendation to either book now or wait." Capital One Travel's own site claims price tracking + prediction "save an average of **15%**".

Official consumer-travel-benefits page (fetched 2026-09-14) lists services the skill did not track:
- **Cancel a flight for any reason** — must be purchased at booking, for all passengers and all segments; must be exercised **up to 3 hours before first scheduled departure**; refunds base fare + related taxes/fees only.
- **Flight disruption assistance** — must be purchased and added to an eligible flight; usable **once per booked trip** for a delay over the disclosed threshold, an airline cancellation, or a missed connection. Officially "**not travel insurance**".
- **Price watch** and **price prediction** — subject to terms.
- Per-service official terms now live at paths like `travel.capitalone.com/terms/price-prediction-price-watch`.

Re-verified unchanged today from the same official page: price drop protection = Capital One Travel recommends the buy → they monitor **10 calendar days** → **travel credit up to $50**; price match guarantee = qualifying cheaper itinerary found elsewhere, reported **within 24 hours** → travel credit for the difference.

Skill implication: for kid/family trips, "cancel for any reason" (3h-before-departure) and "flight disruption assistance" (once per trip, not insurance) are the Capital One-specific options worth pricing, and Hopper is the source of the prediction quality.

## 4. Live transfer bonus right now: 30% Capital One → Japan Airlines (through 2026-09-30)

Capital One is running a **30% transfer bonus to JAL Mileage Bank, available through September 30, 2026**. Base ratio is 2:1.5 (1,000 Capital One miles → 750 JAL miles); with the bonus, **1,000 Capital One miles → 975 JAL miles**. Worked example from the same source: JFK–Tokyo A350 business at 110,000 JAL miles each way needs ~113,000 Capital One miles transferred instead of ~147,000.

Source: UpgradedPoints, "New Capital One 30% Transfer Bonus to Japan Airlines Mileage Bank [Ends September 30]" (September 2026).

Skill implication: the "2:1.5 partners must clear the haircut" rule is right, but the ratio must be **recomputed at the bonused rate** before deciding. Always check the live bonus list before a non-1:1 transfer. JAL is the Asia-relevant one for Max (Bali ↔ US family routing), so this is actionable while it lasts.

## 5. Venture X lounge guest economics changed (2026-02-01) — family-relevant gap

Live since **February 1, 2026**:
- Guests are **no longer complimentary**: **$45 per adult (18+)**, **$25 per child (ages 2–17)**, **under 2 free**, per visit, at Capital One Lounges and Capital One Landings.
- **Venture X authorized users lost complimentary access**; restoring it reportedly costs ~$125/yr per user.
- Free guest access now requires **$75,000+ spend on the card in a calendar year** (2026 access measured on 2025 spend).
- Priority Pass membership through Venture X also no longer carries guesting privileges.

Sources: TPG, NerdWallet, UpgradedPoints, One Mile at a Time, r/CreditCards. The official `capitalonetravel.com/airport-lounges` page (fetched this run) confirms the access mechanics — physical Venture X card or digital pass, same-day confirmed seat assignment, guests up to 3 hours before departure, **$90 per guest standard rate** for non-cardholders — but it does **not** publish the $45/$25 cardholder guest fee, so confirm the current fee in-app before budgeting it.

For Max's family-of-3: the cardholder flies free but Val + Theo cost **~$70 per visit** unless the $75K spend threshold is hit. Lounge access is no longer a "bring the family" benefit — price it into any premium-card reasoning.

## 6. Google AI Mode now carries the Flights price-tracking + points display (official, launched 2026-08-27)

Official Google blog (`blog.google/.../book-travel-ai-mode/`, and TechCrunch/CNET/Engadget coverage on 2026-08-27) announced three things:
- **Google Flights price tracking inside AI Mode** — set fare alerts conversationally without leaving the chat.
- **Points/miles cost shown in AI Mode** for flights and hotels, sourced "directly from our partners" (example given: "I want to travel from Atlanta to Miami using my AA miles").
- **Hotel booking in AI Mode** with Google Pay and integrated partners: Booking.com, Choice Hotels, Expedia, Hilton, Hotels.com, IHG, Marriott, Priceline, Trip.com, Wyndham.

Skill implication: AI Mode is a legitimate *discovery* lane for both cash and award pricing now, and a hard "continue on Google" booking surface emerged on the hotel side. Rules stay the same — treat it as discovery with possible mistakes, then verify fares in Google Flights classic and award space with the loyalty program before any transfer.

Related but unchanged in substance: Google Flights is not a seller. Google has said it plans to phase out "Book on Google" for flights over a 12-month window (TravelPulse), and the checkout step lands on one of 300+ airline/OTA partners — so the fare family and bag rules must be read at that final page, not in the Google results row.

## 7. Re-verified and unchanged (no edit needed)

- **JetBlue checked bags — skill numbers confirmed correct** against `jetblue.com/help/checked-bags` (fetched this run): prepaid >24h before departure, off-peak **1st $45** (incl. $4 savings) / **2nd $59**; peak **1st $49** / **2nd $69**; 3rd+ bag **$200** domestic ($200/$210 transatlantic); Mint/Mint Flex included; Mosaic 2–4 both bags included; JetBlue Plus cardmember 1st bag included, 2nd $59/$69. Aggregators quoting "$39 off-peak" are stale/wrong — trust the airline page.
- **Southwest — skill date corrected** (see patch): official Southwest newsroom ("Checked Bag Fee Update Effective April 9", published 2026-04-07) says first bag $35→$45 and second $45→$55, effective "on all reservations ticketed or voluntarily changed **on or after April 9, 2026**"; A-List Preferred and Choice Extra keep two free bags, A-List and Rapid Rewards cardmembers keep the first bag free, active-duty military unchanged.
- **Award search tools**: no material change this week. Seats.aero now tracks 24 airline programs (AwardWallet guide); PointsYeah free tier remains the best free live-search starting point; Roame/point.me/AwardTool unchanged in positioning. Still discovery-only — verify with the loyalty program.
- **AA / Delta / United bag-fee aggregator numbers remain inconsistent** (one source has AA at $40/$35 online, another at $50 airport / $45 online for the second bag; United's third bag reported at $200). No authoritative single-page confirmation this run, so the skill's "verify at checkout / airline bag calculator" rule stands rather than hard-coding a number.

## 8. Tooling note (not travel)

`browse.sh` — the canonical research lane per `~/Desktop/AGENTS.md` — was **dead on arrival this run**: its `urlencode()` called bare `node`, PATH resolved to `/usr/local/bin/node` (v20.8.1), which cannot load `libicui18n.73.dylib` → every search exited 134. Patched `~/.local/bin/browse.sh` to prefer `~/.hermes/node/bin/node` and fall back to `python3 urllib.parse.quote_plus`.

After the fix, the DuckDuckGo HTML search lane returned a **captcha challenge**, so this run rotated to the **Brave Search API** (`~/.hermes/scripts/brave-key`, note: it is an executable that *prints* the key, not a key file) — 200s throughout. `browse.sh stealth <url>` still worked for direct page fetches (capitalonetravel.com, blog.google, jetblue.com, helloaxel.com, swamedia.com).

Separately, `/usr/local/bin/node` being broken is a live landmine for any other job that shells out to bare `node`.

## Watchlist for next week

- Spirit wind-down fallout: whether any aggregator/search lane still lists Spirit, and whether Frontier picks up the ULCC routes.
- Capital One transfer bonuses (the JAL 30% expires 2026-09-30 — expect a successor offer) and any change to the 2:1.5 partner ratios.
- Capital One Travel service terms drift (price prediction / price watch / cancel for any reason / flight disruption assistance).
- Google AI Mode travel expansion (points display coverage, flight booking as opposed to hotel booking, `&gl=us` currency behavior still required for Max's Bali geo).
- Venture X lounge guest fee and the $75K spend threshold for the 2027 calendar year.
- Airline bag-fee spot checks; AA/Delta/United official pages still lack a single consistent published table.
