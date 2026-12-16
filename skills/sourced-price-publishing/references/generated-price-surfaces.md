# Generated price surfaces: mechanics

The publishing rules live in SKILL.md. This file is the mechanics for a page whose numbers are rendered from a data file — the shape most public price and comparison pages end up with.

## The shape

A static HTML page carries the copy and the layout, with explicit marker pairs delimiting each generated region:

```html
<!-- GEN:PRICING-META:START -->   ... title, description, og/twitter
<!-- GEN:PRICING-JSONLD:START --> ... the whole ld+json graph
<!-- GEN:PRICING-SUMMARY:START --> ... intro prose
<!-- GEN:PRICING-TABLE:START -->   ... the practice/price table
<!-- GEN:PRICING-MARKETS:START --> ... the per-city section
<!-- GEN:PRICING-FAQ:START -->     ... the on-page FAQ
```

A renderer script reads a JSON config (`site/data/<surface>.json`), substitutes `{token}` placeholders, and splices each rendered block between its markers. A crawler-facing bullet in `llms.txt` is usually generated from the same config. The config is the single source of truth: the page must contain no figure the config does not.

Typical exit codes, and they matter because the deploy workflow gates on them: `0` rendered / in sync, `1` drift (`--check` only), `2` bad input (unparseable config, bad shape, unclassified entry kind, missing marker), `3` a policy or floor violation — nothing is written.

## Editing recipe

1. **Prove the config round-trips before rewriting it.**

```python
raw = open(path, encoding="utf-8").read()
obj = json.loads(raw, object_pairs_hook=collections.OrderedDict)
out = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
assert out == raw, "formatting churn — edit by targeted replacement instead"
```

If that assertion fails, do targeted string replacement (or the patch tool) rather than a re-dump, or the diff becomes an unreviewable reformat of a whole config. Keep key order and newline conventions intact while you are there.

2. **Edit the config, not the HTML.** Insert new fields next to the field they belong with (a per-row source list beside the row's own price), so a future reader sees the provenance where they see the number.

3. **Extend validation in the same change as the data.** Rules worth having, each of which fails the run rather than rendering something wrong:

- required top-level blocks and required fields within them;
- a closed set of "kinds" (practice types); an unknown kind is an input error, so nothing can be published under a kind the policy logic has never been taught about;
- a floor or ceiling on any figure the brand promises not to publish beyond, checked against *every* entry whose kind is in the governed set — and a guard the other way round too: a kind whose name reads like the governed practice but is not in the set is an input error, so a rename cannot quietly escape the rule;
- a third-party block whose rows need ≥1 `http` source, an observation date, `low <= high`, positive integers, and a city that does **not** already appear in your own published block;
- token resolution: substitute every `{token}` and fail on an unknown one. Add the token to the map (for example a `{reviewed}` date token) rather than hard-coding the value into a template string, so all surfaces move together.

4. **Render, then check.**

```bash
python3 site-tools/gen-<surface>.py          # writes the page + crawler files
python3 site-tools/gen-<surface>.py --check  # proves the tree matches the config
```

5. **Run the whole gate set the deploy workflow runs**, not just the validators you remember: the config-surface `--check`, site validation, link checks, structured-data parse, HTML structure, analytics wiring, sitemap and other registry generators' `--check`, asset version check, and `git diff --check`.

## Pitfalls that cost a cycle each

- **An always-splicing renderer consumes its own markers.** If a block returns an empty string, the splice removes the `START`/`END` comments too, and the next run dies on "missing marker". When there is nothing to render, return the marker pair itself:

```python
if not rows:
    return "\n".join([start, end])
```

- **A price page is usually exempt from the site's "no visible prices" rule by an explicit allowlist.** Check the exemption list in the card/price checker and add the page there deliberately, with the reason, rather than loosening the pattern for the whole site.
- **The crawler surfaces are generated too.** `llms.txt` bullets and the JSON-LD `@graph` are rendered from the same config; a region list such as `areaServed` should be derived from the data (published markets plus coverage cities, deduped) so it cannot drift from the page. Keep third-party market rows out of your own offer/`AggregateOffer` schema — schema asserts *your* price.
- **Structured data uses a range-shaped type (`AggregateOffer`) for ranges.** An `Offer` asserts one fixed price for something you only ever quote as a range.
- **Search snippets lag.** Say so instead of promising immediate index changes.

## Narrow-layout verification without a viewport override

A CLI browser session usually cannot resize the window, so `innerWidth` reports whatever it opened with and a "390px check" measures nothing. Clone each section into an offscreen 390px holder inside the live page and compare scroll widths:

```js
const holder = document.createElement("div");
holder.style.cssText = "width:390px;position:absolute;left:-99999px;top:0;";
const clone = section.cloneNode(true);
clone.querySelectorAll("script").forEach(s => s.remove());
holder.appendChild(clone);
document.body.appendChild(holder);
// holder.scrollWidth === clone.scrollWidth === 390 means no page-level overflow
```

Also assert `getComputedStyle(wrap).overflowX === "auto"` on each table wrapper, that every `href="#..."` resolves to a real `id`, and that the widget is present. A wide table inside a scrolling wrapper is correct; page-level overflow is the failure. On a static file server a clean-URL route (`/pricing`) 404s — load `/pricing.html` for layout QA and do not report that 404 as a bug.

## Worked example: a worldwide price guide

A published rate guide started with three cities and a sentence saying no figure exists anywhere else. The improvement expanded it in two labelled halves: the studio's own published ranges per city (unchanged, still governed by the enforced floor), and a separately labelled market-context block of other cities' advertised rates, each row carrying source URLs, an observation date and its basis, with the segments whose searchable market is transactional omitted on purpose. The demand evidence for which cities to add came from the repo's search-console export, not from intuition. The one sentence that had to change was the absolute floor promise, which was rescoped to the studio's own figures.
