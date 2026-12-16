# Absorbed skill: authenticated-government-form-filling

Original active skill package: `productivity/authenticated-government-form-filling`. Archived package will be under `.archive/umbrella-pass-20260604-163916/productivity/authenticated-government-form-filling`.

This file preserves the source SKILL.md content for class-level discovery. Support files were re-homed into the umbrella's canonical support directories with the `authenticated-government-form-filling--` prefix when present.

Support files re-homed:
- `references/authenticated-government-form-filling--eapp-nbis-reviewer-rules.md`
- `references/authenticated-government-form-filling--sf86-eapp-session-2026-06-01.md`
- `references/authenticated-government-form-filling--eapp-travel-reconstruction.md`

---

---
name: authenticated-government-form-filling
description: Fill out government forms requiring authentication using verified local data sources
version: 1.0.0
author: Hermes Agent
---

# Authenticated Government Form Filling

## When to Use
Use this skill when filling out government forms that require authentication (login) before accessing the form fields, such as SF86/eApp forms, tax forms, or other secure government portals.

## Skill Overview
This skill provides a structured approach to:
1. Navigate to government forms requiring authentication
2. Handle login/authentication processes
3. Use verified local data sources to fill form fields
4. Proceed only with confirmed information
5. Leave ambiguous required items for manual review
6. Report completion status and remaining gaps

## Prerequisites
- Access to local sources of truth (files, Notion, etc.) containing verified personal information
- Government portal credentials (username/email and password)
- Understanding that some fields may require manual review even after automated filling

## Procedure

### 1. Initial Navigation and Authentication Check
- Navigate directly to the target government form URL
- If redirected to a login page, this confirms authentication is required
- Do not proceed further without valid credentials

### 2. Credential Handling
- When authentication is required, request credentials from the user
- Use credentials only for the current session
- Do not store or retain credentials after session completion
- If credentials are not provided, halt the process and report the blocking issue

### 3. Form Access and Initial Assessment
- After successful login, navigate to the specific form page
- Take a snapshot of the form to understand its structure
- Identify required vs. optional fields
- Note any field-specific instructions or validation requirements

### 4. Data Collection from Local Sources
Before filling any fields, collect and verify information from these sources in order of preference:
1. **Primary Source**: Prefilled/reviewed PDF documents (if available)
2. **Secondary Source**: Local Markdown "Source of Truth" files
3. **Tertiary Source**: Notion databases and pages
4. **Quaternary Source**: Other local documents (images, PDFs, etc.)

For each data element:
- Cross-reference between at least two sources when possible
- Mark information as "confirmed" only when sources agree
- Flag discrepancies for manual review
- Never use unverified or single-source information for critical fields

### 5. Field Filling Protocol
For each form section:
- Fill only fields with confirmed information from local sources
- Use exact formats as specified in the form instructions
- For date fields, use MM/DD/YYYY format unless otherwise specified
- For text fields, enter information exactly as it appears in sources
- Leave fields blank when:
  - Information is not confirmed by local sources
  - Sources show conflicting information
  - Information requires interpretation or calculation
  - The field is ambiguous based on available sources

### 6. Progress Tracking and Saving
- Periodically save form progress using the portal's save function
- Verify saves were successful before continuing
- After each major section, confirm the save status
- If saving fails, report the issue and halt further progress

### 7. Section Completion and Navigation
- After completing a section, look for "Save and Continue" or similar buttons
- Confirm navigation to the next section before proceeding
- If encountering validation errors, address them before continuing
- Do not skip sections; complete them in order

### 8. Review and Gap Reporting
After completing all possible automated filling:
- Review all filled sections for accuracy
- Identify remaining required fields that lack confirmed data
- Compile a list of gaps requiring manual review
- Report:
  - Sections successfully completed via automation
  - Sections requiring manual input
  - Specific fields needing user attention
  - Any discrepancies found between sources
  - Overall completion percentage estimate

## Critical Constraints and Safety Measures

### Authentication Security
- Never include credentials in logs, transcripts, or reports
- Credentials are used only for the immediate session
- If a login attempt fails, do not retry more than twice without user intervention
- Treat credential failure as a blocking issue requiring user resolution

### Data Integrity
- **Never** invent, extrapolate, or fabricate form data
- **Never** use information from unverified sources
- **Never** fill fields with "best guess" or approximate data
- When in doubt, leave the field blank for manual review
- Redact sensitive information (SSN, passport numbers, etc.) in all reports and transcripts

### Form-Specific Rules (SF86/eApp Examples)
- For citizenship sections: Use only confirmed passport/naturalization documents
- For travel history: Only include trips with verified dates and locations
- For employment history: Only include positions with verifiable dates and employer info
- For relatives: Only include relationships with confirmed contact information
- For military service: Only fill based on confirmed service records

### Error Handling
- If the form times out or logs you out, halt and report the issue
- If field validation fails after entering data, re-check the source data format
- If the portal shows unexpected behavior, do not proceed without user guidance
- Network interruptions should be reported as blocking issues

## Verification Steps
Before considering the task complete:
1. Confirm all filled fields match source data exactly
2. Verify saved status for each completed section
3. Document all fields left blank due to unconfirmed information
4. Provide clear guidance on what manual review is needed
5. Never claim a section is "complete" if required fields lack verified data

## Post-Session Cleanup
- Clear any temporary data or session artifacts
- Do not retain form screenshots or data extracts beyond the session
- Report completion status without including sensitive values
- Offer to save learnings as skill improvements for future sessions

## Common Pitfalls to Avoid
- Assuming information from one source is sufficient for confirmation
- Using outdated information when newer sources exist
- Misinterpreting date formats (MM/DD/YYYY vs DD/MM/YYYY)
- Filling fields that require specific codes or IDs without verification
- Proceeding to next section before confirming save success
- Attempting to fill fields that require official documents not in local sources
- Overlooking section-specific instructions or validation rules
- For eApp/NBIS, opening extra tabs, refreshing aggressively, or direct URL navigation after timeout can trigger duplicate-session/landing-page loops; recover by using the existing authenticated tab, navigate with in-app sidebar/Next/Back button clicks, and ask the user to re-authenticate manually rather than creating more sessions.
- For travel-history reconstruction, do not rely only on broad memories like “Russia 2019” or “Turkey 2021”; mine itinerary emails, receipt timestamps, hotel/tour receipts, and local source-of-truth files, then record confidence and contradictions before entering rows.
- Do not treat planned travel as completed travel. Train/flight receipts can be cancelled, refunded, missed, or replaced; cancellation/refund evidence should downgrade or exclude the trip segment unless another source confirms presence.

## eApp / SF85P / SF86 Travel-History Workflow
See `references/authenticated-government-form-filling--eapp-travel-reconstruction.md` for a compact reconstruction pattern from a session that used Desktop ledgers, Notion, and local Apple Mail `.emlx` files to fill foreign-travel rows without exposing sensitive identifiers.

## eApp / SF85P / SF86 NBIS Reviewer Audit Rules
See `references/authenticated-government-form-filling--eapp-nbis-reviewer-rules.md` for a compact checklist covering strict NBIS reviewer expectations around verifier uniqueness, prohibited unknown/free-text answers, residence verifier identity, cohabitants, self-employment, foreign travel/contact cross-links, and live-form audit sequencing.

## Success Indicators
- All filled fields match verified local sources exactly
- Form shows successful save status for completed sections
- Clear documentation of what requires manual review
- No sensitive data appears in reports or transcripts
- User can easily identify remaining manual work from the report