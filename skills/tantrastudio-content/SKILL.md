---
name: tantrastudio-content
description: "Use when writing or sourcing TantraStudio content. Article pipelines and the blog, hero/image sourcing, review surfaces, Medium/editorial workflow."
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [tantra, client-project, content, articles, images, reviews, medium]
    related_skills: [tantrastudio-project, tantrastudio-site, tantrastudio-app, tantrastudio-concierge, tantrastudio-whatsapp-agent, tantrastudio-bookings]
---

# TantraStudio — content lanes

Parent router: `tantrastudio-project` — its ALWAYS-APPLY invariants bind this lane too; read them first.

## ALWAYS-APPLY RULES — content lane
7. **NEVER FABRICATE REVIEWS OR TESTIMONIALS** on this somatic/intimacy-adjacent service — build the structure, slot real reviews in later. Never invent Reddit usernames/threads/quotes; paraphrase as "people commonly ask". Keep all copy consent-led, professional, non-manipulative, never sexual. **Building the structure and stopping there is how fake markup ships**: a placeholder `Review` block (`author.name = "First name + last initial"`, `reviewBody = "Replace with the actual review text."`, `datePublished = "2026-MM-DD"`) was live in the JSON-LD of `/reviews` AND `/trust` next to a `LocalBusiness` `aggregateRating` of 4.9/14 — the exact "mark up fake reviews" shape Google can answer with a structured-data manual action, and the whole rich-result surface it touches is ineligible until it goes. Grep every site change for those literals (plus `YYYY-MM-DD`/`2026-MM-DD`) before claiming review markup is wired, and treat any placeholder reaching production as a production incident, not cosmetics.

## Reference index
Open the file before working in that area.
- `references/reddit-suffix-pages.md` — the 12 `-reddit` city pages, reviews page, Sturm tactics 1+2.
- `references/content-lanes.md` — content lanes shipped 2026-08-14, article framing rules, Max's content directives, session-completion trigger.
- `references/unique-hero-images-2026-08-14.md` — all hero-image rules: unique-hero rule, sessions surface, user-supplied images, city/reddit sweep, split-lane rule, "show me options urls".
- `references/audit-and-extraction-2026-08-16.md` — Unsplash extraction + site audit findings (2026-08-16)
- `references/content-lanes-completion-2026-08-14.md` — Content lanes completion + session-completion trigger (2026-08-14)