---
name: university-applications
description: Use when Max researches college/graduate applications.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [university, applications, grad-school, international-transcripts, NACES, tuition]
    related_skills: [school-applications, multi-lane-research-orchestration, notion, web-search-stack]
---

# University Applications

## Overview

Use this skill for Max's college/graduate degree work: researching programs, deciding between them, and completing application portals end-to-end. K-12/daycare/child-program admin is `school-applications` — that skill explicitly excludes college admissions; this is the higher-ed counterpart.

The job: verify programs on official pages, do honest cost/depth math, keep the application dashboard moving, handle international credential evaluation, and never let payment/personal data leak into chat or logs.

## When to Use

- Max asks which university program to pick (bike-table +/- comparisons, salaries, placement)
- Max pastes an application portal state (enrollment dashboard, transcript request, admission checklist)
- A foreign bachelor's needs NACES/AICE evaluation for a US school
- Cost/ROI decisions between programs (per-term vs fixed-total tuition)
- Any "help me complete this application" flow for a university/graduate degree

## Workflow

1. Program research and decision.
   - Verify every program on its official page (URL, launch date, curriculum, admission gate).
   - Treat brand-new programs (< ~1 yr old, no graduate outcomes) as experimental; say so explicitly.
   - Build a bike-table: + / - per program, admission requirements, cost, duration, certs included.
   - Separate "credential play" from "depth play": if Max wants real depth, check whether the program requires math (linear algebra/calc/stats). Programs with zero math prereqs produce shallow ML knowledge (libraries do the work) — say it plainly and name the rigorous alternatives (Georgia Tech OMSCS, UT Austin MSCSO, CU Boulder MSCS).

2. Honest tuition math (critical).
   - Per-term flat-rate schools (WGU ~$4,530/6-mo term) only beat fixed-total programs (OMSCS ~$7,350 total) if completed in 1 term. 2+ terms at WGU costs MORE than OMSCS and still lacks rigor.
   - For a beginner in the field, 1-term completion is unrealistic — price the realistic term count, not the marketing finish.
   - Time-to-credential vs depth is the real axis; surface it when Max optimizes sticker price against a depth goal.

3. Application portal steps.
   - Read the dashboard state; identify the single blocking step (often "Request Your Transcripts" for international institutions).
   - Pull official admission requirements from the program pages (e.g. WGU: any bachelor's + CS degree OR "Foundations of Computer Science" gate for MSCS-AIML; OOP/Python/cert gate for MS SWE).
   - Do not click final submission or payment without Max's explicit live authorization.

4. International transcript evaluation (foreign bachelor's).
   - US schools require NACES or AICE member course-by-course evaluation in English, sent directly by the agency.
   - ECE (ece.org): NACES charter member, course-by-course ~$195 base (+ translation waiver / electronic delivery ≈ $250-340), standard ~2 weeks, 5-business-day rush. Sends report directly to institutions.
   - WES (wes.org): more recognizable name, ~$205+, slower (2-5 weeks).
   - Country doc rules vary: if a country allows "Photocopy or Scan", scans can be emailed as PDF; if "Original", originals must be mailed. ECE's per-country pages are JS-driven at `accounts.ece.org/DocumentRequirement/{id}` — don't burn calls resolving them statically; confirm on the actual application form.
   - Do the timing math: eval turnaround vs program start date. If tight, push the start date (usually free, no penalty) rather than risking a missed term.

5. Documents and personal data.
   - Max's personal docs live in Notion "Docs" hub (child pages: passports, IDs, leases, SSN, birth cert). Pull name/DOB from the Ukrainian/US passport page, address from the "Home (917 SW 18th Ct Fll)" page — confirm with Max before submitting.
   - Diploma photos may NOT be keyword-findable in Notion (see pitfalls). After ~5 genuine search vectors, ask Max for the direct page link or files — do not guess.
   - Keep PII inside official forms; do not echo passport numbers, DOB, or addresses into the terminal reply.

6. Payment.
   - User enters card details themselves; browser payment autofill (mini's `~/.agent-browser/profiles/maxpetrusenkoagent` profile has a payment store) handles the number. Never type, read, or log card numbers.

## Known References

- `references/wgu-ai-masters-2026.md` — the verified WGU AI-program dataset (programs, admission gates, costs, salaries, placement, ECE agency facts, USUFIT, transcriptinfo@wgu.edu) built Aug 2026. Reuse for any WGU/higher-ed follow-up.

## Common Pitfalls

1. Believing the sticker: flat-rate per-term tuition is not cheaper than fixed-total programs once realistic completion time is priced.
2. Recommending a brand-new program as safe: no outcome data = experimental, period.
3. Telling a depth-seeker that a no-math AI degree delivers depth. It does not; name the alternatives.
4. Treating WGU's 6-12 week international-eval estimate as the agency's actual speed — ECE standard is ~2 weeks; the estimate is worst-case.
5. Burning tool calls trying to statically resolve JS-hidden per-country eval requirements. Confirm on the form instead.
6. Searching Notion forever for a document that isn't keyword-indexed. After several vectors (API keywords incl. Cyrillic variants, ntn CLI, local mirror grep, recent-edit sweep, Docs-hub child pages), ask for the direct link.
7. Handling card numbers or echoing PII into chat. Payment = user types; autofill on the profile's payment store.
