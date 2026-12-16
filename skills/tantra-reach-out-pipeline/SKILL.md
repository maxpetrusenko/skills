---
name: tantra-reach-out-pipeline
description: Use when running the Tantra Studio reach-out pipeline.
version: 1.0.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [tantra, crm, reach-out, leads, pipeline, gate]
    related_skills: [tantrastudio-project, web-search-stack]
---

# Tantra Studio Reach-Out Pipeline

## When to Use

- Running the practitioner-acquisition research lane (find tantra studios + teachers → CRM leads)
- Checking whether the reach-out pipeline is allowed to run (the gate)
- Importing researched leads into `practitioner_leads` via the CRM API

## The Gate (CRITICAL)

**The pipeline must NOT run until:**
1. The WhatsApp reply agent is fully operational (mini Hermes gateway + bridge connected, auto-reply working end-to-end)
2. Later CRM slices are complete (waitlist capture, referral codes, NPS email)
3. Max explicitly sets `REACH_OUT_ENABLED=1`

The script refuses to run without `REACH_OUT_ENABLED=1` (exit 3, GATE_BLOCKED message). Do NOT set the flag yourself. If Max asks to run before the gate conditions are met, say the pipeline is locked and list what's missing.

## The Runner

`~/.hermes/scripts/tantra_reach_out.sh` (exists on main Mac + mini/maxiclaw)

```bash
# Dry-run (research + extract, no import) — safe anytime for testing
REACH_OUT_ENABLED=1 ~/.hermes/scripts/tantra_reach_out.sh --city "Berlin" --country "Germany" --limit 5 --dry-run

# Real run (imports to app.tantrastudio.app/api/crm/leads/import)
REACH_OUT_ENABLED=1 TANTRA_ADMIN_TOKEN="<admin token>" ~/.hermes/scripts/tantra_reach_out.sh --city "Lisbon" --country "Portugal" --limit 20
```

Flow: Brave search (3 queries per city, auto DDG fallback) → filter candidate pages by tantra keywords → scrapling-extract top 8 pages → regex emails/phones with validation filters → normalize rows → POST import (dedupes by email/phone via `store.importLeads`).

Output: JSON `{searched, found, imported, duplicates}`. Dry-run writes rows to `/tmp/tantra_reach_out_rows.json` for review.

## The API

- `POST /api/crm/leads/import` (auth) — batch insert with dedupe. Body: `[{name,email,phone,website,city,country,modality,source}]` or `{leads: [...]}`. Returns `{insertedCount, duplicateCount, inserted, duplicates}`.
- `GET /api/crm/leads?q=&status=` — list/search.
- `POST /api/crm/leads/:id/status` — move lead through pipeline: new → contacted → replied → onboarded → rejected → waiting-list.
- Admin UI: `https://app.tantrastudio.app/crm` (Leads tab).

Dedupe logic: `store.findLead({email, phone})` — skip if either matches an existing lead (case-insensitive email, normalized phone). Rows with neither email nor phone are skipped as `no-contact`.

## Data Quality Filters (in the runner)

- Emails: reject image/file TLDs (jpg/png/...), placeholder domains (example.com, wix, godaddy), require a real TLD list
- Phones: 9-15 digits, prefer `+` E.164 format
- Remaining noise (group IDs, footer emails from third parties) lands as `new` leads for Max's review in the admin UI — review before contact is part of the design

## Running Cities

Strong tantra-community targets: Berlin, Lisbon, London, Amsterdam, Barcelona, Paris, Ibiza, Goa, Tulum, Bangkok, Koh Phangan, Ubud, Dubai, New York, Los Angeles. The site already has SEO articles for most of these (they funnel to /referral + /practitioners).

## Verification

- Gate: run without flag → expect GATE_BLOCKED exit 3
- Dry-run: expect JSON with `leadRows > 0` and real contacts in `/tmp/tantra_reach_out_rows.json`
- Import: expect `insertedCount` + `duplicateCount` from the API; re-importing same rows → all duplicates

## Pitfalls

- extract.sh returns `{results:[{url, raw_content, method}]}` — parse `raw_content`; don't regex the whole JSON envelope
- Dry-run still performs extraction (only skips the import POST) — don't make dry-run skip research
- Server.js mirrors app/api routes — both copies must exist for new endpoints
- Don't run with real token until gate conditions met (WA agent live + later slices done + Max approval)
