# NBIS / SF85P reviewer-rule audit checklist

Use when Max provides reviewer guidance or asks whether an eApp/SF85P/SF86 form was filled correctly.

## Core lesson

A live-form review is not just validation errors. Reviewer instructions can impose stricter semantic rules than the portal requires. Treat these as pre-certification blockers even if the form saves successfully.

## Checklist

1. Unknown / I don't know
   - Do not type `unknown`, `I don't know`, `do not know`, or similar into free-text fields.
   - These are acceptable only when the live form itself provides that exact checkbox/dropdown/system option.
   - PDF text extraction may show printed `I don't know` labels; distinguish printed labels from actual filled values by checking field JSON / live answer values.

2. People Who Know You Well
   - The people listed in this section cannot be used anywhere else on the form.
   - Before final review, build a cross-check matrix of those names against residence, education, employment, unemployment, foreign-contact, and other verifier/contact fields.

3. Residence verifiers
   - Residence verifiers must be named individual people, not company-only entities.
   - Valid patterns: named landlord, leasing-office employee, property manager, broker, realtor/closing agent, neighbor, school-housing/admin contact.
   - Invalid as standalone verifier names: property-management company, apartment complex, leasing office as a company, school/company/HOA/closing company with no individual.
   - For current owned residence, never use self; use a named person who can verify residence and is not already in People Who Know You Well.

4. Repeated verifiers
   - A verifier can repeat only for the same repeated activity/address/employment/unemployment block.
   - Do not reuse one convenient person across unrelated residences, jobs, schools, or unemployment periods.

5. Foreign travel visiting friends/family
   - If a travel purpose says `visiting friends/family`, those people must appear in Foreign Contacts unless already listed as relatives with a permanent address in the visited country.
   - If supported by evidence, prefer a more precise purpose such as tourism/vacation/business/event/spiritual/education rather than casually using friends/family.

6. Cohabitants
   - Family members are relatives, not cohabitants.
   - Cohabitant means romantic partner/fiancée/boyfriend/girlfriend/partner.

7. Self-employment
   - Select self-employed only for a legally recognized business entity that supported the applicant through income.
   - The applicant cannot be their own verifier.

8. Supervisors
   - For prior employment, name the actual supervisor if known.
   - If supervisor contact info is missing, HR/company office can be used as a contact channel, but the supervisor name should still be provided when known.

## Practical audit workflow

1. If not authenticated, stop at the login gate and report that live verification is blocked.
2. Locally inspect any field JSON/cache for actual filled values matching unknown-like strings.
3. Treat extracted PDF body text as labels/instructions unless confirmed as field values.
4. Update the unresolved-questions file with reviewer-rule blockers so they survive session loss.
5. After Max re-authenticates, review the package/errors page and section answers:
   - unknown-like free text
   - People Who Know You Well reuse
   - company-only residence verifiers
   - invalid verifier repeats
   - foreign-travel friends/family mapping
   - supervisor/self-employment/cohabitant semantics
6. Do not certify/submit until Max manually reviews remaining blockers.
