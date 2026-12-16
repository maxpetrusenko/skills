---
name: venue-address-verification
description: "Use when an event page hides its venue address."
version: 1.0.0
metadata:
  hermes:
    tags: [venues, addresses, events, geocoding, nominatim, evidence, location]
    category: research
    requires_toolsets: [terminal, web_search, web_extract]
---

# Venue Address Verification

## Overview

Resolving the real physical location behind an event, ticket page, or venue listing — including the common case where the host deliberately withholds the address until registration. The deliverable is a venue name plus an address the user can navigate to, with an honest evidence label.

For nearby POIs, routing, travel times, and general geocoding, use the `maps` skill. This skill is specifically about the obscured-or-conflicting-address case.

## When to Use

- User pastes an event invite / ticket link / Meetup / Partiful page and asks for the address.
- Two sources give different street numbers for the same venue.
- A private or home venue (sanctuary, retreat property, backyard studio) keeps its address off the public listing.
- User is deciding whether to attend and needs to know where it actually is.

## Procedure

1. **Extract the primary page, but read it for the VENUE NAME, not the address.**
   Ticket platforms (TicketStripe, Partiful, Eventbrite, Luma, Meetup) render the location line client-side or suppress it pre-purchase, so the extracted body is marketing copy only. An address missing from the ticket page is normal, not a dead end.
   The promotional blurb the user pasted — or the organizer's own IG/FB post — usually names the venue even when the ticket page strips it. Find that name first.

2. **Pivot off the venue name.** Search `"<venue name>" <city>`, `"<venue name>" <event name>`, and `"<venue name>" address`.
   Event-aggregator mirrors and organizer social posts surface street hints in the search-result SNIPPET even when the underlying page is login-walled. Snippets are leads, not evidence.

3. **Prefer venue-stable sources over event-page sources** (ranked list and query patterns in `references/address-source-classes.md`): venue rental marketplaces, press releases, other events hosted at the same venue, business directories, geocoder house-number lookups.

4. **Expect conflicts and don't silently pick one.** The same venue routinely appears with different house numbers on the same street across different directories. Resolve by:
   - Consistency count — a number that appears in two independent listings (e.g. a ticketing page *and* a press release) beats a single Foursquare-derived directory entry.
   - Existence check — confirm the candidate house number resolves in the right ZIP before reporting it.

5. **Geocode the candidate address** (house-number level, OSM/Nominatim, no API key):
   ```bash
   curl -s -A "hermes-address-check/1.0" \
     "https://nominatim.openstreetmap.org/search?q=14560+NE+3rd+Ct+Miami+FL+33161&format=json&addressdetails=1&limit=5"
   ```
   Returns `display_name`, `lat`/`lon`, `boundingbox`. Always send a real User-Agent and stay near 1 req/s (ToS).
   Query the STREET ADDRESS, not the business name — OSM's housenumber coverage is good while business-POI coverage is sparse, so a venue-name query returning `[]` proves nothing.

6. **Report with an explicit evidence label.** Distinguish "publicly listed address (unconfirmed by host)" from "confirmed by host". When the organizer's own copy says the exact location is shared after registration or ticket purchase, say that plainly and point the user at their purchase confirmation email/text; that is the authoritative source, and a directory-derived number must never be presented as it.

## Answer Shape

Plain text, short, no markdown headers in the CLI. Venue name / human name → addressed street line with ZIP and coordinates when navigation matters → one-line caveat plus the action to take (check the confirmation email, arrive before doors close).

Lead with the venue and address. Never narrate the search method or list the sources you tried, and never open with "the page doesn't show the address".

## Pitfalls

- A numbered street in promo copy ("NE 145th St.") is a neighborhood hint, not the venue's own address — a numbered street and a numbered court in the same area are different roads. Verify with the geocoder instead of promoting the promo line to an address.
- Scraper-fed mirrors (momentsapp-type aggregators, eventprism, stayhappening) republish mangled copy. Use them to discover a candidate, never as the citation.
- House numbers on one court can straddle a city boundary (Miami vs North Miami) inside a single ZIP, and trailer-park/renamed streets make directories disagree. Always give ZIP + geocoder-confirmed coordinates so navigation works regardless of the mailing-city label.
- Private/home venues withhold the address on purpose. "Exact address shared after booking" is the correct final answer, not an obstacle to defeat with scraped data.
- When two candidate numbers both geocode, report the stronger one as primary and note the alternate in one clause; do not present the ambiguity as a settled address.

See `references/address-source-classes.md` for the ranked list of where hidden addresses leak and the geocoder conflict-resolution rule.

## Verification Checklist

- [ ] Venue identified by name, not just the event title.
- [ ] Candidate address geocoded or otherwise confirmed at house-number level.
- [ ] Conflicting numbers reconciled by evidence, or both surfaced.
- [ ] Evidence label attached; withheld-address case routed to the purchase confirmation.
- [ ] Answer leads with venue + address in plain CLI text.
