# Booking a proctored certification / licensure exam

## The chain, in order (do not skip a link)

1. The **program page** (the certifying body) states exam codes, price, delivery models and the registration portal.
2. The **registration portal is rarely the vendor's scheduling site** — the candidate buys or is authorized by the program/partner portal first.
3. That purchase/authorization is what makes the vendor issue the candidate a **username + password** by email.
4. Only then does the **seat calendar** open — and it gates both delivery models identically.

Consequence for the report: walk the vendor flow anonymously as far as it goes, then state the boundary and the step that unlocks it. Do not present the login wall as the end of the search.

## What Pearson VUE exposes without a candidate session (clientCode URL pattern)

- Program page: `https://www.pearsonvue.com/us/en/<client>.html` — names the eligibility gate and the registration portal.
- Seat finder: `https://find-seats.pearsonvue.com/clients/<CLIENT>/exams` — anonymous through exam list → delivery model (`In-person at a test center` / `Online with OnVUE`) → exam details. Both delivery models end at a `Log in to schedule` control, so there is no anonymous calendar; the appointment endpoints under `api.pearsonvue.com/v1/clients/<CLIENT>/appointments/...` are session-bound and not worth reverse-engineering.
- Test centers: `https://wsr.pearsonvue.com/testtaker/find/testcenter/<CLIENT>?locale=en_US` — enter a postal code, read the table (test center name, street, city/state/ZIP, distance). Five rows render, then a `#showMore` link adds the rest; each row also offers a `Test Center Information` detail link.

## Anthropic Claude certifications (verified on the vendor + partner pages)

- Exams and price at the vendor: CCAO-F (Associate – Foundations), CCDV-F (Developer – Foundations), CCAR-F (Claude Certified Architect – Foundations) **$125 USD**, CCAR-P (Architect – Professional) **$175 USD**.
- Delivery: online proctored or Pearson test center. Validity 12 months. Multiple choice / multiple response, pass at 720 on a 100–1000 scale.
- Registration, prep courses and purchase live at the **Anthropic Partner Academy** (`anthropic-partners.skilljar.com`); the vendor page scopes certification to organizations in the **Claude Partner Network**, so an individual without partner access has to clear that before any seat exists.
- Architect – Foundations domain weights, useful as the study plan: Agentic Architecture & Orchestration 27%, Claude Code Configuration & Workflows 20%, Prompt Engineering & Structured Output 20%, Tool Design & MCP Integration 18%, Context Management & Reliability 15%.

## Reporting when the calendar is gated

- Lead with the prerequisite chain using the literal control labels, then the anonymous findings: exam list and prices, delivery models, and the nearest test centers for the user's postal code with distances.
- Offer both delivery models explicitly. At a few days' notice the online-proctored option is the realistic way to hit a named weekday; a test-center seat that soon is a coin flip, and non-vendor centers (colleges, private testing firms) carry the availability.
- Say plainly that no times can be produced until the credential exists, and name the single action that unblocks it — plus who has to take it (purchase approval, partner-org access, or a login the user must supply through the vault prompt).
- Never invent a slot, a typical lead time, or a "usually opens in a few days" estimate. Unverified seat data is worse than none here, because the user relays it to a recruiter.
