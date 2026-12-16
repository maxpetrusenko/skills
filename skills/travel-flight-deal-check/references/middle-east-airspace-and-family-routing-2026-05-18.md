# Middle East airspace and family routing case study — 2026-05-18

## Trigger

Use this reference when a flight deal routes through the Gulf/Middle East during an active war, airspace closure, limited-corridor period, or airline recovery schedule.

## AUS → DPS, Max + Theo, around 2026-06-13

Constraints:
- One-way AUS → DPS.
- 2 passengers: Max + Theo.
- Around June 13.
- Under 35 hours.
- Under $2,000 total if possible.
- Checked-bag practicality matters.
- User preference emerged: avoid war-adjacent/Middle-East routing if risk is meaningful; Alaska/Pacific routing was desired.

## Findings from live search

Kayak exposed fares that Google Flights did not surface as cheaply:
- Qatar/partner AUS → DFW → DOH → DPS, Jun 13, 6:49pm → 4:55pm +2, 33h06m, about $1,860 total, Economy Classic.
- Qatar/partner AUS → DFW → DOH → DPS, Jun 13, 5:52pm → 4:55pm +2, 34h03m, about $1,860 total, Economy Classic.
- Alaska + EVA AUS → SEA → TPE → DPS, Jun 13, 7:07pm → 3:15pm +2, 31h08m, about $1,945 total, Saver + Economy Basic.
- Jun 14 had Pacific options under 35h but generally over $2,000; sub-$2k Qatar options tended to exceed 35h.

## Official risk checks

Qatar Airways travel alerts page, checked 2026-05-18:
- Reports passenger support/operational disruptions beyond Qatar's control.
- Says limited passenger flights to/from Doha are available.
- Says flights are operating within a limited safe corridor defined by Qatar Civil Aviation Authority.
- Says each flight remains subject to regulatory approvals and airspace conditions.
- Says Qatar Airways is expanding network to 150+ destinations from 16 June 2026; the Max/Theo target date of June 13 is before that expansion.
- Waiver language covered confirmed bookings with travel dates between 28 February and 15 September 2026.

Emirates travel updates page, checked 2026-05-18:
- Says Emirates is operating to 137 destinations and increasing operations.
- Relevant for Dubai/DXB and Emirates; not direct proof that Qatar/Doha/DOH is normal.

Important distinction:
- Dubai/DXB is not Doha/DOH. Do not use Emirates/Dubai recovery as proof that a Qatar/Doha itinerary is low-risk.

## Recommendation logic

Risk-adjusted recommendation for this case:
- If Max optimizes strictly for price + duration and accepts DOH airspace uncertainty: Qatar at ~$1,860 is the mathematical winner, with likely bag inclusion through Economy Classic.
- If Max optimizes for Theo/family resilience and avoiding war-adjacent airspace: prefer Alaska/EVA via SEA/TPE at ~$1,945 before bag verification, even if bags push slightly over $2,000.

## Presentation artifact workflow discovered

When Max asks for a "presearch"/comparison URL:
1. Create a mobile-first HTML table with summary cards and desktop table.
2. Include direct Kayak/Google links plus official baggage and travel-alert links.
3. Use light styling by default.
4. If phone access is needed, serve the static file locally and expose via localhost.run or Cloudflare tunnel.
5. Verify exact public URL returns the expected title/content and no tunnel interstitial.
6. Persist cleanup state under `~/.hermes/tmp-hosts/<name>/state.json` and schedule cleanup.

Artifact created in this case:
- `/Users/maxpetrusenko/Desktop/aus-to-dps-flight-options-june-2026.html`
- Temporary hosted URL was created via localhost.run and scheduled for cleanup after 48h.

## Pitfalls

- A fare being bookable is not the same as the route being operationally calm.
- A travel waiver is a risk signal, not a perk.
- OTA fares can show a large gap vs airline-direct; verify protected itinerary, fare family, baggage, ticketing agency, and refund/support terms before buying.
- For checked bags, Economy Classic on Qatar to/from the Americas is strong; mixed Alaska/EVA basic/saver fares require checkout-level baggage verification.
