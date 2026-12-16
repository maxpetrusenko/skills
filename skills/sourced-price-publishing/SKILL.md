---
name: sourced-price-publishing
description: Use when publishing third-party prices on a public page.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [publishing, pricing, public-web, sourcing, honesty-gate, market-research]
    category: devops
    related_skills: [website-build-and-edit, public-web-property-ops, tantra-site-referral-design-qa, research-lane-execution, grounded-citations]
---

# Sourced price and market-figure publishing

## Trigger

Use when a public page is about to publish numbers that describe somebody else's work or somebody else's market: competitor rates, city-by-city price ranges, "average cost of X in <place>", audit or comparison tables, affiliate price round-ups. Also use when a page that already carries an absolute promise about numbers is about to gain a figure that breaks it.

This covers the publishing standard and the loop. Reusable mechanics for a page whose numbers live in a config file are in `references/generated-price-surfaces.md`. Site-specific copy rules stay in the per-site skill; deploy and CI rules stay in `website-build-and-edit`.

Not for: publishing your own single fixed product price (that is ordinary site copy), or for private research that never reaches a public surface.

## Always-on rules

**Every third-party figure carries a source and a date.** A URL plus the date the page was read, held in the data file next to the number. Enforce it in the generator or renderer so an unsourced figure cannot reach the page; review is not the gate. If you cannot quote the figure from a page you actually fetched, it does not exist — write the city or segment up without a number rather than estimating.

**Normalize before comparing.** State the basis each figure refers to (duration, unit, per person, per couple, one-to-one) and the FX date plus the rates used for any conversion. A bare range with an unstated basis is not a fact, and mixing a 60-minute rate with a 3-hour package in one column makes the whole table wrong. Allow a per-row basis column rather than forcing every row onto one number.

**Your rates and their rates never blend.** Separate, explicitly labelled blocks: what you publish, and what the market publishes. The label has to survive a reader who skims one sentence. Never put a third party's number inside your own offer row, offer schema, or price table.

**An absolute promise has to be rescoped, not preserved.** A page claiming "no price below $X", "the cheapest", or "all prices include Y" becomes false the moment a cheaper third-party figure is added. Rewrite the sentence so it says whose figures it governs, keep the enforced gate on your own numbers, and say in the handoff that a public commitment changed — that is the one change the user must approve knowingly.

**Refuse the segment, not just the source.** Some markets are dominated by illegal or transactional listings under the same term. Publish no figure for those and say why; report them as covered without a number. Quoting such a listing to be "complete" laundries the page into that market.

**One operator repeated across many city pages is one source.** Rate cards and association-member practices beat directory snippets. Flag when several per-city figures trace to a single practitioner network visiting on rotation, and record a confidence per row. Print the source domains as text, not links, so the citation is auditable without handing the lead away.

**A quantity describing what YOUR OFFER delivers is sourced from the artifact that serves it, not from the inventory.** Lesson counts, seat counts, hours, "includes N videos" and capability lists are promises the buyer measures on first use. Count them from the thing that delivers (the generated catalog, the bucket listing, the provisioned resource, the shipped export) — never from the source library on disk, the upstream vendor's marketing, or the plan's aspiration, and never trust a figure because it repeats consistently across pages, since that proves the copy was reused and not that the claim is true. When the copy and the deliverable disagree, either finish provisioning or rescope the copy BEFORE the page is promoted; a page advertising many times what the deliverable holds is a chargeback and false-advertising shape, not a copy nit. Record the count and where it came from in the handoff.

**What you may publish FROM a third party is a rights question, separate from whether the figure is accurate.** Establish the right before the numbers. Media, lessons, tables or datasets licensed from another provider are never republished as the public or free tier of your own offer: a free public sample of licensed material is the most takedown-shaped use of it and undercuts the very licence that makes the offer sellable. A free-tier flag carried by an upstream asset states the UPSTREAM's entitlement terms, not yours — do not inherit it. Never embed the supplier's own marketing (their site, their trial, their YouTube) as the preview of a paid offer: it names the source and hands the prospect a cheaper direct route around your price. Brand-owned material, or a non-media surface such as a curriculum listing or a free guide, is the preview for a licensed offer.

