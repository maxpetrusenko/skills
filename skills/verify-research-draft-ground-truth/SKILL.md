---
name: verify-research-draft-ground-truth
description: "Verify a draft's ranked picks against current product pages."
version: 1.0.0
author: Hermes (autonomous update)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [research, verification, fact-checking, products, draft-review]
---

# Verify Research Draft Against Ground Truth

## Overview

Take an already-written research/article draft (typically STORM-generated or LLM-summarized "Best X" / "Top Y" / current-product list), extract the ranked picks, and verify each one against current ground truth — manufacturer official pages for successor/EOL status and spec accuracy, plus first-party retailer pages for current MSRP. Produce a verified artifact with a Disqualified section for any pick that is dead, replaced, mispriced, or mis-specced.

This is **not** the same as writing an article from scratch, and it is **not** the same as a stylistic review. It is a focused adversarial fact-check on time-sensitive factual claims, with a hard output shape.

## When to Use

- A draft article claims a specific product is "best," "current," "rank #N" — and the user wants ground truth.
- A "Best X under $Y in 2026" draft has a ranked table whose picks have not been independently verified.
- The draft mixes products from multiple brands/manufacturers and the user needs every row checked.
- The user explicitly says "verify," "fact-check," "ground-truth," or "write a VERIFIED file."

## When NOT to Use

- The article is a static topic (history, philosophy, explainer) with no time-sensitive product claims.
- The user wants editorial / prose / rhetoric feedback — that is `source-of-truth-adversarial-reviewer`'s job, not this one.
- The user wants to write a new article from scratch — that is the full `source-of-truth-editorial-orchestrator` workflow.

## Output Shape (Mandatory)

The verified artifact is a single markdown file with these sections, in this order:

1. **Header** — verification date, source list of manufacturer pages checked, methodology one-liner.
2. **Verified Ranked Picks** — markdown table with columns: `Rank | Model | Price | Specs | Availability | Source`. Every cell must be concrete (no "~$XXX").
3. **Disqualified / Superseded** — separate section. Each dead/wrong pick with:
   - the claim from the draft,
   - the evidence of why it fails (EOL URL, redirect to /support/download/, wrong spec link, etc.),
   - the named successor (with its own price + page).
4. **Scorecard** — quality score (1-10) for the raw draft vs. the verified result, with bullet list of the worst errors.
5. **Methodology notes** — what was checked and could not be checked (DNS failures, redirected domains, unverifiable entries flagged as UNVERIFIED).
6. **Bottom line** — one-paragraph buyer recommendation.

### Hard Rules

- **Discontinued / EOL / unavailable = disqualification.** Dead products never appear as ranked rows (no "rank —"). They go in the Disqualified section.
- **Spec errors are disqualifications when they affect the recommendation.** A wrong CPU or wrong number of 2.5GbE ports changes the buyer's calculus; treat it as a Disqualified entry, not a footnote.
- **Never invent.** If a price or spec cannot be verified, flag as `UNVERIFIED` and exclude from ranked picks. Do not impute.
- **Sale / clearance / refurb / lightning-deal prices are excluded from MSRP.** Use the Amazon "Price" not "List" as the verified number, and exclude "Used & new offers."
- **Manufacturer official page > retailer page > third-party review.** Prefer synology.com / qnap.com / asustor.com / terra-master.com / ugreen.com. Use Amazon first-party only when the manufacturer page is unreachable.

## Process

