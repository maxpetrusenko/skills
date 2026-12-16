# Hero Candidate Sourcing + Conversion Framing (verified 2026-08-21)

Session: iodized-salt article ("The Easiest Way to Make the World Smarter Was Already in Your Kitchen") — Max asked for "a better image that converts (hero)" with reasons.

## What failed on the existing hero (why Max asked)

Vision review of the live hero (dropper over salt pile, "IODINE" + "SMART IS IN THE SALT" glitch overlay):
- Too literal/clinical: shows the mechanism, not the outcome. Article promises "easiest way" — the lab dropper reads as complex, the opposite of easy.
- White powder pile on dark surface = drug-adjacent connotation.
- Zero human payoff: no faces, no children, no "smarter" outcome.
- Glitch text overlay adds noise, not meaning.

## Conversion framing rule

The hero should mirror the TITLE's emotional promise, not the article's mechanism.
- Title hook "already in your kitchen" -> warm, everyday, human imagery (kitchen table, family, meal).
- Then the human payoff lane (children/families stop scrolls — verified vision: faces beat objects).
- Then the clever metaphor (e.g. a classic salt shaker whose silhouette reads as an incandescent lightbulb = "make the world smarter"; this was the strongest candidate).
- Avoid: clinical macros of the mechanism, powder piles, glitch/stylized text overlays.

## Factual-accuracy check (new pitfall)

A beautiful McCormick "Sea Salt Grinder" photo (hand holding it at a meal, warm bokeh) was REJECTED on factual grounds: sea salt is typically NOT iodized. Using it for an iodized-salt article undermines credibility with informed readers.
- For iodized-salt pieces: prefer plain table salt in a shaker/box; gourmet/artisanal sea salt is misleading.
- Always check what the label actually says (via vision_analyze on the downloaded candidate) before ranking.

## Unsplash candidate acquisition (working path)

Unsplash search pages are JS-rendered: plain curl and web_extract return empty/partial HTML.
Working path:
1. scrapling MCP `fetch` on the search URL: extraction_type=html, main_content_only=false, timeout ~45000, wait ~3000.
2. Result spills to ~/.hermes/cache/spillover/call_*.txt (1MB+). Read it with execute_code (json.loads the envelope, then `json.loads(data["result"])["content"][0]`), NOT re-request.
3. Extract slug->image pairs:
   `re.findall(r'<a[^>]+href="(/photos/[^"]+)"[^>]*>\s*<img[^>]+src="(https://images\.unsplash\.com/(?:photo|file)-[A-Za-z0-9_-]+)[^"]*"', html)`
4. Download candidates at viewable resolution for vision ranking:
   `https://images.unsplash.com/photo-<ID>?w=1400&q=80&auto=format&fit=crop`
5. Rank with vision_analyze (one call per image or batched), asking specifically: warm vs clinical, subject accuracy, scroll-stop potential, fit to the article argument. Never rank from search-page thumbnails.

Note: page-level og:image extraction from Unsplash photo pages via curl returns empty (JS). Use the search-page parse above.

## Wikimedia Commons API (archive/historical lane)

Works with plain curl + proper UA:
`https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=<query>&gsrnamespace=6&gsrlimit=8&prop=imageinfo&iiprop=url|extmetadata|size&iiurlwidth=1200&format=json&origin=*`
- Use iiprop=extmetadata to get LicenseShortName + description in the same call.
- Pitfall: many hits are PDFs (books) or clinical deformity photos (goiter/cretinism). Those are NOT conversion material for a public-health hero — filter hard. Historical hero candidates from this lane are rare; prefer Unsplash warmth + FLUX generation for metaphors.

## Verified winners from this session (for reference)

- Lightbulb-silhouette salt shaker, B&W minimal (Unsplash i3wFM-9MvAs) — top pick: encodes "smarter" visually.
- Warm farmhouse S&P shakers, "salt" label sharp, wood + subway tile (Unsplash 4-AW5dcysAY) — safe warm-literal.
- Mother + child breakfast (Unsplash fgZB3D0kXig) and joyful kid eating (Unsplash YLNgzGPxnuk) — human payoff lane.
- Salt cellar + bread top-down (Unsplash qnwdVibRe6k) — warm but reads gourmet; weak for iodized article.
- Rejected: McCormick sea-salt grinder (factually wrong), moody B&W picnic table (melancholy), dropper/lab macro (current hero).
