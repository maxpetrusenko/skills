# Route economics: monthly-only vs registered

Use to answer "is the certificate worth it?" with numbers instead of instinct. Two numbers govern everything:
**31 nights** is the licensing line, **6 months** is the tax line.

## The two routes

| | monthly-only (31-night minimum) | registered, short stays allowed |
|---|---|---|
| city Certificate of Compliance | not required, not applied for | $880 new (Fort Lauderdale), then $650/yr non-owner-occupied, due Sept 30 |
| state DBPR lodging licence | let it lapse on expiry | renew, ~$170/yr + $10 HEP fee |
| county business tax receipt | still pay it | still pay it |
| occupancy cap | none | 2 overnight guests per bedroom (3BR -> 6) |
| tax | unchanged: 6% state + 1% county surtax + 6% county TDT on any stay of 6 months or less | same |
| exposure if the line is crossed | up to $1,000/day for the ad itself | up to $1,000/day for an expired certificate |

The county business tax receipt is the piece that does **not** switch off with the long-stay route: counties
require one of anyone doing business there, the renewal window runs July 1 to September 30, and a 25% penalty
attaches after October 1.

## Nights-to-breakeven against a monthly booking

Anchor on achieved monthly gross, not list price. Worked example: $5,170.10 for 30 nights = $172.34/night, so
31 nights is about $5,342.

| nightly rate | nights to match $5,342 | share of a 31-night month |
|---|---|---|
| $200 | 26.7 | 86% |
| $213 | 25.1 | 81% |
| $250 | 21.4 | 69% |
| $300 | 17.8 | 57% |
| $325 | 16.4 | 53% |
| $391 | 13.7 | 44% |

`nights_needed = monthly_gross / nightly_rate`, plus the amortized fee ($1,060 year one is about $88/month;
$830/yr after is about $69/month). Roughly 20 nights a month at $275-$300 is where the registered route starts
winning against a $5,342 monthly booking.

## Free market-data sources

- AirDNA: ADR, occupancy, revenue per listing, active-supply trend.
- Airbtics: revenue per listing, nightly rate, occupancy, listing counts with 1Y/3Y deltas.
- AirROI: revenue, nightly rate, occupancy.

Vendors conflict on supply direction in the same market; they usually agree on occupancy. Occupancy flat with
rate and revenue per listing up ~17% is a **tightening** market, not growing demand - correct that reading
explicitly when someone predicts demand will explode.

## Why refusing the fee is a bet that everyone else refuses too

- Registered certificates versus active listings gives the compliance gap: in Fort Lauderdale about 1,200-1,500
  registered against about 4,300 listings, i.e. roughly **69% unregistered**, with about **13% a year** caught.
- If that pool is squeezed out, the nights it served do not vanish; some go to hotels, some to other
  jurisdictions, and a share is recaptured by remaining listed units. Each 10% of displaced nights recaptured by
  a small registered cohort is worth roughly +13 occupancy points, and occupancy above ~70% normally drags rate
  up 10-20%.
- The flip side is the risk to any long-stay host: the opt-outs pile into the monthly pool. Deepening the
  monthly discount by 10 / 20 / 30 points costs about $660 / $1,320 / $1,980 a month on a 31-night stay. Watch
  the rate a 31-night booking actually clears.

## Ranked ways owners actually get caught

1. **A neighbour.** A complaint with an address and photos to the city's vacation-rental inbox or hotline.
   Dominant by a wide margin and not engineerable away.
2. **The registration vendor's listing sweep** against the certificate registry. Advertising-based, so it works
   with zero bookings.
3. **Licence cross-checks.** State lodging licence registers are public and address-keyed; a state licence at an
   address with no local certificate is a standing flag.
4. **Certificate-expiry tracking** - only bites once a certificate exists.
5. **Tax filings trigger nothing.** Revenue delinquencies and local licensing are separate worlds.
