# Listing / Attribute Verification Lane

For sweeps whose deliverable is a table of ITEMS (listings, properties, products, services) with
attributes the user will ACT on: price, feature, availability, location, type.

## Why this lane shape exists

Providers overstate in four predictable places (search facets, auto-generated summary blocks, item
titles, result snippets). A naive sweep returns a large, confident, wrong list. This lane returns a
SMALLER list in which every row is quotable.

## Per-attribute evidence contract

Every boolean or decision-critical attribute carries the substring that proves it:

```json
{
  "sauna": true,
  "sauna_evidence": "Private Sauna / Cedar Barrel Sauna / Custom Cold Plunge",
  "sauna_type": "dry",
  "shared_markers": ["shared sauna", "community hot tub"]
}
```

- No quote -> the attribute is false/null and the row is dropped, or kept as
  `title_only_unverified` and excluded from the headline count.
- `shared|community|communal|resort|public` within ~120 chars of the feature word flips a
  private-feature question to false and must be SURFACED, not silently accepted.
- Availability is its own tri-state verdict: `verified_available | verified_unavailable |
  unverified`. `unverified` is a legitimate expected value — most booking engines will not yield
  it to a scraper, and claiming otherwise is the failure mode this lane exists to prevent.
- Subtypes matter when the user named one, and often get relaxed mid-run. Carry a
  `<attribute>_type` field so a later relaxation (e.g. "infrared is fine too") updates one enum
  instead of triggering a re-crawl.
- Price is a PAIR: `per_night` and `total_2n`. If `total_2n / per_night` is far from the night
  count, `per_night` is a generic card rate, not a date rate — say so in the row.

## Required row schema

    source/platform, name, url, city, state, type, bedrooms,
    <attribute> (bool), <attribute>_type, <attribute>_evidence, shared_markers,
    per_night, total_2n, availability_<dates>, access_method, access_blocked, notes

`access_method` = `scrapling` | `browse` | `search_snippet`.
`access_blocked` = true when the platform walled the fetch. Record the URL you DID find and mark
`title_only_unverified` — a discovered-but-walled row is still a lead; silently dropping it loses
the one thing the lane could still deliver.

## Briefing the lanes (parent side)

1. One lane per disjoint region, or per platform family — never two lanes on the same site family.
2. Never let two lanes drive the same browser daemon. A single persistent headless tab cannot be
   shared: the second lane's `goto` fights the first and both get garbage. Assign the browse daemon
   to exactly one lane (or to the parent) and tell every other lane to use scrapling/`search.sh`.
3. State the EXCLUSION list explicitly ("whole houses/cabins only; no apartments, condos, resort
   units, hotel rooms, studios"). Without it lanes return the easy aggregate inventory.
4. Require the deliverable FILE first, summary second — the summary is what context-cap loses.
5. Cap blocked-platform effort: "max ~2 attempts, then record `access_blocked` and move on."
6. Tell lanes what NOT to trust, with the measured number when you have one. "0 of 45 filter
   candidates actually had the feature" changes lane behavior in a way "be careful" does not.
7. Expect a constraint to be relaxed mid-run. STEER the running lanes (re-stating the relaxation as
   an added field so the JSON stays uniform) instead of stopping and restarting them.

## Verification before reporting

- Re-derive the final table from the lane FILES in code: merge, dedupe by normalized URL, filter,
  sort. Never hand-assemble, and print the counts you are about to claim.
- Keep source sub-counts distinct from the answer. "N passed from source A" is not "N listings".
  State the surviving count AND how many rows died of each reason (wrong type / no feature / not
  available / unverifiable).
- Spot-check the detector against known-negative rows before trusting it at scale; a detector that
  reports everything negative is as suspicious as one that reports everything positive. A verdict
  computed from a page that rendered only partially is not a verdict — check rendered page size
  before scoring, and re-fetch rather than grading a truncated page.
- Keep the raw fetched page per row so a challenged attribute can be re-grepped without re-crawling.
