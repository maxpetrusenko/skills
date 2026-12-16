---
name: family-health-research
version: 1.0.0
description: Use for family health research (Theo, allergies, testing).
triggers:
  - "theo health"
  - "theo allergy"
  - "rhinitis"
  - "pediatric"
  - "family doctor"
  - "at home test"
  - "allergy testing"
---

# Family Health Research (Theo / Max household)

Research class for Max's family health questions. Theo (4, DOB 2021-10-16) lives with family in a Fort Lauderdale FL house (subtropical, humid, near-water). Household facts as of 2026-08-07: no pets, no asthma. Pediatrician/dentist pages and past care live in GBrain under `max-private/family/`.

## Workflow

1. **Brain-first**: `gbrain search "theo"` / `gbrain search "<symptom>"` — check existing pages (dental, learning, rhinitis, insurance) before researching. Read the most relevant page for conventions.
2. **Confirm household context** that changes the answer: pets? asthma/eczema? house vs apartment? school (VPK) exposure? Update the brain page when Max answers (user statements = highest authority, tag `[Source: User, YYYY-MM-DD]`).
3. **Research** with browse.sh search (DDG), prefer pediatric sources (AAP/HealthyChildren, Hopkins, Stanford Children's, CHOP) + FL-specific (floridaallergy.com, FL DOH, local allergists).
4. **Write brain page** `max-private/family/theo-<topic>-<YYYY-MM>` with frontmatter: `type: note`, `child: Theo`, `bucket: family/theo/health`, `tags: [family, health, theo, <topic>]`. Include: ranked likely causes with reasoning, what would confirm, cheap home mitigation, open questions, status with dates.
5. **Verify**: `gbrain search "<key term>"` returns the page as top hit.

## Florida health context (durable)

- **Dust mites = #1 indoor allergen** in FL: thrive 65–85°F + RH >50%, live in bedding/mattress/carpets/stuffed animals, no winter die-off. Control: keep indoor RH <50% (AC + dehumidifier), hot-water weekly bedding wash (130°F+), dust-mite covers, HEPA.
- **Mold** year-round: AC drip pans, bathrooms, humid closets.
- **Pollen year-round in South FL**: oak Feb–Apr (peak), grass Apr–Oct, ragweed Aug–Nov. FLL = no pollen-free month.
- **Cockroach allergens** common in FL homes.
- For a 4yo: frequent school colds are the most common cause of runny nose; adenoid hypertrophy (snoring/mouth breathing) also common. A 2-week nasal-steroid trial is itself a diagnostic: improvement → allergic; no improvement → reconsider viral/adenoid.

## At-home medical testing — critical rule for kids

- **Most at-home blood-test kits are 18+ only** (Everlywell, myLAB Box). Check the brand's age policy before recommending to Theo.
- Kid-viable alternative: **EqualDx Inhalant Allergy Test, ~$169 on Amazon** — 24 environmental allergens (dust mites, pollen, mold, dander), marketed for adults & kids/toddlers, CLIA lab, FSA/HSA eligible.
- **Distinguish house-tests from person-tests**: PRO-LAB DIY (~$20–40) samples dust/air in the HOME — answers "is the house loaded with X", not "is the kid allergic to X".
- Cheaper/better path for a kid: **pediatrician-ordered specific IgE blood test** (dust mite D1/D2, oak, grass, ragweed) — usually insurance-covered; **allergist skin-prick** = gold standard.
- Full researched detail + sources: `references/at-home-allergy-testing-fl.md`.

## Pitfalls

- Don't recommend 18+ kits for Theo without checking age policy first.
- Don't confuse home-environment allergen tests with immune-response (IgE) tests.
- gbrain CLI gotcha: `gbrain put_page` is NOT a command — the CLI verb is `gbrain put <slug> < file.md`. Heredoc writes can trip the terminal `&` guard; safer: `write_file` to /tmp then `gbrain put <slug> < /tmp/file.md`, verify via `gbrain search`, then remove temp file.
- Keep medical claims conservative: cite sources inline `[Source: ..., YYYY-MM-DD]`, mark user-stated facts, flag what still needs clinician confirmation.
