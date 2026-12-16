# eApp Travel Reconstruction Pattern

Use when completing SF85P/SF86/eApp foreign-travel sections from mixed local records.

## Source priority
1. Reviewed/prefilled government PDFs and explicit source-of-truth Markdown ledgers.
2. Existing GBrain/Notion pages only as indices or secondary confirmation.
3. Local email cache when Gmail/API auth is unavailable, especially Apple Mail `.emlx` under `~/Library/Mail`.
4. Receipts, bookings, tour purchases, and transport confirmations as supporting presence evidence.

## Local mail mining pattern
- Search for city/country and carrier keywords: destination city, airport code, airline, hotel/tour vendor, family destination names.
- Extract itinerary dates, segments, and booking status from raw `.emlx` text.
- Cross-check for cancellation/refund/missed-connection messages before entering a travel row.
- Treat tour receipts, restaurant/hotel/Groupon purchases, or local activity confirmations as presence evidence for the place/date, but not as full trip-boundary evidence unless paired with flights or lodging.

## Confidence handling
Use three buckets before writing to the form:
- High confidence: transport/lodging/activity evidence agrees on dates and country.
- Medium confidence: presence evidence exists but entry/exit dates are inferred.
- Do not enter: only planned/cancelled/refunded travel, or conflicting evidence with no resolution.

## eApp/NBIS browser handling
- Keep to the already-authenticated tab. Extra tabs and reloads can cause duplicate-session or ICAM callback loops.
- If the portal times out or requests MFA/password again, stop form entry and ask the user to re-authenticate in the open headed browser.
- Do not claim live eApp completion unless the portal save/review page was actually reached and verified.

## Sensitive-output rules
- Never print SSNs, passport numbers, full credentials, or other government identifiers in summaries.
- Summaries should say which rows were updated, what evidence supports them, and what remains unresolved.
- If progress is blocked by missing facts, update `/Users/maxpetrusenko/Desktop/unresolved_questions.txt` with specific gaps instead of burying them in chat.

## Example row reasoning
- A flight into Moscow plus a later flight Moscow-to-Antalya supports separate Russia and Turkey rows.
- A planned train to a family city that was later refunded should not be used as a completed location unless other evidence confirms the visit.
- A broad old trip outside the reporting window can remain in a local ledger for auditability, but should not be entered unless the form or agency explicitly asks beyond the cutoff.
