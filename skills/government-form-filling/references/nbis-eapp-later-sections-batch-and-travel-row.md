# NBIS/eApp later-section batch fill and travel-row pitfall

Use for SF-86/eApp sessions where the user has already confirmed defaults for later yes/no sections and the authenticated browser window may time out.

## Batchable later sections

When Max directly confirms the disqualifying/criminal/financial/substance-use defaults (for example, “all No”), later eApp sections can be advanced quickly section-by-section:

- Financial: bankruptcy, gambling, taxes, employer card abuse, credit counseling, delinquent payments, non-payment consequences.
- Substance/alcohol: illegal drugs, drug purchase, public safety position use, prescription misuse, counseling, alcohol negative impact, alcohol counseling.
- Legal/security: police/offenses, domestic violence, investigative history, clearance revocation, debarment, court actions, IT unauthorized access/manipulation, terrorism/association.

Keep the rule conservative: only apply the default after explicit user confirmation or strong source evidence. Do not generalize it to other official forms.

## Save/review cadence

- Save after each logical batch or roughly every 4 minutes in a live eApp session.
- Use the package errors/review page to verify what dropped off the incomplete list.
- Report completed section classes and remaining gap classes, not sensitive values.
- Never submit/certify/sign unless Max explicitly authorizes that exact action.

## Foreign travel blank-row pitfall

In eApp foreign travel, marking “additional travel” or moving through add/review controls can create a blank extra travel row (for example “Travel 2”). That blank row may persist in package errors even after substantive travel was saved.

Before claiming foreign travel is complete:

1. Open the foreign travel review/list page.
2. Check for blank/extra travel entries created by navigation.
3. Remove the blank entry if the UI permits it.
4. Re-open package errors to verify the foreign-travel error cleared.
5. If removal is unreliable, leave it explicitly as a manual cleanup item rather than inventing a second trip.

## Session expiry and duplicate-session recovery

NBIS/eApp can throw `duplicate-session` or bounce to the landing/instructions page if the agent opens extra tabs, direct-navigates to package review, or refreshes while another eApp tab is active.

Conservative recovery pattern:

1. List browser tabs and prefer the existing live eApp tab over opening a new one.
2. If the page says `You already have a session open`, close/switch away from the duplicate tab and continue the current session if possible.
3. If eApp returns to Okta/dashboard or the initial instructions page, re-enter through the existing dashboard/app tile, accept the consent/instructions page when shown, then select the assigned form.
4. If MFA appears, stop and let Max complete it or explicitly authorize the email-code flow. Do not claim progress while blocked on MFA.
5. After re-entry, navigate via the eApp sidebar/links where possible. Direct `goto` to `/form/package/review` may bounce back to landing; use the in-app `Review and submit > Review` path when package review matters.

## Handoff wording

For an interrupted or review-only closeout, say:

- What section classes were filled/saved.
- What the package status shows (e.g., sections complete count if visible).
- Which remaining sections/gap classes block submit.
- Any mechanical validation issue, such as a blank extra travel row.
- Whether auth/session expiry blocked final verification.
- Explicitly: “I did not submit.”
