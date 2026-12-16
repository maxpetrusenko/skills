# Luma event operations — resolving the live event and writing its copy

Both halves of the ticket surface: making the site's link always point at the next
event, and writing copy onto the event itself. The site contract is in SKILL.md;
this file carries the recipe and the copy checks.

## Resolving the next event (build-time)

Two files, both committed:

```
tools/luma_next.py      resolves the next upcoming event URL
tools/... or build/     link_luma.py rewrites the managed block in content_marketing.py
```

`tools/luma_next.py`:

- Fetch `https://luma.com/<calendar-slug>` with a browser User-Agent. The page is
  public; no key, no login, no API token.
- Luma inlines the upcoming events as JSON in that page. Each event carries
  `"start_at":"<UTC ISO-8601>Z"` and a short `"url":"<slug>"`. Pair them with one
  regex that allows a bounded gap between the two fields (~600 chars, `re.S`); the
  fields sit in the same event object.
- Parse `start_at` with `datetime.fromisoformat(value.replace("Z", "+00:00"))`, keep
  only entries strictly in the future, de-duplicate by slug keeping the earliest
  start, sort ascending, return the first.
- Print the URL on stdout, diagnostics on stderr. Exit 0 with a URL, 1 when nothing
  is upcoming, 2 when the page could not be read or the shape changed.
- **Never synthesise a slug.** A fabricated URL is worse than a stale one.

`build/link_luma.py`:

- Run the resolver as a subprocess; on non-zero exit, empty output, or output that
  does not match `^https://luma\.com/[a-z0-9]{6,12}$`, fall back to the current
  `LUMA_LAST_KNOWN` value already in the file.
- Replace the whole managed block (comment header plus the three assignments) rather
  than patching one line, and end the block at the `LUMA = LUMA_LAST_KNOWN` line. That
  makes the rewrite idempotent and makes a half-written block impossible.
- Exit 0 on fallback. A resolver failure must never block a deploy.
- Wire it into `publish.yml` **before** `Build assets`, because the build imports the
  module and the rendered HTML would otherwise keep the previous value.

Verify with: resolver prints the expected next slug; run the rewriter twice and
confirm the second run is a no-op; grep the built `site/` tree and confirm exactly one
Luma slug survives.

Do not try to hit a calendar JSON endpoint with a slug-derived api_id — read the
public page, which is what the resolver above uses and what a browser sees.

## Writing copy onto an event

- **One title per date, unique.** Cloned events share a body until each is written;
  verify every future date, not just the one being promoted.
- **No inherited numbering.** If the series definition on the site gives a first date
  and a count, count the dates before writing "Class N". If the count is unclear, drop
  the number and title by date plus theme.
- **A role is a fact, not an inference.** "Demo guest", "guest teacher", and "host" are
  different claims. Take the role from the user or from the person themselves; a
  message that says what someone wants the *next* class to cover does not make them
  the teacher, and a long friendly thread is not a commitment to appear. If the role
  changed after the copy was drafted, rewrite the paragraph rather than editing the
  noun — everything framed around a demo narrates the wrong session.
- **Keep the practical block stable across dates**: what to bring, guidelines,
  location, price, class-plus-jam split. Only the theme and the partner/teacher
  paragraph should vary.
- **Nothing brand-adjacent leak into event copy.** Run a grep over the finished body
  for the other businesses' vocabulary before handing it over; event pages are public
  and coped from a couple of sentences.

## The copy is two artefacts, and they ship separately

The site and the outreach sender carry the same claim but live in different repos and
files. Changing one and not the other produces a broadcast that contradicts the page
it links to. Before promising a copy change:

1. Write the event body on the platform.
2. Write the short form into the sender template.
3. Fix the site page and the dead/stale link.

Each is a separate deploy or send. Name all three when reporting, and name which are
still staged.
