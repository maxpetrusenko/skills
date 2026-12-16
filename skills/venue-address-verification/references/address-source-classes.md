# Where a hidden or conflicting venue address actually leaks

Ranked by reliability. Work down the list; stop when two independent sources agree.

## 1. Organizer's own promotional copy

Highest signal for the venue NAME and the neighborhood, weakest for the exact number.

- The blurb the user pasted, and the organizer's IG/FB post of the same event, usually name the venue ("...at <Venue> / <Alias>, a hidden oasis in <City>").
- If the copy says "exact location shared after registration / after ticket purchase", treat that as the answer for the street number and route the user to their confirmation email or text.
- A named street in that copy ("NE 145th St.") is often the closest cross-street hint, not the venue's own address line.

## 2. Press releases and brand PR

Best source for a full, verified street address. A brand or nonprofit announcing an event at a venue typically states venue + full address + date in the release body, and the text is machine-readable (`articleBody` JSON-LD often includes it).

## 3. Venue rental marketplaces

The venue itself lists here, so the property details are authoritative — though these listings usually hide the street number too ("Exact location provided after booking").

- Peerspace, Giggster, EventUp, Splacer, Tagvenue, Venue Report
- Read them for: capacity, parking notes, curfew, amenities (sauna/cold plunge/pool), and the neighborhood label (e.g. "Golden Glades" vs "North Miami") that lets you sanity-check the ZIP.

## 4. Other events at the same venue

Other promoters' ticketing pages and event listings are freer with the address than the venue's own page. Search `<venue name>` plus a different event name, or `<venue name> <ZIP>`, to surface them.

## 5. Business directories and map data

Treat as weakest — often Foursquare-derived or crowd-edited.

- MapQuest/Foursquare entries, Yelp, stayhappening, eventsmack, local aggregators
- Real estate and listing sites will happily return a house number for the same street; that confirms the numbering scheme, not the venue.

## 6. Geocoder existence check (verification step, not discovery)

```bash
curl -s -A "hermes-address-check/1.0" \
  "https://nominatim.openstreetmap.org/search?q=<house>+<street>+<city>+<state>+<zip>&format=json&addressdetails=1&limit=5"
```

- Resolves housenumbers, returns `display_name` + `lat`/`lon` + `boundingbox`.
- Business-name queries usually return `[]` because OSM POI coverage is sparse — that is not evidence an address is wrong.
- Cross-check the returned city/neighborhood in `display_name` against the venue's own description; a same-ZIP city-boundary mismatch is expected in North Miami / Miami areas.

## Conflict resolution rule

Two independent sources agreeing on a number (ideally one of them a press release or the venue's own rented-space listing) outranks a single directory entry. When the numbers disagree and nothing settles it, report the better-supported one as primary and mention the alternate in one clause.
