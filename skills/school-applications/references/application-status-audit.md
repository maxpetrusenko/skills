# School application status audit pattern

Captured from a May 2026 "did we apply?" check across local + mini state.

## Use when

Max asks whether a child was already applied to a school/program, especially when there are multiple nearby tracks: private school inquiry, district VPK/Pre-K portal, Focus magnet/school-choice application, state VPK certificate, and separate school-hosted Microsoft/Google forms.

## Audit order

1. Separate the tracks before answering.
   - Private school admissions/inquiry.
   - District VPK/Pre-K portal application.
   - Focus K-12 magnet/reassignment/Nova application.
   - School-hosted Pre-K lottery form.
   - State VPK certificate / Early Learning Coalition application.

2. Search durable context.
   - `session_search` for school names, portal URLs, status words, and confirmation phrases.
   - Loaded skill references for prior official-source notes.
   - Private brain/Notion raw pages for confirmation numbers or copied portal text.

3. Check remote mini/maxiclaw when Max says to, or when browser work likely happened there.
   - Search mini `~/.hermes/sessions` for portal URLs, school names, `Submitted`, `Wait Listed`, `Thank you`, `confirmation`, `vpkparentportal`.
   - Extract assistant final/status messages plus nearby tool output, not only summaries.
   - Treat a browser-prepared but unsubmitted form as **not applied**.

4. Check email for private-school applications/inquiries.
   - Search local Mail for school name, admissions email, form names, replies, and attachments.
   - Distinguish an inquiry/tour request from a completed application/enrollment form.
   - Search for follow-up sent mail or completed-form attachments before saying a private application was submitted.

5. Answer in a ledger.
   - `School/program: yes/no/partial`.
   - Evidence: confirmation number/status/page text/email date.
   - Boundary: `opened`, `prepared`, `submitted`, `waitlisted`, `inquiry only`.
   - Next action if any: e.g. email portal office to change school preference.

## Evidence examples from this session

- State VPK certificate path: submitted; Notion/GBrain contained confirmation text and a confirmation number.
- BCPS VPK/Pre-K portal: submitted for Bayview Elementary, status `Wait Listed`; portal text said submitted apps cannot be edited and school changes require emailing `vpkparentportal@browardschools.com`.
- VSY Focus magnet: prepared in browser but not submitted because a required field was unresolved and the projected-grade/age lane was risky.
- VSY Pre-K Microsoft Form: opened/inspected; no submission proof found, so status is not applied unless later evidence appears.
- International Montessori School of Fort Lauderdale: email inquiry and school reply found; no completed enrollment/application submission found.

## Pitfalls

- Do not collapse `VPK submitted` into `VSY applied`; state VPK certificate, BCPS VPK school selection, and VSY Pre-K lottery are separate.
- Do not count a portal page parked on a filled form as applied unless a confirmation/status page proves submission.
- Do not count a private school tour request as an application.
- Do not repeat full student IDs or sensitive child data in the final; cite the portal/status without exposing identifiers.
