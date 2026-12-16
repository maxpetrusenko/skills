# SF86 / living-history source-of-truth in Notion

Use this reference when Max asks to reconstruct residences, leases, dates, or SF86/background-check life history into Notion.

## Durable workflow

1. Keep a local Markdown workbook as the authoritative evidence ledger before/alongside Notion.
   - Record value/date range, evidence source, confidence, conflicts, and what is still missing.
   - Do not let the Notion DB become the only copy; Notion properties are concise and lose nuance.

2. Prefer source documents over notes/emails for exact dates.
   - Lease/closing/legal PDFs beat Gmail snippets and Notion notes.
   - Gmail is corroboration and discovery, especially for message dates, subjects, and attachments.
   - If source docs and Gmail disagree, preserve the conflict instead of silently resolving it.

3. For each residence DB row, include at minimum:
   - Residence/title
   - Address
   - Date range property with exact dates when known
   - Start and End month/year text fields for SF86 review
   - Type: Owned, Rented, Student housing/dorm, Rented / lease-supported, etc.
   - Confidence
   - Status
   - Evidence summary
   - Local docs path(s)
   - Gmail evidence/search query
   - Missing / TODO
   - Ready for SF86 checkbox

4. For SF86 residences, every row still needs a verifier/contact before treating it as complete.
   - Name, phone/email, relationship, and address if known.

## Notion token patterns

When Max supplies a temporary Notion token inline and asks to use it once:

- Use the token only in a process environment variable, not in a committed/persistent script.
- Accept labels like `notion_token_api_mcp:ntn_...` by stripping the prefix before `:`.
- Do not store the token in `.env`, memory, Markdown, Notion, or persistent scripts.
- If creating a temporary script, delete it after use.
- Verify the created database/page by reading it back with the same token or Notion MCP if available.

When Max explicitly asks to persist a Notion write token in Doppler for this Mac/workflow:

- Store the secret name as `NOTION_TOKEN_API_MCP` in Doppler project/config `api_keys/dev` unless he names another target.
- Use stdin or an env var to set it; never pass the raw `ntn_...` token in a shell command argument, Markdown file, memory entry, or final reply.
- Verify without printing the secret: check presence, length/prefix, or equality to the supplied value inside a local script.
- Be precise in the final reply: Doppler is cloud-backed, so changing only `api_keys/dev` from this Mac limits the config touched but does not make the secret physically “only on this Mac.”

## Updating an existing residence DB

If a `Living History / Residences` database already exists:

- Retrieve/query it with the same token that created it before assuming the Hermes Notion MCP can see it; another integration may get `restricted_resource` or `object_not_found`.
- Match rows by stable address substrings (`700 Euclid`, `345 Michigan`, `Ardentech`/`42`, `Villa Torino`/`328 N Market`/`29 W Julian`, `1559 Michigan`, `805 NE 6`, `917 SW 18`) rather than current title text, because titles may contain stale conflict notes.
- Patch existing rows instead of creating duplicates. Update title/address, Start, End, Date range, Type, Confidence, Status, Evidence, Local docs, Gmail evidence, Missing/TODO, and keep `Ready for SF86` false until verifiers and high-risk confirmations are done.
- Verify by querying rows back and printing only privacy-light fields: row count, titles, date ranges, and statuses.

## NBIS/eApp browser-session pitfall

If Max says the NBIS/eApp URL is already open, treat that as a live authenticated browser handoff, not just a URL to open in a fresh tool browser.

Recommended sequence:

1. Check active headed/browser sessions first, especially `gstack browse` / `browse.sh` status and the user's visible Chrome/Brave/Safari tabs.
2. If a gstack headed session is already on `https://eapp.nbis.mil/form/...`, use it directly (`snapshot -i`, `fill`, `click`) so Max sees progress in the open window.
3. Do not start in a separate headless browser unless there is no active session. Fresh headless navigation will hit DCSA ICAM login and waste time.
4. Never type passwords, 2FA, CAC/PIV flows, or final certification/submission. Ask Max to handle auth/signature gates, then resume filling confirmed fields.
5. Before using low-level DOM inspection, prefer visible `snapshot -i` / form-field refs. Some command guards may deny raw JS/DOM inspection on sensitive government forms; that should not stop ref-based form filling.

## Cross-source harvesting pattern

For SF86/background-check work, do not stop at Notion page search. Build the workbook from multiple source lanes and label provenance per value:

