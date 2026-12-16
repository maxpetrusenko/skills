---
name: school-applications
description: Use when helping Max research, choose, or complete school/daycare/child program applications, especially when eligibility depends on age cutoffs, portals, lotteries, deadlines, or separate K/Pre-K application paths.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [school, applications, family-admin, portals, deadlines]
    related_skills: [data-research, gstack, google-workspace]
---

# School Applications

## Overview

Use this skill for school, daycare, camp, magnet, lottery, and child-program application work. The job is to reduce Max's admin load: verify the official path, find the real deadline, distinguish program tracks, and guide the portal/form without exposing sensitive student data.

School sites are often stale and split across district pages, school pages, PDFs, Microsoft/Google forms, and parent portals. Do not assume the most obvious page is the right application. Verify by program type and child eligibility.

## When to Use

Use when Max asks:

- how to apply to a school, preschool, daycare, camp, magnet, lottery, or student program
- whether an application is still open or when it closes
- why a parent portal does not show an application option
- to open a headed browser and walk through a school application form
- to check student eligibility by birthday, grade, residency, sibling status, military priority, or current enrollment
- to compare K-12 magnet/public application paths versus Pre-K/private/fee-based paths

Do not use for college admissions essays or job/career applications. Use a career/education-specific skill for that if one exists.

## Workflow

1. Identify the exact program and year.
   - School name, district, program track, school year.
   - Child birthday and target grade/age group.
   - Whether the child already has a student ID and portal access.

2. Search official sources first.
   - School page.
   - District application / school choice / enrollment page.
   - Important dates/deadlines page.
   - Parent portal help page.
   - Linked Microsoft/Google forms or PDFs.

3. Compute eligibility with a tool.
   - Use Python or terminal for age/date math.
   - Check the official cutoff date, usually “age by September 1” for Florida school years.
   - State the result plainly: eligible/not eligible for this track and why.

4. Separate application tracks.
   - K-12 magnet or public-school choice may live in a district parent portal.
   - Pre-K, VPK, fee-based, daycare, or lottery programs may use a completely separate form.
   - If the portal does not show the option, verify whether the student is simply ineligible for that grade/track before treating it as a technical issue.
   - If the portal’s projected grade conflicts with age-cutoff math, treat it as a data-quality risk. Do not submit the portal application until the school/district confirms or corrects the grade pool.

5. Use headed browser when Max asks or when portal navigation is the blocker.
   - Open the official page only.
   - Do not ask Max to re-explain what can be inspected.
   - Do not submit forms or enter sensitive data unless Max explicitly directs it in the live session.
   - You can fill low-risk factual fields and save non-final sections when Max has provided/authorized the values, but stop before legal initials, signatures, payment/tuition acknowledgements, consent attestations, and final submission unless Max explicitly authorizes that exact act.
   - You can click non-submitting navigation like “Start now” to reveal questions.

6. Give a field-level cheat sheet.
   - Name each required field.
   - Provide known safe values, such as computed age or birthdate format.
   - Mark unknown fields for Max to fill.
   - Warn about fees, tuition, lottery, non-refundable charges, and transportation limits.

7. Preserve privacy.
   - Do not echo full student IDs, birthdays, addresses, or portal credentials unless necessary.
   - If Max provides a student ID in the chat, do not repeat it back in the final answer.
   - Use sensitive data only inside official portals/forms.
   - For parent-account creation, do not invent parent date of birth, race/ethnicity, contact preferences, or passwords. Ask Max for those, or generate a password only if he explicitly authorizes it and specifies where to save it.
   - If you need to leave durable handoff state, prefer the relevant private brain/Notion page. If appending page content is blocked by integration permissions, add a concise page comment instead; do not paste credentials into the chat unless Max explicitly asks.

8. Audit existing application status when asked “did we apply?”
   - Separate each track before answering: private inquiry/application, district VPK/Pre-K portal, Focus K-12 magnet/reassignment/Nova, school-hosted Pre-K lottery form, and state VPK certificate.
   - Search session history plus durable context, and check remote mini/maxiclaw sessions when browser/application work likely happened there.
   - Check local email for private-school inquiries or submitted forms; distinguish tour/enrollment inquiry from completed application.
   - Treat a filled/parked browser form as **not submitted** unless there is confirmation/status evidence.
   - Answer as a compact ledger: school/program, yes/no/partial, evidence, and next action.
   - See `references/application-status-audit.md` for the field-tested cross-host/status audit pattern.

