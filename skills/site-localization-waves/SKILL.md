---
name: site-localization-waves
description: "Use when localizing a live site into more locales in waves."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [i18n, localization, seo, static-site, translation-lanes, ci-gates]
    related_skills: [tantrastudio-site, website-build-and-edit, structured-data-ci-gate, seo-geo-discovery-audit, multi-lane-research-orchestration]
---

# Localizing a live site in waves

Rolling a property out into additional languages (`/ru/`, `/fr/`, `/es/`, `/de/…`) through its
existing CI gates: per-language translation lanes, a route registry as the source of truth, a publish
cadence cap, and the proof loop that keeps half-translated work off `main`.

## Trigger

Use when a site is going multilingual in a pipeline that must ship through the property's gates, or
when a translated page is reported as "still English", a language switcher does not switch, or a gate
fires on freshly translated content.

Worked instance: `tantrastudio.app` (`site-tools/gen-locales.py`, `site/data/locales.json`,
`site-tools/locales/<locale>.json`). The repo-specific gate traps are in the `tantrastudio-site`
skill; the class-level pipeline is here. Read `website-build-and-edit` for the honest-gate checklist.

## Shape of the pipeline

- **Registry** — one file mapping a default-locale route to locale → URL. It is the SOURCE OF TRUTH:
the switcher, the hreflang alternates, in-page link rewiring and the sitemap all derive from it. A
locale absent from a route key means that route deliberately has no page in that language.
- **Catalogs** — one JSON per locale, keyed by the source-language string. Because the key IS the
source string, the catalog is additive and idempotent: two lanes (or two waves) can write different
keys of the same file without loss, and re-running allocation is safe.
- **Generator** — renders every locale page from the default-language page plus the catalog. It
should also `--check` (fail when the rendered tree differs from a re-render), which is what makes
generator and output commit-bound.
- **Waves** — a bounded set of routes shipped together across all locales, because one route means N
pages.

## The loop, in order

```bash
# 0. never work in the shared checkout; cut a worktree off the remote tip
git worktree add -f -q /tmp/i18n origin/main && cd /tmp/i18n

# 1. register THIS wave's routes, then stub their strings per locale, per route
for l in ru fr es de; do python3 site-tools/gen-locales.py --locale $l --stub \
    --route <r1> --route <r2> --route <r3>; done

# 2. one translation lane per locale (see templates/locale-lane-brief.md)

# 3. render in ONE pass, then the other generators, then the scoped baselines
python3 site-tools/gen-locales.py          # no --locale: see below
python3 site-tools/gen-courses.py          # owns the nav + CTA
python3 site-tools/gen-sitemap.py --write  # CORE entries for every new localized URL
python3 .github/scripts/sd-check.py --config .github/scripts/sd-gate.toml \
    --update-baseline --route /<locale>/<slug>      # once per new route, per locale

# 4. full gate chain locally -> repeat it in a CLEAN CHECKOUT of the commit -> push HEAD:main
```

**Render all locales in one invocation, not locale by locale.** The generator builds an `assume` set
of every (route, locale) pair the run will write, so a page rendered early can still see its siblings'
pages in its switcher and links; per-locale runs make output order-dependent and the next `--check`
reports drift that is really just render order.

**Order the generators, and make the nav/CTA generator the LAST page writer — every time.** The
locale generator copies the default-language source's nav verbatim, so a render RESETS each locale
page's localized dropdowns; only the nav/CTA generator puts them back. Run it after every locale
render (including a render you did "just to check something") or its `--check` reports 50+ pages of
drift that reads exactly like a translation bug and is not one. Full order: locale render → the
data-owned page generators (a price page, a courses page) → nav/CTA → sitemap → baselines → gates.

## Wave sizing

If the property has a publish-cadence guard (a cap on new localized pages per deploy), it exists
because search engines treat masses of near-identical pages as scaled content abuse. One route =
one page per locale, so a 15-page cap with 4 locales means **3 routes per wave** (12 pages); 4 routes is
16 and fails. Do not raise the cap on your own initiative — offer it, with the reasoning that
translations are not near-identical content.

