# Tantra Studio marketing site: generated surfaces, gates and deploys

Depth for `site/` work on `tantrastudio.app`. Site runbook rules live in SKILL.md; this file is the recipe.

## Which tool owns which surface

| Surface | Data file | Generator | CI check |
|---|---|---|---|
| `/pricing` + the `llms.txt` price bullet | `site/data/pricing.json` | `site-tools/gen-pricing.py` | `gen-pricing.py --check` |
| `/jams` + the city jam pages | `site/data/jams.json` | `site-tools/gen-jams.py` | `gen-jams.py --check` |
| `/calendar` (area events) | `site/data/area-events.json` | `site-tools/gen-calendar.py` | `gen-calendar.py --check` |
| Courses dropdown on every page | `lib/courses.json` (+ `site-tools/courses-copy.json`) | `site-tools/gen-courses.py` | `check-courses-nav.py` |
| `sitemap.xml` | the tree itself | `site-tools/gen-sitemap.py` | `gen-sitemap.py --check` |
| `/reviews` | `site/data/reviews.json` | `site-tools/gen-reviews.py` | `test-reviews-generator.py` |

Drift is a CI failure in every row, so the order is always: edit the data file, run the generator, commit both.
A region between `GEN:...:START` and `GEN:...:END` is never hand-edited, and a generator that renders an empty
section must return the marker pair rather than `""` (the splice consumes whatever block it is handed, so an
empty string deletes the markers and the next run exits 2).

## The pricing page contract

`site/data/pricing.json` is the only place a published figure may exist. `gen-pricing.py` renders it into marked
regions of `site/pricing.html` plus `site/llms.txt`, and exits non-zero on:

- `1` — drift: the page and the data disagree (`--check` only).
- `2` — bad input: unparseable data, a missing required key, a kind outside the closed set, a template token the
  token map does not carry, or a page with no marker pair. Nothing is written.
- `3` — floor violation: a figure for a floored practice below `floors.tantra_massage`. Nothing is written.

A `{token}` added to any template string must also be added to the generator's `tokens()` map, or the run is a
hard input error — which is the point: no surface can interpolate a value the data does not carry.

Two data blocks are deliberately separate and must stay that way:

- `markets[]` — cities where the **studio** publishes a rate. Floored; each entry carries `kind`.
- `market_context.cities[]` — rates **other practices** advertise, so a visitor anywhere can check a quote.
  Not floored, and required to carry `sources` (at least one http URL), `observed`, `basis` and `citations`
  (the domain list printed on the page). A city that already has a studio rate in `markets[]` may not appear
  here, and the generator enforces that.

`worldwide.network_cities[]` is the referral network's coverage. It renders into the page text and into
`Service.areaServed`, and carries no figure by design. Add a city there when the network covers it; add a row to
`market_context` only when you have a fetched, published rate for its professional tier.

Do not add a market-context row for a city whose searchable "tantra massage" market is dominated by
transactional or erotic listings. Keep the city in `worldwide` with no number: a figure sourced from that tier is
both inaccurate and reputationally wrong for this brand.

If the page states a floor or minimum for the studio's own service, adding other providers' numbers means
rescoping that sentence to the studio's rates in the same edit. Publishing both leaves a claim the page's own
numbers contradict.

## Copy rules for money pages

- A market figure must read as the other practice's, never as the studio's. State, in the same block, that the
  studio publishes no rate for those cities and who confirms the price there.
- A general query ("how much is a massage in Bali") must not be answered only with the studio's premium figure.
  Give the ordinary local range first, then say which band the studio's own rate belongs to, so the reader sees a
  category difference instead of a markup. Leaving the reader to discover a 10x gap later is what makes a
  premium price look like a trick.
- Never dismiss a cheaper number and never use the stock "it is not X, it is Y" construction. Say what to
  compare: who delivers it, how long it runs, what it includes.
- Money copy uses concrete nouns. "Published ranges, not final quotes" survives a reader; "ranges, not
  invoices" does not, because an invoice is not a price.

## Language pass (Max's "some language is unclear")

Grep the rendered page for this class before declaring a copy task done. All of these shipped on `/pricing` at
once and each is invisible to a validator:

- an ungrammatical plural duration injected from data (`a 2 hours teachings session`)
- a comparative with the preposition missing (`ranges $250-$500` instead of `ranges from $250 to $500`)
- a count that reads as filler and hides the point (`3 places across 3 countries`)
- a name used before it is defined (`the network` for the referral network)
- an enumeration that omits a member listed elsewhere on the same page ("outside Ubud or Goa" while Miami has
  its own section)
