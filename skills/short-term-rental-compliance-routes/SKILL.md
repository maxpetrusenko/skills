---
name: short-term-rental-compliance-routes
description: "Use when choosing a short-term rental's licensing route."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [short-term-rental, airbnb, licensing, compliance, vacation-rental, breakeven]
    related_skills: [airbnb-host-operations, civic-permit-applications, florida-vacation-rental-tax-filing]
---

# Short-term rental compliance routes

Use this for the decision class, not the filing class: "do I need the licence, is the fee worth it, how do I
stay outside the regime, what happens if I don't". Tax-filing mechanics for a specific property live in
`florida-vacation-rental-tax-filing` (Max's DR-15 lane); the UI edits that implement a route live in
`airbnb-host-operations`.

## Always-on rules

1. **The advertisement is the trigger, not the booking.** Cities register dwellings *advertised* for stays of
   30 days or less; states licence units *advertised or held out* as regularly rented for such periods. A
   listing with a short minimum stay is a violation with zero bookings ever having happened. Never reassure a
   client that "nobody books it short" - fix the ad.
2. **31 nights, not 30.** Municipal wording is "periods of 30 days or less" (30 still trips it) while state
   transient wording is "less than 30 consecutive days" (30 clears that one). 31 is the only number outside
   both, and it must be the listing-wide minimum, not a per-date exception.
3. **Keep the three thresholds separate and never merge them into one answer** - licensing (the ad), state
   lodging licence (frequency of sub-30-day rentals), and tax (any stay of 6 months or less). A long-stay host
   still pays the transient occupancy tax; what the monthly route removes is licensing, inspection and
   occupancy caps, not tax.
4. **A licence fee is a cap on the product, not just a cost.** Quantify it: money avoided, occupancy cap lost,
   and the revenue the property cannot earn. Report all three.
5. **Never answer "is this enforced?" from the statute.** Pull the jurisdiction's published registration and
   enforcement lists, grep the address against both, and say which list it appears on. Absent from both means
   unregistered with no open case - a real and different statement from "illegal".
6. **Label model output as a model.** Occupancy, recapture shares and rate lift are estimates; say so in the
   same breath as the number.

## Procedure

1. **Name the tiers that apply to the property** (municipality / county / state / tax) and the trigger for
   each, from the jurisdiction's own published wording, not from a summary. Save the quotes.
2. **Pull the registry and the case list.** For a Florida city, both live on the Vacation Rental Program page
   as dated PDFs (`<MMDDYYYY>-citywide-...-enforcement-cases-by-hoa.pdf`,
   `<MMDDYYYY>-district-<N>-...-registration.pdf`). Fetch with curl, `pdftotext -layout`, grep the street name
   against both. The site's listing pages are JS-rendered and 404 on guessed paths, so get real filenames from a
   search engine first.
3. **Quantify the fee against the achieved revenue, not list prices.** Anchor on the last real monthly gross for
   the property, derive the effective nightly, then solve `nights_needed = monthly_gross / nightly_rate`. Add the
   amortized licence fee before calling anything a win. Table and market-rate sources:
   `references/route-economics.md`.
4. **Implement the chosen route in the listing** (see `airbnb-host-operations` for the UI detail): listing-wide
   trip length, maximum nights verified above the minimum, monthly discount set deliberately. A per-date
   calendar override does not clear the advertising trigger.
5. **Sweep the rest of the exposure:** listing copy that says "nightly", leftover nightly price rules, other
   channels, and any reply offering a shorter stay. The state test includes being *held out* as available short,
   so a chat message is evidence.
6. **Record the decision and its assumptions** in the property's brain page, with the numbers, so the next
   session does not re-derive it.

## Pitfalls

- Treating a per-date minimum-nights override as compliance: every unselected date keeps the listing default,
  so the ad still offers short stays ~300 nights a year.
- Setting a minimum above the existing **maximum** nights. The listing goes silently unbookable - no error, no
  reservations - so read the maximum first.
- Presenting a tax delinquency as a licensing risk, or the reverse. Licensing, state lodging and revenue are
  separate agencies and do not cross-trigger; saying otherwise destroys your credibility on the parts that are
  real.
- Quoting one market-data vendor's supply trend. AirDNA and Airbtics have disagreed on the direction of supply
  in the same market (+17% vs -7.4%); quote both, and note that occupancy is the statistic they usually agree on.
- Reading a licence number off a photograph. Read it from the issuing portal account page or the paper
  certificate; a single wrong digit produces "taxpayer not found" for days and looks like a systems problem.

## Support files

- `references/route-economics.md` - the monthly-vs-registered comparison, the nights-to-breakeven table, free
  market-data sources, the supply-shock model, and the ranked ways owners actually get caught.