## Choosing what goes in the wave

Rank by MEASURED traffic, never alphabetically. Pull the page dimension and sort by (clicks,
impressions): a page with few clicks but many impressions is demand already partly earned.

**Nav destinations outrank the long tail.** While `/sessions`, `/pricing`, `/about`, `/faq` and the
other header targets are untranslated, a localized homepage is a language switch that leads straight
back into English — which is exactly the complaint to expect. Translate the nav's own link targets
first, then work the article tail.

**Batch same-template pages and cost falls.** Articles run ~180 strings each, but a family sharing one
template (city pages, comparison pages) drops hard across waves (measured 356 → 147 → 101 strings per
locale for 3 routes). Group same-shaped routes into one wave.

## Non-negotiable rules

1. **A string that is never extracted is never reported missing.** The extractor decides what exists:
one judged text nodes by first character and silently skipped anything starting with `&`, so
`&middot; 2026-09-12 &middot; 7 min read` shipped in English on every translated page with no gate
complaint, ever. Judge nodes by their text with entities stripped (`re.sub(r'&#?\w+;', '', s)`, so
`&amp;`/`&nbsp;` stay markup) and expect the fix to surface only a handful of nodes.
2. **Registering a route is a claim its pages exist.** Declaring a locale URL with no rendered page
is reported by the gate as drift plus hundreds of missing strings — correctly. Register and render in
the SAME commit, and keep the registry edit uncommitted while a wave is in flight.
3. **Stage files, never directories.** A registry that lives under the published tree (`site/data/`)
is swept in by `git add -A site`, and `git add site/<locale>/` re-adds generated locale
subdirectories wholesale — which is how default-language bodies end up filed under a locale prefix,
the exact duplicate pattern the whole exercise exists to avoid.
4. **A generator and the pages it produced ship in ONE commit.** CI re-renders with the committed
generator, so an uncommitted generator change IS drift, and a committed generated page the committed
generator cannot reproduce is a red gate on someone else's push.
5. **Figures are carried over EXACTLY.** Every price, currency amount, duration and range on a
commercial page must equal the source: no conversion, no rounding, no dropped range. A price
translated into four languages is a liability, not a translation. Ask each lane to state explicitly
that no figure was altered.
6. **A string that must stay as-is goes in the allowlist, not left equal to its key.** The build fails
on any value identical to its key outside the allowlist (brand names, phone numbers, ISO dates). And
never rebuild a catalog from a translation map: that drops the underscore-prefixed keys and deletes
the allowlist, at which point every legitimately-identical token reports as untranslated.
7. **Lanes mirror shipped terminology.** Point every lane at the already-shipped pages in that
language and tell it to read them first. A term you invented loses to the one already live, and an
invented term in one wave then contradicts the next.
8. **Lanes write ONE catalog file, never commit, and never run the generator in write mode.** Four
lanes share a tree; anything else a lane touches is a collision. A lane that dies mid-run has written
NOTHING unless you told it to save as it goes — a whole-catalog dump at the end means a provider drop
after 400 strings loses all 400. Brief every lane to write its catalog back every ~60 strings (same
`json.dumps(..., ensure_ascii=False, indent=1, sort_keys=True)` shape) and to re-run the count after
each save, so a killed lane leaves resumable progress and a re-dispatch resumes from the count instead
of starting over. Confirm progress by COUNTING placeholders, never by "repairing" a file you assume is
untouched. Keep the orchestrator as the only writer of rendered pages.
9. **Localized UI has to reach localized destinations.** The switcher must list every locale that has
a page for the current route (and no locale that does not); the header/footer links should resolve to
the localized target where one exists, which is a registry-driven rewrite in the generator rather
than a hand-edit; and a language menu that only opens on hover is a broken menu. Verifying a switcher
by re-reading CSS proves nothing — click it.
   - The trigger is a **button**, never a link to the current page. As a link, the nav's "click while
     closed opens, click while open follows the link" rule reloaded that page on the second click and
     threw the menu away — reported as "it is not a button, it disappears". A language is not a
     destination: the control toggles, always, and the nav handler must treat a button trigger as
     toggle-only while leaving real destinations (Courses, Practice) their two-step behaviour.
   - Coverage is part of the rule, not a later wave. A route with no translation still needs a way
     back to the reader's language: point those entries at the nearest translated ancestor
     (`/sessions/<slug>` -> `/de/sessions`), else the locale home, emit **no** head alternates for those
     targets (head hreflang claims "same page, another language", which a section link is not), and
     exclude checkout-style flows where changing language mid-task loses the reader's work. "The
     switcher is absent on most pages by design" is the wrong answer — it is the same defect seen from
     the other side.
   - **An alternate must be an EQUIVALENT page, so identify what each URL IS before moving a cluster.**
     A translated article is not a translated service page: on `tantrastudio.app` the `/de`, `/es`,
     `/fr` and `/ru` Ubud URLs are translated ARTICLES (their slugs are the article's own translation),
     so a cluster whose `en` + `x-default` point at the source ARTICLE is CORRECT and re-pointing them
     at a service or location page would be a real hreflang error — which search engines drop, taking
     the whole cluster with it. Read each alternate's `<h1>`, its canonical and its
     `BlogPosting`/article markers BEFORE proposing the edit; the page type you want the cluster to be
     is not the page type its alternates are, and a cluster edit planned from a summary of what those
     URLs probably are is a plan to break a working cluster.
10. **Never manufacture the matrix.** One area×modality×language page grid, or copy that survives
find-and-replace of the place name, is the scaled-content-abuse pattern this whole pipeline is
supposed to avoid. Localization multiplies real pages; it never justifies templated ones.

## Resuming a stalled wave

A wave is a multi-hour, multi-lane job and it gets interrupted: provider drops kill lanes, and the
session that was orchestrating it can die with an unanswered "is this complete?". Resume by measuring
the ARTIFACTS before touching anything.

```bash
cd <worktree> && git log --oneline -1 && git status --porcelain | head -20
for l in ru fr es de; do python3 site-tools/gen-locales.py --locale $l --check; done   # the gap, per locale
python3 site-tools/gen-locales.py --locale <l> --missing > /tmp/missing_<l>.txt         # the lane's worklist
```

- **The generator's `--check` output IS the gap**: `<locale>: N missing, M untranslated, K not in
  sitemap.xml`. `--missing` then prints every untranslated source string prefixed with its route —
  hand that file to the lane as its worklist instead of making it re-derive the set.
- **An interrupted wave leaves a recognizable shape**, and it tells you which step died: the registry
  edit uncommitted, the default-language pages already carrying generated hreflang + switcher blocks,
  the locale pages rendered but UNTRACKED, and the catalogs holding stubbed keys. Check all four
  before concluding anything; the transcript will not say it.
- **Untranslated counts that are near-identical across every locale are the signature of a stubbed
  wave whose lanes never wrote** (rule 8). Re-dispatch lanes; do not go hunting for a subtler cause.
- **Do not re-render mid-resume.** Rendering from a partially translated catalog writes
  placeholder-bodied pages that the next `--check` reports as drift, which reads like a generator bug
  and buries the real gap. Translate, confirm the counts are zero, render once.

## When a gate fires on translated content, suspect the gate first

Two classes, both live-tested:

- **A placeholder-token finding that names a legitimate word in the page's language** is a matcher
bug: an `IGNORECASE` token list collides with ordinary vocabulary (Spanish "todo" matched `TODO`).
The error band cannot absorb that false positive, and it recurs in every language added. Match
ALL-CAPS tokens case-sensitively; see `structured-data-ci-gate` rules 17 and 30.
- **An identity/duplicate finding on a translated page** usually describes a near-duplicate in the
SOURCE language: two English strings differing by an article translate to ONE target sentence, the
catalog collapses them, and two nodes end up sharing a name with conflicting values. Fix the source
duplicate and re-capture that route's baselines in every locale.

## Landing traps: one region, several owners

Localizing a route means its page stops being owned by one generator. These four traps all present as
"the translated page is wrong" and are all really ownership bugs. Each was caught by a gate, not by
review — assume the next wave will meet its own variants.

- **A locale route reaches the sitemap only through the sitemap generator's explicit route list.**
  Article globs cannot see locale-prefixed paths, so a `--write` silently DROPS every new localized
  URL while reporting success. Add the entries mirroring the default route's priorities, then diff the
  URL set both ways (nothing lost, only the N new ones added) — a count alone hides a swap.
- **A page whose head is owned by another generator cannot keep its hreflang alternates.** If the
  alternates land inside a region another generator re-renders wholesale (right after the canonical),
  that render deletes them and the default-locale page ships advertising nothing while its translations
  advertise it — a one-directional cluster, which search engines drop. Fix it in the region's owner:
  carry through what it does not own instead of regenerating it, so the locale generator stays the
  alternates' single writer and both `--check`s agree on the same bytes in either order.
- **A generator that renders a page from scratch deletes regions it does not own.** A generated hub
  or magnet page carries no language switcher in its own template, so a switcher another tool wrote to
  disk vanished on the next write — with every gate still green, because each check verified its own
  region. The page's owner must carry the other owner's region through explicitly, and "last writer
  wins" is a claim about *regions*, not about whole files: the last writer still has to preserve what
  it does not regenerate. Corollary: a switcher census (`grep -rl '<div class="nav .*lang-switch'`) is
  the cheap proof, and it has to be run AFTER the last writer.
- **Structured data must be localized for the page's OWN url, not only for the article node type.**
  If the rewrite only patches the article type, the page-level graph keeps the default-locale URL and
the localized money pages fail the structured-data canonical-align rule in the ERROR band (root
  `WebPage` url ≠ `<link rel=canonical>`). Rewrite any self-URL and self-URL-plus-fragment (`#service`,
  `#breadcrumb`, `#faq` `@id` refs, the breadcrumb's last item, a `Service.url` on a non-article page)
  and set `inLanguage` on page-level nodes. Leave the site ROOT alone: on a locale homepage the
  Organization/WebSite nodes legitimately point at the site root, not at the page.
- **A localized copy of a data-generated page needs BOTH an exemption and a parity gate.** A
  translated price guide is not "a hardcoded visible price" (same page, another language) so the
  money-figure gate must exempt it — but the exemption alone converts a loud failure into a silent
  one: change a number in the data and the default page updates while the translations keep quoting
  the old one, in languages nobody on the team can proofread. Add the other half: compare the
  localized page's money tokens against the data-generated page's, COUNTED not set-compared (a dropped
  duplicate is a dropped price cell), keep the token pattern narrower than the prose pattern ("per
  hour" is prose and legitimately rewritten, "$250" is a published figure), and prove the gate fires
  with a negative control that perturbs one figure. Mirror any exemption list the repo pins to a
  second copy (a browser-test helper) or that copy's own test fails.

## Verifying a wave live

Per new URL: HTTP 200; `<html lang>` matches the prefix; `<title>` and H1 read in-language; the
switcher lists every locale that has this route; the URL is in `sitemap.xml`. Then say the honest
thing about scope: routes outside the wave still link to English pages, and that is correct until
their wave ships — a reader who switched language and landed in English is seeing unfinished
coverage, not a bug, and naming which routes are localized versus pending prevents a repeat report.

## Support files

- `templates/locale-lane-brief.md` — fill-in briefing for one translation lane (the counting
one-liner, the format contract, the editorial rules, the incremental-save cadence, the `--check`
verify command, the required report shape).
