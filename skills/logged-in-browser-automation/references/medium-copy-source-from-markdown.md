# Medium Copy-Source Built From Repo Markdown (verified 2026-08-14)

## When to use

The article exists as repo markdown (`medium-automation/articles/<slug>/article-vN.md`
or `article-medium.md`) and there is no clean deployed HTML mirror of the CURRENT
version — or the mirror is an old version (e.g. maxpetrusenko.com/nextjs mirror
still shows v3 while the draft is v8). Do NOT paste from a stale mirror; the
copy-source must match the exact article hash that cleared review.

## Converter recipe

Write a small Python converter (pattern: `/tmp/build_<slug>_copy.py`) that reads
the md and emits bare semantic HTML:

- `# ` → `<h1>`, `## ` → `<h2>`, `### ` → `<h3>`
- `**bold**` → `<strong>`, `*em*` → `<em>`, `` `code` `` → `<code>`
- `[text](url)` → `<a href>` (convert links FIRST, before bold/em, so markdown
  inside link text isn't mangled)
- `![alt](assets/...)` → `<img src="<BASE>assets/..." alt="...">` — ABSOLUTE
  URLs required (relative srcs silently 404 on a different route)
- `- item` → `<ul><li>` list
- Everything else → `<p>`
- Strip code fences; collapse blank-line separators
- Append the Select/Copy-as-HTML button block + script (same as
  `templates/medium-copy-source-builder.py` step 7) so the worker can copy rich
  HTML in one click
- Append the canonical line: `<p><em>This story originally appears at <a href="CANONICAL">maxpetrusenko.com</a>.</em></p>`

Deploy:

```bash
cd /Users/maxpetrusenko/Desktop/Projects/maxpetrusenko.com/nextjs
wrangler pages deploy /tmp/<slug>-copy --project-name maxpetrusenko-nextjs --branch want-mgmt-previews
```

Verify BEFORE dispatching the paste worker:

```bash
curl -sL <BASE_URL>index.html -o /tmp/verify-copy.html
grep -c 'class=' /tmp/verify-copy.html      # must be 0
grep -o '<h1>[^<]*</h1>' /tmp/verify-copy.html  # exact title
grep -c '<img' /tmp/verify-copy.html        # expected image count
# every image URL must return 200
grep -o 'src="[^"]*"' /tmp/verify-copy.html | sed 's/src="//;s/"//' | while read u; do curl -s -o /dev/null -w "%{http_code} $u\n" "$u"; done
```

Worked example 2026-08-14: google-interface article v8 (1783 words, 6 h2,
6 images). Output: 27 `<p>`, 14 `<a>`, 6 `<img>`, 6 `<h2>`, 1 `<h1>`, 0 classes;
all 6 images 200 on want-mgmt-previews branch.

## Pitfall: user-flagged formatting skew (2026-08-14, not yet root-caused)

Max: "remove this line for every article, formatting seems skewed. don't fix now
but think for later." Two candidates in the copy-source footer:
(a) `**Read next ->**` ASCII-arrow line in article markdown, and
(b) the builder-appended italic canonical line "This story originally appears
at...". BEFORE purging from the shared builder/markdown template, confirm which
one actually skews in the live Medium draft (editor URL `medium.com/p/<id>/edit`),
then remove it from the template so EVERY future article benefits.

## Pitfall: story-identity guard in multi-tab Medium settings

When continuation workers run (60-iteration cap splits the flow into multiple
passes), several Medium Story Settings tabs can be open for DIFFERENT articles
(e.g. "The Body Knows Before You Do" settings tab alongside the target draft).
A worker mutating tags/canonical must FIRST confirm it is on the target story:
navigate to `https://medium.com/p/<story-id>/edit`, verify the title, then touch
settings. Never trust "the open settings page" without checking story ID — a
worker once risked setting the canonical on the wrong story.
