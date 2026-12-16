# Medium tag follower-count research (the tag contract's data source)

The MANDATORY TAG CONTRACT requires "agent-researched, never guessed" tags grounded in
follower counts + volume/competition. These are the reliable ways to get that data (worked 2026-08-27).

## Working method — web_extract on the tag page

`web_extract` (scrapling-backed, NOT the Firecrawl backend) on `https://medium.com/tag/<slug>`
returns the topic header in the page text as:

```
Topic
·
N followers
·
M stories
```

Example values captured 2026-08-27:
- `biology` — top science tag, huge reach (the anchor; dense active content)
- `synthetic-biology` — 241 followers · 1K stories
- `astrobiology` — 70 followers · 530 stories
- `bioethics` — active (the #1 story was literally "…and the risks of mirror-life")
- `origin-of-life` — active (Starts With A Bang, RNA/lipid/metabolism-first threads)

Notes:
- The `medium.com/tag/<slug>` page is large and the topic header can sit in the truncated
  middle — `web_extract` saves the full page to `~/.hermes/cache/web/…`; page through it to
  read the "Topic · N followers · M stories" line if the head/tail window missed it.
  **Faster fallback (worked 2026-08-28):** grep the SAVED cache file for the count directly —
  `grep -iE "followers|stories" ~/.hermes/cache/web/medium.com-*.md | grep -iE "[0-9.]+[KM]? followers"` —
  rather than re-fetching or page-walking. The `web_extract` result also surfaces the slug
  in the `<title>`; a tag page that returns `<title>Medium</title>` (no tag name) is a
  bot-walled/failed render — the follower line is NOT in that page, don't trust it.
- `web_search` (Firecrawl-backed) is unreliable here — it 403'd in the 2026-08-27 pass.
  Rotate to `web_extract`/scrapling when the tag-research search returns a Firecrawl 403.
- SLUG GOTCHA: the tag slug is the singular/hyphenated form of the tag NAME. `cognitive-bias`
  (483 f · 4.8K stories) is the real slug; `cognitive-biases` (plural) is NOT the topic page
  used by the extractor. When a `web_extract` returns the topic nav but no follower line,
  try the singular slug before assuming the tag has no data.

Follower/story counts captured 2026-08-28 (psychology/social-media piece):
- `psychology` — 9.3M followers · 348K stories (top-5 anchor, top reach)
- `social-media` — 4.3M followers · 284K stories (anchor; the feed is the subject)
- `cognitive-bias` — 483 followers · 4.8K stories
- `propaganda` — 187 followers · 6.8K stories
- `misinformation` — 366 followers · 4.6K stories
- `critical-thinking` — 1.4K followers · 15.7K stories (higher volume/competition)
- `attention` — 137 followers · 6.7K stories
- `bias` — 85 followers · 7K stories
- `media-literacy` — 78 followers · 2K stories (low reach, niche)
- `neuroscience` — active (related-nav shows top stories, count header swallowed)

## Does NOT work

- `curl https://medium.com/_/api/tags/<slug>` — returns a payload the naive parse can't read
  / fails to yield `followers`/`postCount`. Don't burn attempts on it.
- Direct article URLs 403 to curl (RSS is the truth source for those).

## Applying it

For a science piece the canonical 5-set pattern is: `Biology` (anchor, top reach) + 3-4 specific
niche tags each named after a real thread in the article (e.g. `Synthetic Biology`, `Astrobiology`,
`Origin of Life`, `Bioethics`). Never pair two near-identical broad tags (e.g. not Biology+synthetic-biology-only).