- Notion family tree pages are good relationship indexes, not complete SF86 relative records. Extract spouse/child/parent/sibling candidates and links, then ask only for missing SF86 fields: Latin legal spelling, DOB, birthplace, citizenship, current address, employer/status, and contact details where required.
- Gmail is strong for dated evidence and attachments. Search by exact subject fragments and likely senders (for example certificate/congratulations, flight/itinerary/booking/check-in, lease/address terms), extract attachments locally, and record Gmail message IDs plus attachment filenames in the workbook.
- LinkedIn/profile exports are acceptable seeds for employment and education month/year ranges, but still require employer address, supervisor/contact, reason-left, and discipline/fired yes-no before Section 13 is complete.
- Travel Plans databases and Notion trip notes are only seeds for foreign travel. Normalize into the SF86 table by country/city, departure date, return date, purpose, who paid/sponsored, and source. Keep a separate travel working file until email itineraries/attachments confirm dates.
- Local government/source PDFs beat Notion prose for legal identifiers and exact dates. If a local image/PDF conflicts with Notion, fill from the source document only after extraction/round-trip verification and keep the conflict note.

## Correction propagation checklist

When Max corrects an SF86/living-history fact, propagate it everywhere in the working bundle before replying:

1. Patch the human review workbook (`sf86_review_workbook.md`) so the review checklist no longer repeats the bad fact.
2. Patch the source ledger (`sf86_life_history_source_of_truth.md`) so evidence/status and remaining questions reflect the correction.
3. Patch the Notion sync/update script if the corrected fact is encoded in `LIVING_HISTORY` or similar source data.
4. Patch the existing Notion DB rows by stable address key rather than creating duplicates.
5. If the correction removes or changes a field already written into the PDF draft, create a new numbered draft (`review3`, `review4`, etc.), clear/update the actual AcroForm field, then round-trip verify `get_fields()` shows the intended value.
6. Run a final privacy-light grep/check for stale strings in the local markdown/scripts before saying it is fixed. Do not print secrets, SSNs, passport numbers, or phone numbers in the terminal reply unless Max asks.

Useful distinction: if a residence row is superseded by Max's correction but still has evidence value, keep it as `Evidence only / superseded` rather than deleting the evidence. Future reconstruction can then see why it should not be filled as an active SF86 residence.

Session pattern captured: Max corrected the 42/Ardentech residence to start by 2018-06-19 after piscine and continue until Villa Torino. That superseded 345 Michigan as an active residence but did not make the 345 lease useless; it became supporting/related evidence only.

## Notion API compatibility pitfall

The newer Hermes Notion MCP may use `2025-09-03` data-source endpoints, but direct Notion database creation with older `/v1/databases` and `Notion-Version: 2022-06-28` is still useful for simple DB creation.

Observed pattern:
- `POST /v1/databases` with parent `{page_id}` can create a database under a Docs page.
- Existing Notion MCP tied to a different integration may not be able to query that DB afterward (`object_not_found` / not shared with that integration). That does not mean creation failed.
- Verify using the same token or retrieve a created row/page ID.

## Lease-backed residence caveat

If a lease proves address and date range but Max is not listed as a tenant:

- Mark confidence as high for lease dates but not fully SF86-ready.
- Add a caveat: needs occupancy confirmation / subtenant / household member clarification.
- Do not treat the lease alone as proof of legal tenancy.

Session example: 345 Michigan Ave Unit 35 lease showed 2018-09-07 to 2019-07-06 and Gmail corroborated the lease emails, but listed tenants were not Max, so it should remain `High for lease dates; needs occupancy confirmation` until Max confirms occupancy status.

## Date-boundary and conflict handling

When Max says two residences were adjacent and should not overlap:

- Anchor the source-document residence first (e.g. lease start date).
- Set the prior residence end to the day before the next confirmed start if Max says they were only 1–2 days apart.
- Label this as a working non-overlap boundary, not as independently proven move-out evidence.
- If the task is SF86, clip very old starts to the 10-year window while preserving that evidence indicates the residence may have started earlier.

When Gmail/source documents conflict with Max's recalled unit number:

- Keep both in the title/address field, e.g. `Apt 301? / Gmail evidence says Apt 303`.
- Search exact variants (`"700 EUCLID AVE APT 301"`, `"700 EUCLID AVE APT 303"`) before resolving.
- Do not silently override Max's recollection with bank/shipping docs; mark the row as a unit conflict requiring confirmation.

## User correction: continuous occupancy beats stale lease doubt

If Max confirms he lived continuously at an address between two residences, update notes/status to remove "mailing residue?" doubts. Old lease expiration only means lease provenance is incomplete, not that occupancy is doubtful. Record possible unleased/renewal periods as optional provenance work unless exact lease terms are required.