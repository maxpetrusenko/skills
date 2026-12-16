# NBIS / eApp online form filling from Notion + local SF86 bundle

Use this reference when Max asks to fill NBIS/eApp, SF86/SF85/SF85P, or similar government background-check web forms using desktop files and Notion.

## Source bundle pattern

Before touching the live form, gather the local evidence bundle and keep terminal replies privacy-light:

- `/Users/maxpetrusenko/Desktop/GovApplication/sf86_review_workbook.md` — review workbook / open conflicts / next fill targets.
- `/Users/maxpetrusenko/Desktop/sf86_life_history_source_of_truth.md` — detailed evidence ledger.
- Latest prefilled SF86 PDF if present, e.g. `/Users/maxpetrusenko/Desktop/sf86r092817-prefilled-review3.pdf`.
- Notion page `SF86 Supplemental Review - Family Employment Education Travel` if available through the API.

Use these as sources of confirmed values, not as permission to submit. If a value is marked `missing`, `conflict`, `found-not-filled`, or `needs-verifier`, do not silently enter it into the final live form unless the section is clearly a draft/review page and the value is labeled appropriately.

## Authentication boundary

NBIS/eApp redirects through DCSA ICAM. Treat that login as a hard auth boundary:

- Do not ask for or type passwords, CAC/PIV secrets, one-time codes, recovery codes, or security answers.
- If the browser is at ICAM sign-in, stop and ask Max to complete login himself, then continue only after he says he is past the login screen.
- It is fine to click public consent / government system notice buttons when the user explicitly asked to use the site, but do not click final certification/submission/signature buttons.
- After login, fill only the sections Max asked for or the clearly current section; stop before certification/submission and report what remains.

## Browser/session handling

The user may say “URL is open,” meaning the page is open in their real browser, not in Hermes' headless browser session. Check the live page you control before assuming access:

- If browser automation opens `https://eapp.nbis.mil/form/...` and gets redirected to `/login` or ICAM, the form itself is not yet accessible in that tool context.
- If needed, inspect the user's real Chrome tab titles/URLs via safe OS/browser queries, but do not attempt to drive or scrape login fields containing secrets.
- For government forms with PII, prefer deterministic field inspection and visible confirmation over autonomous browser agents.

## Fill policy

- Fill low-risk confirmed identity fields first: legal name, DOB, place of birth, sex, physical descriptors, home email, citizenship/passport/naturalization fields when source-confirmed.
- For high-stakes history sections (residences, employment, education, foreign travel, relatives, legal/security yes-no), preserve conflict notes and leave ambiguous fields blank or marked for review if the form supports it.
- Maintain a companion checklist/workbook of values entered, source, confidence, and remaining questions.
- Keep final terminal output terse and privacy-light: paths, section names, and blockers; avoid echoing SSNs, passport numbers, or certificate numbers unless Max explicitly asks.

## Verification

Before saying the online form section is done:

1. Re-read the visible form state or field values after entry.
2. Confirm no final submit/certification action was taken.
3. Summarize only completed sections and blockers.
4. If blocked at ICAM or 2FA, say so directly and wait for Max rather than trying workarounds that touch secrets.