- a per-row phrase that contradicts a neighbouring row's phrasing for the same concept
- a link whose anchor text restates its target instead of labelling it (`see the minimum`)
- the same defensive sentence repeated in five sections, which reads as evasion rather than precision

Fix these in the data file, not the HTML, and re-render.

## Full local gate set before any deploy

```bash
python3 site-tools/validate-site.py
python3 site-tools/check-external-images.py    # external image URLs + local /assets/ refs
python3 site-tools/check-card-pricing.py
python3 site-tools/check-analytics-wiring.py
python3 site-tools/check-html-structure.py
python3 site-tools/check-links.py              # href only — this is why the image gate exists
python3 site-tools/check-courses-nav.py
python3 site-tools/check-jsonld.py site
python3 site-tools/gen-pricing.py --check
python3 site-tools/gen-sitemap.py --check
python3 site-tools/gen-jams.py --check
python3 site-tools/bump-asset-versions.py --check
git diff --check
```

`check-card-pricing.py` bans visible hardcoded prices site-wide with an exemption list; `/pricing` is on that
list, every other marketing page is not. A new price-bearing page needs a deliberate exemption entry that
records why, not a loosened regex.

### Canary any gate you write

A gate that cannot fail is worse than no gate, because it gets cited as proof. Before trusting one, run it
against a scratch tree holding the defect it claims to catch:

```bash
mkdir -p /tmp/canary && printf '<html><img src="https://images.unsplash.com/photo-DEAD-ID"></html>' > /tmp/canary/x.html
python3 site-tools/check-external-images.py /tmp/canary   # expect exit 1
```

Exit 1 means it caught the defect, exit 2 means the invocation is misconfigured; exit 0 on the scratch tree
means the gate is measuring nothing. Build the canary for each defect class the gate claims to cover, and probe
both directions: a missing local asset and a dead external URL are different code paths in the same script.

`check-external-images.py` exists because no other gate reads `<img src>`: `check-links.py` walks `href` only,
so a dead CDN id or a renamed local asset renders broken while every validator stays green. When writing a
collector for it, remember that a regex whose only capture group is the URL returns plain strings from
`findall` — indexing a match yields a single character — so assert every captured value starts with `http(s)://`
and exit 2 when one does not. A CDN answers a Range request with `206`, which is healthy, not a warning.

## Deploy and verify

Pushing `main` triggers `Publish Marketing Site` (`publish-site.yml`), whose publish job runs on
`[self-hosted, mini]` and deploys with `wrangler pages deploy site --project-name=tantra-studio --branch=main`.

Traps, in order of how often they bite:

1. **A cancelled run is not a deploy.** `concurrency: cancel-in-progress` means each newer push to `main`
   cancels the queued run, and a busy mini runner leaves runs `pending` indefinitely. Read the conclusion
   (`gh run list --workflow="Publish Marketing Site" --limit 5`) before saying anything shipped.
2. **A hand deploy needs a clean committed tree.** `site-tools/publish.sh` aborts on uncommitted files under
   `site/`, `site-tools/`, `functions/` or the workflow — on purpose, because CI deploys the committed tree and
   would otherwise clobber them. Commit, then run it from a worktree synced to `origin/main`.
3. **Export the account id** (`CLOUDFLARE_ACCOUNT_ID`) when the CLI is logged into several accounts, or the
   deploy stops on an interactive picker.
4. **A rejected push means the deploy you fire next builds someone else's commit** — rebase onto the remote tip
   and push again before deploying.

Then verify by marker on the custom domain, never on the `*.pages.dev` alias:

```bash
curl -sS https://tantrastudio.app/pricing | grep -c "Cities with a published rate"
curl -sS https://tantrastudio.app/blog/ | grep -o 'photo-[0-9a-f-]*' | sort -u | head
curl -sS -o /dev/null -w "%{http_code} %{content_type} %{size_download}\n" -L "<image-url-from-the-live-page>"
```

Assert the new strings are present **and** the replaced strings are gone: the negative assertion is what catches
a stale deploy still serving the old copy.

When checking a live image, resolve a relative `/assets/...` path against the host first
(`https://tantrastudio.app/assets/...`). Curling the bare path returns a transport error and reads like a broken
image that is actually fine. For browser truth, force every `loading=lazy` image eager and assert
`naturalWidth > 0` on all of them — that separates a broken reference from one the fold never loaded.
