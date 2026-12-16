---
name: market-figure-verification
description: Use when publishing third-party prices or rates.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, pricing, market-data, provenance, verification]
    category: research
    related_skills: [grounded-citations, media-asset-verification, research-lane-execution, multi-lane-research-orchestration]
---

# Market Figure Verification

## Trigger

Use when numbers gathered from the outside world are about to be published, compared, or acted on: price
guides, competitor rate cards, benchmark tables, market ranges, cost estimates, "what does X charge"
questions, and any research lane whose output is a figure rather than a claim.

Also use when a deliverable puts YOUR figures next to THEIRS, because that is where claim-scoping breaks.

## The four things every figure carries

```text
figure = value + basis + source + date
```

- **value** — the number as the source states it, quoted verbatim.
- **basis** — the unit, duration, or scope the number was quoted for (per hour vs per session, 60 vs 90
  minutes, single vs four hands, per person vs per couple).
- **source** — the URL of a page that was actually fetched, not a search-result description.
- **date** — the observation date, plus the FX rate and rate date when a currency conversion happened.

A figure missing its basis cannot be compared with another figure and must never share a column with one.
A figure missing its source cannot be published at all.

## Procedure

1. **Sharpen the question into a comparable unit before searching.** Decide the basis the answer needs
   ("90-minute session, one practitioner, in the local market") and have the lanes report that basis. If a
   source publishes a different duration, record the difference instead of interpolating silently; an
   interpolated number is arithmetic, not a published rate, and must be labelled as such or dropped.
2. **Brief lanes to return structure, not prose.** If delegating, require per figure: value, basis, verbatim
   quote, source URL, observation date, confidence, and an explicit note when nothing was findable for a
   location. A lane that returns a confident band with no quote is a weak verdict, not a finding.
3. **Verify the link yourself before publishing.** A subagent summary is a self-report: open the source URL
   for anything load-bearing and confirm the quote is on the page. Fetch it, do not trust the excerpt.
4. **Run the independence test.** Before a set of numbers becomes a "market range", check that the sources
   are genuinely separate operators. One operator publishing near-identical rate cards across many cities is
   ONE source. Tell-tale signs: shared page architecture, a shared intake or booking-survey URL, a uniform
   stated hourly rate across cities. Label such figures as that practice's published rate, not the city's
   market.
5. **Split tiers and never blend them.** Service markets routinely carry a professional/wellness tier and a
   transactional tier in the same search results, with the transactional tier dominating the rankings. State
   which tier a figure came from, and drop a market entirely when only a tier you would not stand behind is
   findable: publishing no figure is the honest option and is usually the right one.
6. **Prefer exclusion over conversion.** If a market's only sourceable numbers are ones you would not print,
   leave the location in a coverage list with no figure attached rather than filling the row.
7. **Scope your own claims against theirs.** When your numbers appear on the same page as third-party
   figures, keep every promise about your own pricing scoped to what you actually sell. A blanket statement
   ("nothing here is published below X") becomes false the moment a comparison row sits under it; rewrite it
   to name the subject ("no rate the studio publishes for its own sessions is below X") instead of leaving
   two contradictory claims about the same figure.
8. **Keep sources as an audit trail.** Hold URLs and observation dates in the data file that renders the
   output. If the surface prints attribution, print domains as text rather than outbound links, and keep the
   list of excluded markets with the reason for each exclusion.
9. **Fail closed where a generator renders the numbers.** Refuse to write a row with no source URL or no
   observation date, validate the shape, and keep the exclusion decision in data rather than in prose.

## Evidence contract

Handoff for a price or market deliverable states: the base unit and duration compared; per city or item the
value, basis, source URL and observation date; which figures are one operator's rate card rather than
independent corroboration; the FX rate and date for any conversion; which markets were dropped and why;
and the count checked (N locations researched, N published, N excluded).

## Pitfalls

- **Counting one operator as several sources.** Multi-city rate cards from a single operator corroborate
  nothing; verify independence before calling anything a market range.
- **Dropping the basis when a number travels.** A value copied from a 2-hour session into a 90-minute column
  is a fabricated comparison even though every individual quote was real.
- **Blending tiers into one band.** Merging a professional tier with a transactional tier produces a range
  that describes neither and misleads whoever prices against it.
- **Interpolating and presenting it as published.** Midpoints derived from published tiers are arithmetic;
  label them or omit them.
- **Silent currency conversion.** Quote the original amount and the converted amount with the rate and date,
  and prefer the operator's own stated USD figure when they publish one.
- **Treating a subagent's summary as the source.** The quote and URL must survive the handoff, and a
  load-bearing number gets fetched again by whoever publishes it.
- **Letting the strongest-sourced tier hide the rest.** A well-documented tier in one city does not license a
  thin guess elsewhere in the same table.
- **Publishing other people's numbers as your own.** Every comparison row is labelled as the other party's
  advertised rate, collected on a stated date.

## Verification checklist

- [ ] Every published figure has value, basis, source URL and observation date.
- [ ] Independence checked; single-operator rate cards labelled as such.
- [ ] Tiers separated and stated; markets with no defensible tier excluded, with the reason recorded.
- [ ] Full source list retained in the data file; the audit count reconciled (researched vs published).
- [ ] Row-shape validation refuses a figure with no source or no date.
- [ ] Your own pricing claims rescoped to what you actually sell, with no blanket promise left above a
      comparison table.
