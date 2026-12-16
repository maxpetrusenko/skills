# South Florida resident parking renewal workflow

Use this reference when Max asks to find/apply/renew resident parking programs across Miami Beach, Hollywood, Fort Lauderdale, Hallandale, or similar city parking portals.

## Session-proven pattern

1. Search mail first for authoritative history:
   - city sender domains and parking-specific senders
   - `resident parking`, `residential parking`, `parking permit`, `resident rate`, `permit expires`, `purchase confirmation`
   - city names plus plate fragments only when needed
2. For each candidate email, inspect metadata/snippet before assuming relevance. City names like “Hollywood” produce noisy property/news/receipt hits.
3. Search local docs and Notion mirrors in parallel:
   - `~/Documents` filename search for city/address/lease terms
   - Notion local mirror under `/Users/maxpetrusenko/Desktop/Projects/max/living-knowledgebase/raw/notion-live` when live Notion/API search misses attachments/child pages
   - Spotlight can find document content where ripgrep cannot, especially scanned PDFs indexed by macOS.
4. Verify candidate leases/docs with minimal OCR/vision. Report document type, address match, date/term, and path; do not echo unnecessary PII.
5. Classify docs against the exact city’s accepted list. Nearby-city proof is not interchangeable: Hallandale proof is not Hollywood proof; Fort Lauderdale proof is not Miami Beach proof.
6. Stage candidate packets under `~/Documents/Max/Car/<program-or-city>/` using symlinks to source docs plus a README. Avoid duplicating sensitive docs unless the user needs an upload bundle.
7. For annual programs, create recurring cron reminders that:
   - re-check current city requirements/pages,
   - search Gmail for recent renewal/expiration confirmations,
   - inspect the staging folder,
   - report due status and missing fresh documents,
   - do not submit/pay/upload without same-session approval.

## South Florida examples from May 2026

### Miami Beach Residential Parking Program

Pages:
- `https://www.miamibeachfl.gov/city-hall/parking/residents-only/resident-parking-discounts/`
- Portal: `https://parking.miamibeachfl.gov/portal/`

Requirements observed:
- valid Florida photo ID
- valid Florida vehicle registration
- proof of Miami Beach residency, such as utility/cell bill, mortgage statement, property tax statement, or fully executed residential lease greater than six months
- program emails may come from `ResidentialParkingPermits@miamibeachfl.gov`

Pitfall:
- Prior purchase confirmations and “expires soon” emails establish history, but not current active status. Search for post-expiration purchase confirmations before saying it was renewed.
- Address must match Miami Beach zone/program expectations; documents with a current Fort Lauderdale address may not work for Miami Beach.

### Hollywood Resident Meter Rate / Parking Permits

Pages:
- `https://www.hollywoodfl.org/1043/Resident-Meter-Rate`
- `https://www.hollywoodfl.org/284/Parking-Permits`
- Portal: `https://hollywood.gtechna.net/permit-portal/`

Requirements observed:
- annual registration
- valid driver license
- valid vehicle registration
- one accepted proof of residency: City of Hollywood water bill, voter registration card, property tax bill, or notarized lease six months or longer
- select “Resident Meter Rate” to avoid the wrong paid permit flow

Pitfall:
- Search results for “Hollywood” are extremely noisy: ParkMobile receipts, property emails, campaign emails, and unrelated immigration packets. Prefer `parkingdivision@hollywoodfl.org`, GTechna portal terms, and exact phrase `Resident Meter Rate`.
- Hallandale Beach leases do not satisfy Hollywood residency unless the eligible address is actually in Hollywood.

### Hallandale lease lookup

If Max says “801 Hallandale,” also search for nearby known/possible variants like `805 NE 6th St`, because old leases may be remembered approximately. Verify the actual address before using it for an application.