## Workflow

1. **Find where the number lives before editing copy.** Establish whether the page is hand-written or generated, and if generated, the data file and the renderer (see the reference file). Editing the rendered HTML of a generated surface always fails a `--check` gate or ships a number the config disagrees with.
2. **Gather the demand and market evidence.** For a site you own, the search-console export in the repo tells you which cities and phrasings actually get impressions — cover those, not the cities that merely sound plausible. For the market numbers, run parallel research lanes (one lane per region), and require each lane to return, per city: verbatim quoted lines, source URLs, the basis, original currency plus USD, observation date, a confidence, and an explicit `unsafe_to_source` flag with reasoning. State in the lane prompt that an estimated number is worse than a missing one; the parent drops any lane output that fails this.
3. **Write the data, with validation that can fail.** Add the rows to the data file, and extend the generator's validation in the same change: required source list, required observation date, low ≤ high, positive integers, and a rule that stops a segment being duplicated across your block and the third-party block. Fail closed (non-zero exit) rather than rendering a placeholder.
4. **Regenerate, then run the whole published gate set.** The generator's `--check` mode plus every gate the deploy workflow runs — a change that looks copy-only still breaks registry-driven and generated-output checks. `git diff --check` too.
5. **Verify in a browser.** Page-level horizontal overflow at ~390px (tables inside `overflow-x: auto` wrappers are fine), every new in-page anchor resolves, the section renders the rows you expect, and the widget/nav still behaves. A local static preview cannot prove the production chat or API path; label that as not verified.
6. **Report the commitment change and the judgement calls.** Name the rescoped promise, the segments deliberately published without a number, and the two or three decisions you made that the user might reverse. Do not commit, push, or deploy without being asked.

## Pitfalls

- Publishing a figure you reconstructed from a search snippet, a memory of the market, or arithmetic on someone else's hourly rate and presenting it as the observed range. Derivations belong in the caveat, never in the published band.
- Blending tiers: a cheap transactional listing and a professional rate card are different markets, and averaging them produces a number that describes neither.
- Letting the new numbers make an existing sentence false without touching the sentence — the most expensive kind of error here, because it is a changed public promise rather than a wrong digit.
- Assuming a page's source lives where the local clone says it does. A file absent locally usually means the local branch is behind the remote; check the remote ref before searching the filesystem.
- Treating one well-documented practice's rate card as the market. Say "one practice's published rate" when that is what it is.
- Publishing conversions without the date and rates used, which silently rots as the currency moves.
- Publishing a deliverable quantity taken from the INVENTORY instead of from the artifact that serves the content. The page can then advertise many times what the buyer receives, which is a changed public promise, not a wrong digit.
- Inheriting an upstream provider's free tier, or embedding the supplier's own marketing, as your offer's preview. The rights question is independent of the accuracy question, and the takedown lands on your domain.

## Verification checklist

- [ ] every third-party row has ≥1 http source and an observation date, enforced by the generator
- [ ] every quantity describing what the OFFER delivers counted from the serving artifact, with the source of the count named
- [ ] licensed third-party material verified as not exposed publicly/free, with the supplier's own marketing not used as the preview
- [ ] basis stated per row; conversions carry the FX date and rates
- [ ] your rates and theirs sit in separate labelled blocks; no blended row or schema offer
- [ ] any absolute promise on the page has been rescoped to whose figures it governs
- [ ] transactional/illegal-dominated segments carry no figure and say why
- [ ] generated surface in sync (`--check`), full gate set green, `git diff --check` clean
- [ ] browser: no page-level overflow, new anchors resolve, rows render
- [ ] handoff names the changed public commitment and what was left unpublished
