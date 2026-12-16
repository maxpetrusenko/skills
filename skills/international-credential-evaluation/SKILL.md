---
name: international-credential-evaluation
description: NACES/AICE foreign credential evaluation for US admissions.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [credential-evaluation, naces, ece, wes, transcript, wgu, international]
    related_skills: [web-search-stack, remote-browser-cdp, notion]
---

# International Credential Evaluation (NACES/AICE course-by-course)

## When to Use
- User's foreign (non-US) degree/transcript must be evaluated for US university admission, transfer credit, employment, or licensing.
- WGU / US grad school dashboards show "International Institution — needs NACES or AICE evaluation".
- Any "request course-by-course evaluation in English sent to <school email>" instruction.

## Core Model
- NACES (naces.org) / AICE members are the accepted evaluators (WES, ECE, SpanTran, IEE, etc.). School says "NACES -or- AICE" → any member works.
- Report types: **Course-by-Course** (credits + grades + GPA + upper-level ID — what universities want) vs Document-by-Document (just equivalence). Course-by-course costs more (~$150-350).
- Evaluator sends the report to the institution (electronic delivery preferred); the applicant does NOT forward it.
- Standard turnaround ~2-5 weeks after ALL docs received; rush (5 business days) ~$90 extra. School dashboards often show a scary "6-12 weeks" estimate — that's worst case, not the evaluator's real time.

## Agency Picks (verified Aug 2026)
- **ECE (ece.org)** — NACES charter member, ~$195 course-by-course base, standard ~2 weeks (site says ~3 weeks), 5-business-day rush $90, sends electronically to institutions, email-verifiable scans accepted per country. Good default.
- **WES (wes.org)** — most recognizable name, ~$205-250, slower (2-5 weeks + rush), docs usually must come from institution.
- SpanTran — cheaper but mixed reviews (pay-before-docs complaints).
- Decision rule: fast + cheap + scan-friendly → ECE first.

## Ukraine-Specific Rules (verified Aug 2026, ECE)
- Diploma (Диплом) issued 2000+: **Original** OR — if ECE can verify it online at **https://info.edbo.gov.ua/edu-documents/** — you may submit **photocopies**. Only the DIPLOMA is verifiable; the database can be flaky ("Due to the current situation in Ukraine").
- **Diploma Supplement (Додаток до диплома) is NOT online-verifiable → ORIGINAL required** — must be physically mailed when course-by-course listing/grade average is requested. This is the long pole; mail it immediately.
- High school docs usually NOT needed if post-secondary is evaluated (unless High School + University report ordered).
- Documents in Ukrainian are accepted as-is (bilingual UA/RU/EN also OK).

## Translation Waiver — the money lesson
- Without a waiver, ECE requires **English translations** of all non-English documents — certified translations cost $100-300 + 1-3 weeks. Machine/auto translation is NOT acceptable to them.
- **ECE Translation Waiver ($85)**: you submit the Ukrainian docs as-is; ECE translates internally for evaluation; translations are NOT provided to you or the institution. The institution receives the English evaluation report — which is what admissions requires. For a US school, the waiver is the cheap correct path. You do NOT get an English diploma copy — if the user personally needs one later, that's a separate certified translation or a bilingual extract from the issuing university.

## WGU / Master's Reality Check (tell the user early)
- The evaluation is an **admission gate** (proves bachelor's = US bachelor's), NOT a credit-transfer tool. Master's programs do not take undergrad credits; WGU master's are flat-rate and completed at WGU. Expect admission equivalency, not "credits toward the master's".
- Non-CS bachelor's still requires WGU Academy **Foundations of Computer Science (FOCS)** before enrolling — run it in parallel with the evaluation to protect the start date.
- ECE report copies are **reusable forever**: order extra copies through the ECE account for other schools/employers (~$30-45/copy, $20 with Insignia). The verified credentials stay on file.

## Application Flow (ECE)
1. Create account (email + pw) → verify via email link.
2. Start U.S. Application → skip Insignia upsell ($45).
3. Step 1 personal info (DOB, address, phone) → Step 2 delivery: search-and-add institution (WGU → "WESTERN GOVERNORS UNIVERSITY - TRANSCRIPTS DEPARTMENT", electronic delivery) → purpose (Further Education / GRADUATE + field of study) → report type (Course by Course).
4. Education history: country → institution → dates → graduated → native + English credential names → name-on-docs → save. Verify the row appears in "Your Educational History" — the list renders the institution in ALL CAPS (case-sensitive search gotcha).
5. Required docs review: checkbox "I have read and understand" → continue.
6. Optional: rush ($90) — only available at that step, cannot add after submit. Translation waiver ($85) — select by radio VALUE, both options share one label.
7. Customer agreement: signature name (certificationName) + acceptTerms checkbox → Sign and Submit.
8. Payment (Stripe): billing info → Pay Now → card entry. See pitfalls.

## Pitfalls
- **NEVER refresh or go Back during/after reaching the ECE payment page** — the Stripe session invalidates and the page shows a generic "An unexpected error occurred." Fix: navigate directly to the previous step URL (showstep?appStep=12&applicationUUID=...) then Continue to regenerate a fresh payment session.
- Hidden radios in ECE forms share one `<label>` — click by input VALUE via JS, not by label text.
- Account "forgot password" flow at ECE emails a TEMP password; the reset form needs temp + new; new password should come from the user's standard secret (Doppler MY_PW_ADI for Max).
- Read verification/reset emails via gws Gmail (see remote-browser-cdp skill).

## Support Files
- `references/ece-wgu-session-2026-08.md` — full session detail: fees, URLs, OCR'd document set, timeline math, exact selectors/step IDs.
