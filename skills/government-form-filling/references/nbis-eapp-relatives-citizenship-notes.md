# NBIS/eApp relatives + citizenship filling notes

Session-derived notes for SF-86/SF-85P-style NBIS/eApp work. Keep values redacted in reports; this file captures workflow patterns, not private data.

## Relatives section

- For foreign relatives where source confirms identity/country but not current address, use the form's `I don't know` / unknown option when available rather than inventing an address from family history or public search.
- After adding each relative, verify the row/card shows saved state before moving to the next person. If the review page is available, use it after finishing the family cluster.
- Distinguish confirmed country-level facts from unsupported city/address/DOB facts. Country of birth/citizenship may be safe while DOB/current address remains unknown.
- In the final report, summarize missing relative classes (e.g. `DOB/address for some relatives`) instead of printing names plus sensitive details unless Max explicitly asks for a review ledger.

## Citizenship / naturalization section

- For naturalized citizens, expect several distinct sources/fields that are easy to conflate:
  - current U.S. passport details,
  - prior citizenship,
  - A-number / alien registration number,
  - naturalization certificate number,
  - certificate issue date,
  - issuing office/court name and address,
  - name on the certificate,
  - basis for naturalization,
  - original date/place of entry into the U.S.
- Do not infer original U.S. entry date/place from Selective Service registration date, naturalization date, residence history, or immigration milestones unless the source explicitly states it as entry into the U.S.
- If only passport expiration is sourced, do not fabricate issue date. Leave issue date blank/for review or mark estimated only if the form allows and a sourced value exists.
- For name mismatches such as legal name vs naturalization certificate name, enter exactly what the field requests and note the mismatch as a review item instead of normalizing names globally.

## Tool-limit / interruption reporting

If the session hits a tool-call limit or live-browser interruption mid-section, the final handoff should include:

- current URL/page,
- completed sections and save/review status,
- current in-progress section,
- remaining gap classes,
- explicit statement that certification/signature/submission/payment was not touched,
- no raw passport numbers, SSNs, A-numbers, certificate numbers, DOBs, or similar identifiers.
