# Weekly radar: Google Flight Deals DOM extraction and cron delivery notes

Date: 2026-05-19

## What worked

Google Flight Deals Beta was useful for broad weekly family-travel scanning because its accessible card text exposed the exact fields needed for deal grading:

- destination and route;
- dates;
- percent less than usual;
- current price;
- usual/typical price;
- airline;
- stop count, duration, and airport pair.

For a wide scan, extracting card text/links directly from the page DOM is faster and more reliable than drilling into each Google Flights result first. Drill into only the shortlist for extra baggage/timing checks.

Example cards found in one run:

- AUS → AVL, Aug 14–21, Allegiant nonstop 2h32, $102 current vs $292 usual, 65% less than usual.
- AUS → SRQ, Jun 22–29, Allegiant nonstop 2h29, $102 current vs $282 usual, 64% less than usual.
- AUS → TYS, Aug 7–14, Allegiant nonstop 2h21, $82 current vs $224 usual, 63% less than usual.
- AUS → ATL, Aug 24–31, Frontier nonstop 2h46, $66 current vs $156 usual, 58% less than usual.
- PBI → AVL, Jun 21–27, Allegiant nonstop 1h56, $78 current vs $254 usual, 69% less than usual.
- NYC → FAE, Oct 3–11, Icelandair 1 stop 9h15, $417 current vs $942 usual, 56% less than usual.

## Google Flight Deals Beta interaction quirk (verified 2026-05-26)

The Search button remains disabled even after selecting an origin airport — typing a natural-language query into the textbox is not enough to enable it. The reliable two-step pattern:

1. Click the origin combobox, type the airport code, select the correct airport from the dropdown.
2. Click one of the suggestion buttons below the textbox (e.g. "Food lovers", "Beach vacation", "Romantic getaway") to actually trigger the search.

Do not spend time trying to type text and hit Search — it stays grayed out. The suggestion buttons inject both the query and trigger the results load.

If Flight Deals Beta still doesn't produce results for a given origin (observed with FLL on 2026-05-26), fall back immediately to **Google Flights Explore** at `https://www.google.com/travel/explore?q=flights+from+<CODE>+to+anywhere+<month>+2026`. Explore shows the cheapest destinations without deal-flagging (% off, usual price), so you lose the baseline/comparison but still get current prices and routing for the digest.

Currency note: if the browser session is detected as Mexico (common on automated browsers), all prices display in MXN. Convert at ~20:1 for USD equivalents in the digest. Do not spend time fighting the currency setting — just convert.

## Pattern for future weekly radar runs

1. Use Google Flight Deals Beta for each origin cluster first: AUS, Miami/FLL/MIA, PBI, NYC, LA. Fall back to Google Flights Explore for origins where Flight Deals Beta won't load.
2. Extract the first 20–30 card texts and hrefs programmatically from the DOM/accessibility text.
3. Filter hard:
   - prefer nonstop/one-stop family-sane timing;
   - downgrade ULCC fares unless still good after bag/seat fees;
   - ignore novelty destinations with bad calendars unless savings are truly large;
   - treat positioning deals separately and include positioning hassle.
4. Compute family-of-3 totals from per-person prices.
5. Show baseline/current/savings/percent/grade in the digest.
6. Only after shortlisting, click/check individual Google Flights results or airline pages for baggage and fare-family caveats.

## Cron delivery pitfall

Some scheduled prompts may include old text saying to send a Telegram message, while the scheduler wrapper says the final response is auto-delivered and not to use `send_message`. The wrapper wins. Do not call messaging tools in that case; put the digest in final response.

If tool/time limits are tight, skip optional HTML/tunnel hosting and deliver the verified digest. A hosted artifact is secondary to the weekly phone-glance summary.