# Flight deal tools and tactics research — 2026-07-06

Scope: weekly scout for material changes to the `travel-flight-deal-check` workflow. Sources checked: official Google Travel support/page, Capital One official pages, airline official baggage pages/search snippets where JS blocked extraction, award-search tool/community snippets, and Axel official terms/home page.

## Material updates

### Google Flight Deals / Google Flights

- Official Google Travel help for Flight Deals says AI-powered Flight Deals is experimental beta and “currently available only to signed-in users.” It explains that users can enter natural language travel ideas; Google maps intent to destinations/dates, searches inventory from 300+ partners, and warns that experimental destinations/dates can be wrong.
- The same help page clarifies two result classes:
  - “Top deals” are lower than typical for the route/time/trip length/cabin, with the crossed-out price representing typical fare.
  - “Cheap flights” may not be cheaper than typical but are among the lowest fares; they are not badged.
- Practical extraction finding: unauthenticated `https://www.google.com/travel/flights/deals` via Scrapling GET returned a public default-origin page on 2026-07-06: “30 deals from Denver,” with card text including percent less than usual, dates, current price, usual price, stops, duration, and route. This contradicts the previous cron assumption that Flight Deals Beta always collapses to a sign-in gate before cards render.
- Operational rule: keep the 2026-06 sign-in-gate caution for real AI/custom queries, but do not discard the lane before probing the bare/default Flight Deals page. Treat bare-page public cards as useful broad discovery; verify any shortlist in Google Flights classic/airline direct.

Sources:
- https://support.google.com/travel/answer/16497283?hl=en
- https://www.google.com/travel/flights/deals

### Capital One Travel / Venture X

- Official Capital One Travel help still supports the 24-hour price-match lane: if a better price for the same flight/hotel/rental car is found elsewhere within 24 hours of booking through Capital One Travel, Capital One Travel can issue a travel credit for the difference. The itinerary must be an exact match, claim submitted within 24 hours, lower price public/no coupons or member discounts, and price must be in USD including taxes/fees. Phone: 844-422-6922.
- Official Capital One Venture miles page still states Venture X earns 5X miles on flights through Capital One Travel and 10X hotels/rental cars through Capital One Travel; travel booking features include price prediction/watch/drop-protection/match, but availability varies by account and booking.
- Official transfer-partner page checked 2026-07-06: most airline partners are 1:1, but Emirates Skywards, EVA Air, and Japan Airlines Mileage Bank are 2:1.5; JetBlue is 5:3. Hotel partners: Choice and Wyndham 1:1, I Prefer 1:2, Accor 2:1. Transfers cannot be moved back after completion.

Sources:
- https://www.capitalone.com/help-center/capital-one-travel/learn-about-capital-one-travel-benefits/
- https://www.capitalone.com/learn-grow/money-management/ways-to-redeem-venture-miles/
- https://www.capitalone.com/learn-grow/money-management/venture-miles-transfer-partnerships/

### Airline baggage / fare policy changes

- Southwest official optional-fees page now requires explicit date/fare/status/card logic. For U.S. Mainland travel booked/ticketed/changed on or after April 9, 2026:
  - Basic / Choice / Choice Preferred: carry-on + personal item free; 1st checked bag $45; 2nd checked bag $55.
  - Choice Extra: first and second checked bags free.
  - A-List Preferred: first and second checked bags free for member and up to eight additional passengers on the same reservation.
  - A-List: first checked bag free for member and up to eight additional passengers; second checked bag $35.
  - Rapid Rewards credit cardmembers: first checked bag free for cardmember and up to eight additional passengers if Rapid Rewards number is on booking; second checked bag $55.
- American official checked-bag page says changes were updated May 18, 2026. For travel within/between U.S., Puerto Rico, U.S. Virgin Islands, Canada, Caribbean except Cuba/Haiti, Mexico, Central America except Panama, and Guyana: 1st checked bag $50 ($45 online), 2nd checked bag $60 ($55 online); Basic Economy pays $5 more for first/second checked bag fees. Fees are per person/direction and airport-paid fees are non-refundable.
- Delta search snippet from official Delta current-flight-deals page states common baggage fees for travel within the U.S. or between U.S. and Canada/Caribbean except Cuba/Mexico are $45 first checked bag and $55 second checked bag. Delta official card-benefit snippet says starting June 4, 2026, Basic Card Members can also check a second checked bag free on domestic Delta flights. Verify in Delta baggage calculator/card terms before relying.
- United official search snippet: many flights between the U.S. and Africa, Asia, Europe, and South America increased bag fees for tickets purchased on or after May 12, 2026; use United checked-bag fee calculator for exact route.
- JetBlue official page extraction was JS-empty, but search snippets from official/result ecosystem still indicate one carry-on + one personal item are generally free and checked-bag fees vary by fare/date/peak; verify JetBlue baggage page or checkout for exact fees.
- Frontier official page: personal item included with all fares; carry-on and checked bags are add-ons; checked bag standard is 62 linear inches and up to 40 lb. For bookings on/after April 4, 2026, 51–99.99 lb overweight bags cost $129; 41–50 lb cost $75.

Sources:
- https://www.southwest.com/html/customer-service/travel-fees.html
- https://www.southwest.com/customer-enhancements/cardmember-benefits
- https://www.aa.com/i18n/travel-info/baggage/checked-baggage-policy.jsp
- https://www.delta.com/us/en/flight-deals/current-flight-deals
- https://www.delta.com/us/en/baggage/checked-baggage/first-checked-bag-free
- https://www.united.com/en/us/fly/baggage/checked-bags.html
- https://www.jetblue.com/at-the-airport/baggage-information
- https://www.flyfrontier.com/travel/travel-info/bag-options/

### Award-search tools / AI repricing agents

- Public 2026 award-tool roundups continue to rank PointsYeah, Seats.aero, point.me, Roame, AwardTool, AwardFares, and ExpertFlyer as the main comparison set. No official material change found that changes Max’s workflow: use these for discovery, then verify directly with the airline/hotel before transfer.
- Axel official site and terms still position Axel as post-booking price-drop monitoring/rebooking/refund automation. Terms authorize Axel to access linked email/reservations, make reservation changes as deemed appropriate by its systems, process refunds/credits/compensation, store travel credentials/info, execute provider documents/agreements, and act across current/future shared reservations. Keep it out of unchecked family/kid-sensitive autopilot use.

Sources:
- https://helloaxel.com/en
- https://helloaxel.com/en/terms

## Resulting skill changes

- Restore Flight Deals default-card extraction as a viable preflight lane while retaining sign-in caution for AI/custom query runs.
- Make 2026 bag-fee logic explicit enough to avoid stale “Southwest bags free” and old $35-first-bag heuristics.
- Update Venture miles partner caveat to include Emirates/EVA/Japan Airlines at 2:1.5 plus JetBlue 5:3.