9. Stop cleanly at legal/financial boundaries.
   - School portals often mix factual admin sections with legal attestations and tuition agreements.
   - It is acceptable to inspect, start applications, select a school, and save non-final factual sections when values are known.
   - Stop before parent initials/signatures, consent-to-screening attestations, tuition/fee agreements, and final `Submit Application` unless Max gives explicit live authorization naming the action.
   - Report exact current status, selected school/program, completed sections, remaining sections, and the authorization sentence Max can reply with if he wants you to continue.

10. Research VPK providers for cheap/high-quality Pre-K4.
   - Start with the local Early Learning Coalition VPK page and current provider list/PDF; this is the authoritative participation source.
   - Cross-check candidates in Florida Early Learning Provider Listing and DCF CARES public search for licensing, VPK flag, School Readiness, Gold Seal, hours, capacity, VPK composite score, and recent inspection pattern.
   - Rank by cost path first: public/BCPS full-day or waitlist > private VPK certificate + low wraparound > private non-VPK. Quality filters: clean recent inspections, Gold Seal/School Readiness, VPK score, commute, hours, curriculum.
   - If a provider has recent violations but otherwise looks promising, inspect/download the specific inspection report before strongly recommending it.
   - For Fort Lauderdale/33315, see `references/fort-lauderdale-vpk-provider-research-2026-27.md` for reusable commands and shortlist.

## Browser Guidance

When using gstack for headed assistance:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" connect
"$B" goto '<official application URL>'
"$B" focus
"$B" snapshot -i
"$B" text
```

Use `snapshot -i` to identify fields and non-submit controls. It is OK to click a “Start now” button to reveal the application questions. Stop before `Submit` unless Max explicitly authorizes submission.

For Microsoft Forms or similar React-heavy forms, verify radio/check state when the accessibility snapshot looks stale or clicks do not visibly stick:

```js
[...document.querySelectorAll('input[type=radio]')]
  .map((r,i)=>({i, name:r.name, value:r.value, checked:r.checked, text:r.closest('label')?.innerText}))
```

If a DOM click is required, dispatch `change` and re-read state before proceeding. Do not treat a visual/snapshot guess as verified form state.

## Known References

- `references/broward-vsy-2026-27.md` captures the May 2026 Virginia Shuman Young Montessori / Broward School Choice split between K-5 magnet in Focus and fee-based Pre-K form.
- `references/broward-bcps-vpk-portal-2026-27.md` captures BCPS 2026-27 VPK/Pre-K portal sequence, account-creation fields, documents, and candidate Fort Lauderdale backup schools.
- `references/application-status-audit.md` captures the cross-track audit pattern for answering “did we apply?” across session history, mini browser sessions, Notion/GBrain, email, and portal evidence.
- `references/fort-lauderdale-application-status-2026-05-14.md` captures the IMS/VSY/Bayview status audit: IMS inquiry vs application, VSY Pre-K Microsoft Form prepared-but-not-submitted, and BCPS Bayview submitted/waitlisted evidence.
- `references/fort-lauderdale-vpk-provider-research-2026-27.md` captures the VPK provider research pattern for Max's area: ELC Broward provider PDFs, Florida Early Learning JSON endpoint, DCF CARES public API/search, ranking heuristics, and the May 2026 shortlist.

## Common Pitfalls

1. Confusing K-5 magnet applications with Pre-K forms. These can be different systems even for the same school.
2. Treating “I do not see how to apply” as a portal bug before checking age cutoff and grade eligibility.
3. Trusting a school page with stale date copy. Cross-check the district dates page and application page.
4. Repeating sensitive student IDs in chat. Acknowledge that the user has it, but do not echo it.
5. Submitting an application, entering parent initials/signatures, accepting tuition/payment terms, or consenting to evaluations/screenings without explicit live authorization.
6. Missing the time of day on deadlines. Many school-choice windows close at a specific hour, not midnight.
7. Treating a private-school contact/enrollment page title as proof of an application path. Inspect the actual fields/actions and search for confirmation; `inquiry`, `tour request`, and `request packet` are not the same as `application submitted`.
8. Trusting stale browser accessibility snapshots on Microsoft Forms after radio clicks. Verify DOM `checked` state before finalizing or submitting.

## Verification Checklist

- [ ] Official school and district pages checked.
- [ ] Deadline and time verified from an official source.
- [ ] Child eligibility computed with a tool using the official cutoff date.
- [ ] Correct application track identified: K-12 portal vs Pre-K/form/other.
- [ ] Any browser navigation stopped before final submission unless authorized.
- [ ] Final answer includes direct official links and field-level next steps.
