---
name: career-application-negotiation
description: Use when helping Max with job applications, resume evidence mapping, offer/step negotiation, compensation justification, certification choices, or HR documentation packets. Combines local resume/proof search, official policy research, evidence matrices, and copy-ready negotiation language.
version: 1.0.0
triggers:
  - job application
  - resume proof
  - certification for job
  - offer negotiation
  - salary negotiation
  - federal step negotiation
  - advanced step placement
  - GS step
  - HR proof packet
mutating: true
---

# Career Application & Negotiation

## Contract

Turn a vague career/offer question into a grounded proof packet: inspect Max's local application materials first, verify official rules/current pay data when relevant, map evidence to the job's actual requirements, and produce copy-ready language that reduces back-and-forth with HR or recruiters.

This skill is for career operations, not generic motivational advice.

## When to Use

Use when Max asks about:

- federal GS grade/step, advanced step placement, superior qualifications, tentative offers, HR negotiation;
- private-sector salary/leveling negotiation;
- what proof supports a resume claim or higher level;
- which certifications to take to strengthen an application;
- resume-to-job-announcement matching;
- drafting HR emails, justification memos, evidence matrices, or document packets.

## Operating Posture

- Start with the practical answer, then the evidence.
- Do not treat negotiation like generic haggling. Identify the actual decision mechanism: HR review, hiring-manager support, compensation band, approval chain, or policy authority.
- Prefer official/current sources over forums. Use forums only as anecdotal process color.
- For federal work, never rely on memory for pay tables, dates, or policy. Fetch/parse current OPM/USAJOBS/agency sources.
- Search local files before asking Max for proof; he often already has resumes, work inventories, screenshots, PDFs, and assessment notes on disk.

## Workflow

For private AI/startup resume tailoring, also use `references/resume-tailoring-private-ai-startups.md` for the current proven pattern: official role research → local/Notion/GBrain proof search → source DOCX backup → narrative repositioning → deterministic DOCX generation → reopen/keyword verification.

1. Classify the negotiation/application context
   - Federal GS, private sector, contractor, fellowship, client, academic, etc.
   - Identify whether this is grade/level qualification, step/salary, certification strategy, or proof assembly.

2. Local proof search first
   - Search likely folders: `~/Desktop`, `~/Desktop/Gauntlet`, `~/Desktop/Projects`, application-specific directories.
   - Look for resumes, work inventories, assessment answers, offer screenshots, job announcements, certifications, transcripts, portfolios, GitHub/project docs.
   - For `.docx`, extract `word/document.xml` via Python/zipfile if no document parser is available.
   - For saved USAJOBS/job-announcement HTML, strip HTML and search for grade, duties, qualifications, selective factors, salary, locations, dates.

3. Official/current research
   - Federal: OPM fact sheets, CFR/eCFR when reachable, OPM salary tables for the relevant year/locality, saved USAJOBS announcement, agency-specific HR guidance if available.
   - Private sector: company leveling pages, compensation bands, recruiter emails, market compensation data, competing offers only if appropriate.
   - Certification advice: verify current cert pages, retirement dates, exam names, and candidate profile. Do not suggest stale certs.

4. Evidence matrix
   Build a table with:
   - requirement / agency or employer need;
   - exact proof from resume/local files;
   - supporting attachment to prepare;
   - strength rating if useful.

5. Negotiation mechanics
   Explain what actually happens:
   - who reviews;
   - what decision/counter patterns are realistic;
   - what documentation is likely required;
   - timing constraints (e.g. before final offer / before EOD for federal advanced step placement);
   - what not to say.

6. Deliver copy-ready artifacts
   Prefer concrete outputs over advice:
   - HR email;
   - one-page justification memo;
   - attachment checklist;
   - concise script for recruiter/HR calls;
   - fallback/counter wording;
   - optional markdown file in the application folder when useful.

7. Submit + capture proof (job applications)
   - When actually submitting an application, drive a REAL browser form so the
     platform renders its native confirmation page, then screenshot that page
     as proof. Do NOT render a hand-made HTML card of the API response — Max
     calls that "hardcoded". Do NOT rely on a confirmation email (may be
     disabled by the org or delayed).
   - If submitting programmatically (e.g. Ashby GraphQL), still verify the
     server response is the real success typename (FormSubmitSuccess, not
     FormRender-with-errors) and note the error→success transition as evidence
     the API is live, but the deliverable proof is the UI confirmation
     screenshot.

## Federal GS / Advanced Step Placement Notes

See `references/federal-gs-advanced-step-placement.md` for the distilled OPM rule and the Treasury IT Specialist (AI) session pattern.

Core federal pattern:

- Ask after tentative job offer and before final offer / entry-on-duty.
- Request: `Step 10, or the highest step supportable under agency policy.`
- Frame under superior qualifications and/or special agency need.
- Use a written evidence matrix and attachments.
- Do not lead with private salary. OPM policy says agencies may not consider candidate non-federal salary for pay-rate determination.
- Expect one serious review/counter, not many rounds of bargaining.

## Certification Advice Rules

- Rank certs by relevance to the actual job announcement and likelihood of completion before the decision.
- Separate `fast signal` from `strong signal`.
- Do not overstate beginner/foundational certs for senior roles.
- For Max's AI/government/security path, Security+, AWS Solutions Architect Associate, Azure AI Engineer, and AIGP-like governance credentials may support a packet, but production evidence and references usually matter more.

## Anti-Patterns

- Giving generic salary-negotiation advice without reading the offer/job/resume.
- Asking Max what proof he has before searching local files.
- Treating federal step requests as live back-and-forth haggling.
- Using outdated pay tables or retired certification names.
- Centering private salary/pay stubs for federal advanced-step requests.
- Overclaiming: say `requesting highest supportable`, not `entitled to Step 10`.
- Producing a plan only; create the memo/email/checklist when the filesystem context is available.

## Output Format

Default answer shape:

1. Bottom line.
2. What I verified locally/officially.
3. Evidence matrix or proof list.
4. Exact wording to send.
5. Realistic outcomes / risks.
6. File path for any artifact created.