1. **Read the full draft.** Do not skim — extract every ranked candidate, every mentioned alternative, every price claim, every spec callout.
2. **Build a candidate list.** Note model name, claimed price, claimed specs (CPU, RAM, bays, 2.5GbE count, OS), claimed availability.
3. **For each candidate, in parallel where possible:**
   a. Open the manufacturer official product page. Look for current product page vs. redirect to `/support/download/` (Synology's EOL signal) vs. 404 vs. missing from product list.
   b. If a successor exists on the same product page, note it.
   c. Cross-check the spec callouts on the manufacturer page (CPU model, RAM, port count, M.2 slots).
   d. Cross-check price on a first-party retailer (Amazon direct listing, B&H, Newegg) — exclude sale/clearance/refurb.
4. **Disqualification decision tree:**
   - Product page exists + specs match + in stock + price ≤ user's cap → keep in ranked.
   - Product page exists + current is a successor → demote original to Disqualified, name successor.
   - Product page redirects to `/support/download/` (Synology) or "Discontinued" banner → Disqualified, name successor.
   - Spec error that changes the recommendation → either fix in ranked row or move to Disqualified with "wrong spec" note.
   - Price above the user's stated cap → Disqualified with "above cap" reason (do not silently re-rank above cap).
   - Cannot be verified on manufacturer page → flag `UNVERIFIED` and exclude from ranked picks.
5. **Write the artifact** in the mandatory shape above. Be concrete. Every "Source" cell must point to a real URL or be marked UNVERIFIED.

## Known Pitfalls (verified from real STORM drafts)

### NAS / Synology-specific
1. **CPU confusion between sibling models.** STORM drafts systematically confuse Intel Celeron N5105 (Asustor Lockerstor) with N5095 (QNAP TS-264). Always read the CPU from the official page, not from the brand's general marketing.
2. **Asustor spec drift on Gen2.** Original Drivestor 2 Pro (AS3302T) and Drivestor 4 Pro (AS3304T) used Realtek RTD1296 1.4 GHz. The current Gen2 v2 ships with RTD1619B 1.7 GHz. STORM drafts cite the older CPU. Check the Amazon listing title — if it says "v2" or "Gen2", the spec has changed.
3. **Synology EOL signal.** A Synology product page that 404s on `/products/DSxxx` and redirects to `/support/download/DSxxx` means the unit is end-of-life and the current successor is the next "+5" generation (DS224+ → DS225+, DS423+ → DS425+, DS224 → DS225, etc.).
4. **TerraMaster F4-424 vs F4-424 Pro vs F4-425.** The original F4-424 (non-Pro) is being cleared; F4-425 is the current sub-$500 4-bay; F4-424 Pro (i3-N305, 32GB DDR5) is $687 — well above the $500 cap despite STORM drafts sometimes quoting it at $499.
5. **UGREEN domain drift.** store.ugreen.com redirects and ugreen.com/nas is being migrated to ai.ugreen.com. Use Amazon first-party when the manufacturer page is unreachable.

### Cross-vertical (applies to all product categories)
6. **Comparison matrix rows are stale.** STORM drafts often have a Comparison Matrix section whose rows disagree with the ranked picks. Treat matrix rows as separate candidates that need verifying — they sometimes introduce a never-mentioned or already-EOL model.
7. **Sale prices masquerading as MSRP.** Amazon shows "Price" (current sale) and "List" (MSRP). Use "Price" for the verified number unless the user explicitly asked for MSRP. "Lightning Deal" / "Coupon" / "Save X%" badges all signal sale prices that will not persist.
8. **STORM "Alternatives to Consider" section is unranked filler, but its picks still need verification** — some are EOL (e.g., QNAP TS-230 → TS-233, TerraMaster F4-423 → F4-425).
9. **Drafts cite original-spec CPUs for products that have been refreshed.** Always check the current Amazon listing title for "v2", "Gen2", "Plus", or year suffixes that signal a refresh.
10. **Shopify 404 behavior.** Both Keychron and EPOMAKER run Shopify. A product returning HTTP 301 → redirect to root (`/`) means **discontinued**. A product returning HTTP 200 with a 404 title tag means **page deleted but category page still resolves**. Always check the `<title>` tag — if it says "404 Not Found", treat it as discontinued regardless of HTTP status code.
11. **Shopify product pages with no price data.** A page that loads (HTTP 200) but returns no `"price":"..."` JSON-LD fields means the product is **effectively discontinued** — the listing page exists but no SKUs are live. This is distinct from a true 404.
12. **Scrapling MCP nested JSON.** When using `mcp__scrapling__bulk_stealthy_fetch`, the response is a JSON object with a `result` field containing a **stringified JSON array**. The stringified JSON itself contains another JSON object with a `content` array of HTML page strings. Double-parse: `json.loads(outer['result'])` → iterate items → `''.join(item['content'])`. Simple `json.loads()` on the outer file will fail with "Extra data" errors.
13. **"Add to cart" count as stock signal — use the FORM, not the string (corrected 2026-08-06).** Grepping raw HTML for the string `add-to-cart` is theme-JS noise: a homepage JS bundle alone can contain 18+ occurrences, and an OOS Shopify page still shows the string in CSS variables/labels. The reliable signal is the real buy form: count `action="/cart/add"` or `name="add"` in the HTML. Count 0 → no buy button (OOS or discontinued); ≥ 1 → buyable. Do NOT rely on "sold out" text alone.
14. **Product family URL redirects.** If `keychron.com/products/keychron-K8-pro` 301-redirects to `keychron.com/`, the Pro model is discontinued. The Max variant (e.g., `keychron-k8-max`) is the current generation and may be priced higher. Always follow redirects (`curl -sL`) and check the final URL.
15. **Out-of-stock with price still visible.** EpOMAKER products sometimes show a price but have "Out of Stock" labels. These are **not** ranked-row candidates — an OOS product at MSRP is still a disqualified pick.
16. **Redirect-to-root = discontinued ONLY for deep product links (2026-08-06).** A product URL (`/products/...`) that lands on the site root means dead listing. But a search result that was ALREADY the homepage (`redragon.com/`) tells you nothing about the product — that's a bad URL match, not evidence. Gate the rule on the checked URL having a deep path.
17. **Shopify `/pages/` user-guide URLs are NOT product pages (2026-08-06).** `keychron.com/pages/keychron-k2-pro-user-guide` matches the model slug but carries OOS/sold-out boilerplate → false OUT_OF_STOCK. Exclude `/pages/` from product-page detection; OOS verdicts only count on real `/products/` URLs. Brand homepages (breville.com/) have the same boilerplate problem — a homepage check can produce a whole run of false OOS verdicts.
18. **JS-shell product pages are UNVERIFIED, never DISCONTINUED (2026-08-06).** Client-rendered stores (title "Loading..." / empty / <10 chars, e.g. nuphy.com) have zero buy-form/price signals in raw HTML. Without a JS renderer you cannot judge them — mark UNVERIFIED, don't conclude dead. (Jina Reader anonymous is 401-blocked from AS7018 as of 2026-08-06, so the JS-render fallback often isn't available.)

## Verification Checklist

- [ ] Every ranked row in the draft was opened on the manufacturer official page
- [ ] Every rank in the draft has either: (a) a verified row in the artifact, or (b) a Disqualified entry with named successor
- [ ] No EOL product appears as a ranked row
- [ ] No spec error in the ranked rows (CPU model, port count, RAM, OS all match manufacturer page)
- [ ] Price reflects current first-party listing, not sale/clearance/refurb
- [ ] Disqualified section names the successor with price + source for each dead pick
- [ ] Output file written and verified to exist on disk
- [ ] Scorecard quantifies raw draft vs. verified result on a 1-10 scale

## Output Path Convention

Write the verified artifact alongside the draft, with the prefix `VERIFIED-` and the topic slug. For example:

- Draft: `.../nas/Best_home_NAS_under_$500_in_2026:_models,_specs,_pricing,_availability/storm_gen_article.txt`
- Verified: `.../nas/VERIFIED-nas-2026.md`

The user will name the output path explicitly when delegating. Do not invent filenames.

## Reference

See `references/keyboards-2026-verification.md` for a worked example: the session that extended this skill with keyboard-verification pitfalls including Shopify 404 behavior, nested scrapling JSON parsing, and product discontinuation signals.