# NBIS/eApp foreign travel date consolidation

Use when filling SF85/SF86/eApp foreign travel from scattered Desktop files, Notion exports/pages, and Gmail receipts.

## Pattern

1. Build a dated working list before touching the live travel form.
   - Put the file under a task folder on Desktop, e.g. `~/Desktop/GovApplication/sf86_foreign_travel_dated_entries_YYYY-MM-DD.md`.
   - Split entries into `READY` and `HOLD` sections.
   - `READY` means every field needed by eApp is backed by a durable source: country/city, entry date, exit date, approximate purpose, and source note.
   - `HOLD` means there is evidence of a plan or partial travel record, but route, country split, actual occurrence, or exit date is uncertain.

2. Cross-check sources in this order:
   - Filled local PDF / source-of-truth markdown / prior application exports.
   - Gmail/receipt data for exact dates and actual occurrence.
   - Local Notion exports and Notion API reads for trip notes, reservations, and family/travel context.
   - Browser/website research only to clarify public facts, not personal travel occurrence.

3. Do not enter planned trips as actual travel.
   - Notion page titles like “Bali 2025,” “Egypt,” or “Honduras” are only candidates until corroborated by tickets, lodging, passport stamps, calendar, or Max confirmation.
   - If an itinerary spans multiple countries and the split is unclear, hold the whole cluster or split only the confirmed legs.

4. Keep a compact unresolved-questions ledger.
   - For Max’s NBIS/eApp work, use `/Users/maxpetrusenko/Desktop/unresolved_questions.txt` when missing data blocks progress.
   - Group blockers by field cluster: exact exit date, country split, actual-vs-planned trip, verifier/contact details.
   - Ask Max only the minimum confirmation needed to move a `HOLD` item to `READY`.
   - If Max remembers a country/trip during live form work but only gives a year or loose phrase (for example “Russia 2019 to see parents” or “Turkey around 2020”), add it to the dated travel ledger as `HOLD` and to `unresolved_questions.txt`; do not invent month/year ranges just to make eApp accept a row.

5. If Notion write-back fails due to permissions, keep the local working list authoritative and tell Max the concrete permission fix.
   - The durable lesson is not “Notion is broken”; it is “continue with the local evidence ledger, then write back once the database/page is shared with the integration.”
   - Never let Notion write access block live form progress when the local evidence file is complete.

## Ready-entry shape

For each ready trip, record:

- Country / city or region
- Date from / date to
- Purpose category, if known
- Source evidence, e.g. Gmail receipt, PDF row, Notion reservation page, or Max confirmation
- Any caveat that should affect eApp wording

## Final-report discipline

When reporting travel consolidation, list only non-sensitive travel ranges and remaining gap classes. Do not print passport numbers, SSNs, certificate numbers, full credential-like values, or irrelevant personal identifiers.
