# iCIMS JobPosting extraction

Use this when a recruiter or application lane gives an iCIMS careers URL and normal extraction returns only a generic careers shell.

## Working pattern

1. Convert the public URL to the iframe URL by appending `?in_iframe=1` when it is not already present.
2. Fetch that URL directly with a browser-like User-Agent.
3. Parse `<script type="application/ld+json">` and load the object whose `@type` is `JobPosting`.
4. Use the JSON-LD fields before search snippets:
   - `title`, `employmentType`, `datePosted`, `validThrough`
   - `jobLocation.address.addressLocality/addressRegion`
   - `description` for responsibilities, qualifications, salary text, local-only / hybrid flags, background/drug-testing notes
   - `hiringOrganization.name` / `sameAs`
5. Strip HTML from `description` and grep for `Salary`, `Wage`, `Local Candidates`, `Remote`, `Hybrid`, `Benefits`, and risk keywords.

## Why this matters

The wrapper page may contain only an iframe and site chrome, while the iframe payload can include the full role description and hidden structured metadata. In the E2 Consulting Engineers Senior FileMaker/Claris Engineer triage (2026-08-15), this exposed `datePosted=2026-08-07`, `validThrough=2026-08-31`, full hybrid Houston/local-candidates-only requirements, and the official `$40,000-$129,000` salary range.
