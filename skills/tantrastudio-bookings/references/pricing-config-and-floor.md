# Pricing is config-driven — the floor, the kinds, and the claim-scope rule

## The mechanism

Every published price and price claim on `tantrastudio.app` comes from one file:

    site/data/pricing.json

`site-tools/gen-pricing.py` renders it into the `GEN:PRICING-*` regions of
`site/pricing.html` and the `GEN:PRICING-BULLET` region of `site/llms.txt`. CI runs
`gen-pricing.py --check` (and `gen-sitemap.py --check`), so a hand-edit inside a
generated region fails the build.

**Never hand-edit a generated region, and never hardcode a price or a price claim in a
template.** Wording that appears in more than one place belongs in a `templates.*` key
(`templates.floor_clause` is the single source for the floor sentence; it used to live
inside `gen-pricing.py` and drifted).

`site/data/pricing.json` is itself a **served, crawler-readable surface**
(`/data/pricing.json` → 200). Treat every field as public copy.

## Kinds — this is what makes the floor honest

The floor does NOT apply to "tantra". It applies to **tantra massage**, and every row
carries an explicit `kind`:

    kind                 example                floor?
    tantra-massage       $250 / 90 min          YES — enforced, exit 3
    tantra-teachings     $200 / 2 hours         no — a different practice
    sound                from $100              no
    (Access Bars)        $100                   no — not tantra at all
    private              3-hour session $1,000  no

Markets with published figures: Ubud/Bali (Indonesia) $250–$500, Goa (India) from $250,
Miami (United States) from $300, all `kind: tantra-massage`. Everything else publishes
no figure by design.

Teachings being separate is not cosmetic: a $200 teaching session sitting under a
blanket "no tantra figure below $250" claim made that claim FALSE. Keep the kinds
distinct so both the floor and the claim stay true.

## The floor is enforced, and widening it is an error

`floors = { tantra_massage: 250, applies_to: ["tantra-massage"], ... }`. Any tier or
market whose `kind` is in `applies_to` with a `from` below the floor is a hard failure
(**exit 3**) and the page is **not written**.

    python3 site-tools/gen-pricing.py          # writes; exits 3 on a floor violation
    python3 site-tools/gen-pricing.py --check   # verifies sync; CI gate

There is a deliberate **anti-widening guard**: a `kind` whose name contains
"massage" but is NOT listed in `floors.applies_to` is an **exit 2** error. Otherwise
someone could add `tantra-bodywork-massage`, omit it from `applies_to`, and quietly
publish a sub-floor massage price. If you add a massage-flavoured kind, you must add it
to `applies_to` deliberately.

## The claim-scope rule (learned the hard way, twice)

An absolute claim about the whole DOMAIN is usually false, because this site publishes
prices in more than one place: `/pricing` (config-driven, floor-enforced) and the
per-practitioner pages under `site/team/<slug>/` (hand-authored, practitioner-approved,
**not** under the config floor).

Both of these happened:

1. `/pricing` said "no tantra figure is published below $250 ... **in any city**" while
   `/team/zarya/tantra-massage-for-women` published a tantra massage at `$150 USD`.
   Fixed by scoping to "this guide".
2. Then introducing the $200 teaching figure made even the scoped "no tantra figure"
   wording false. Fixed by scoping to **tantra massage**.

So: scope to what the config actually controls, and re-check the claim every time you
add a kind or a figure. Scope it — never weaken it into vagueness, never delete it.

Before publishing any price claim, check it against the live team pages:

    for u in /team/zarya/tantra-massage-for-women /team/zarya/tantra-for-two; do
      curl -s "https://tantrastudio.app$u" | grep -o '\$[0-9][0-9,]*' | sort -u; done

If the floor should hold site-wide, that is a **pricing decision for Max** — raise the
team-page prices deliberately. Do not silently bend the claim to match them, and do not
edit a practitioner's approved prices to make a marketing page consistent.

## Verifying a pricing change (do it this way)

Capture the rendered page BEFORE the change and diff the price-token multiset after.
This separates "wording changed" from "a number moved", which is the thing that matters:

    curl -s https://tantrastudio.app/pricing > /tmp/before.html
    # ...apply and deploy...
    curl -s "https://tantrastudio.app/pricing?cb=$RANDOM" > /tmp/after.html
    python3 - <<'PY'
    import re, collections
    f = lambda p: collections.Counter(re.findall(r'\$[0-9][0-9,]*', open(p).read()))
    a, b = f('/tmp/before.html'), f('/tmp/after.html')
    print({k: (a.get(k, 0), b.get(k, 0)) for k in set(a) | set(b) if a.get(k, 0) != b.get(k, 0)})
    PY

Expected additions only for a new figure; anything else moving is a bug. Note the
trailing comma is part of the token, so the same number appears under two keys —
compare families, not keys.

Also prove the floor still fires by mutating a copy of the shipped tree, not the tree
itself: set a tantra-massage `from` to 249, confirm exit 3, and confirm the output files'
sha256 are unchanged (nothing written).

## Pipeline gotcha that hid this page for a while

`bump-asset-versions.py --check` failing (an asset whose content changed but whose `?v=`
token did not) **stops the publish job before the deploy step**. The result is a
committed-but-never-live page and a live `sitemap.xml` that disagrees with the repo. If
a page is merged but not live, check that gate first — not the deploy.
