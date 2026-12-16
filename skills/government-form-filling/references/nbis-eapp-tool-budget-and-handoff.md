# NBIS/eApp tool-budget and interruption handoff

When working inside a live NBIS/eApp session, tool-call budget can become the hard stop before the form is done. Treat the budget as an operational risk, not just a chat limitation.

## Pattern

- Prioritize high-confidence field entry and Save before long research or verbose inspection.
- When navigating to a new section, take one compact snapshot, identify mechanical required fields, fill only confirmed answers, then save.
- Avoid dumping long snapshots unless you need exact refs; use focused page inspection where possible.
- If the session is interrupted or the tool-call ceiling is reached, produce a handoff that includes:
  - exact current URL / section;
  - what was saved or recently autosaved;
  - confirmed fields filled/observed, with sensitive values redacted;
  - one or two next clicks/fields to handle first;
  - substantive blockers separated from mechanical validation gaps.

## Mechanical-vs-substantive distinction

In relationship sections, a single unselected yes/no can block review even when all biographical data is present. Example class: “Do you have a person from whom you are divorced/dissolved, annulled, or widowed to report?” may remain unset after spouse data is filled. If the source/direct confirmation supports “No,” fill it and save; otherwise flag as a compact Max question.

## Reporting discipline

Do not claim the whole section is complete from a partially inspected page. Say “observed filled” or “recently saved” unless review/error output verifies completion. Never print SSNs, passport/document numbers, full DOB/phone clusters, or other credential-like values in the final handoff.
