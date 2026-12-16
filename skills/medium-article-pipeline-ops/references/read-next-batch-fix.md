# Read-next batch fix — worked recipe (2026-08-17, 5-article sweep)

Max's rule (2026-08-16): "for some articles i dont see read next. its always a must."
Every article MUST end with a "Read next:" line pointing at a live, related published
piece (Medium post or maxpetrusenko.com article). This reference is the full
content-only sweep recipe, validated on 5 slugs in one pass.

## Audit

`grep -icE "Read next|useful next read" article-medium.md` per slug → 0 = missing.
Articles already carrying a NON-canonical related line (`*Related: ...*`,
`If this defaults-and-evidence lens is useful, read Max's article...`) still count
as missing — the grep is the gate.

## Step 1 — pick targets ONLY from the live RSS top-10

```bash
curl -s --max-time 30 "https://medium.com/feed/@max.petrusenko" -o /tmp/max-rss.xml
# parse <item> → <title> + <link>, strip ?source=rss-... query param
```

- Direct Medium article URLs return 403 to curl — RSS is the truth source.
- A target outside the RSS window is UNVERIFIABLE = unusable, even if it reads
  topically perfect. Swap it for a top-RSS live piece.
- Never point at: the article itself, hosted previews/mirrors
  (`www.maxpetrusenko.com/medium/<slug>/`), or unpublished previews.
- Live blog posts on maxpetrusenko.com are the fallback
  (`curl -o /dev/null -w "%{http_code}" -L <url>` → 200).

## Step 2 — canonical format and placement

Canonical (seven-dimensions article):

```
For a useful next read, try [Title](https://medium.com/@max.petrusenko/<slug>-<id>), another piece about <theme>.
```

Placement: at the END of the body — BEFORE `## Sources` if a Sources section exists,
otherwise at the very end (just before the `*[Max Petrusenko](http://maxpetrusenko.com/links)...*` bio line).

REPLACE non-canonical related lines (don't append a second line):
- lorem-ipsum had `If this defaults-and-evidence lens is useful, read Max's article
  on the same habit at a larger scale: [Why Most People Are Dead Wrong About Global
  Wealth](...52e70e459cc2).` — target outside RSS window → replaced wholesale.
- phone-dreams had `*Related: [Scientists Have Confirmed What the Body Already
  Knew](https://www.maxpetrusenko.com/medium/youtube-body-thinks-before-mind-bgyi1l1p4nw/)*`
  — pointed at a preview mirror → replaced with the live Medium URL.

## Step 3 — edit round-trip (write locally + scp, never ssh heredoc)

```bash
mkdir -p /tmp/readnext-work/<slug>
scp mini:/Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/<slug>/article-medium.md /tmp/readnext-work/<slug>/
# patch locally (patch tool — apostrophes/quotes survive cleanly)
scp /tmp/readnext-work/<slug>/article-medium.md mini:/Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/<slug>/article-medium.md
```

Verify byte-identical both ends — in ONE ssh session (nested ssh cannot resolve the
`mini` alias from inside the mini):

```bash
ssh mini 'cd /Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles; sha256sum <slug>/article-medium.md ...'
sha256sum /tmp/readnext-work/<slug>/article-medium.md   # compare
```

## Step 4 — re-export + verify (NO version bump, NO re-rate)

```bash
ssh mini 'export PATH=/usr/local/bin:$PATH; cd /Users/maxsmacmini/Desktop/Projects/social-poster && npm run articles:export-public-preview -- --package data/article-workspace/articles/<slug> --article article-medium.md --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs --allow-low-rating'
ssh mini 'grep -oc "useful next read" /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs/public/medium/<slug>/index.html'  # expect 1
```

Entity-tolerant check: the marker `useful next read` has no apostrophe, so a plain
grep works; verify the phrase too (`grep -o "another piece about[^<]*"`).

## Step 5 — commit, push, ONE deploy, live verify

- Scoped commits per slug: `git add -A public/medium/<slug>/` (paths relative to
  nextjs/), `git commit -m "chore: read-next <slug>"` — avoids unrelated WIP.
- One push (`git pull --rebase origin main` if rejected), then ONE
  `gh workflow run 'Cloudflare Pages Fallback Deploy' -R appDevelopment-tech/maxpetrusenko.com --ref main`.
- Live verify (script, not a giant inline chain): per URL — HTTP 200, final
  url_effective ends in `/index.html` (NOT the 404 shell), `notfound_shell` absent,
  `useful next read` count == 1, title fragment correct.

## Validated pairings (2026-08-17)

| Slug | Read-next target | Theme |
|---|---|---|
| youtube-lorem-ipsum-mystery-kl1pdqzqhm4 | Why Your Life Feels Empty Even When You're Never Bored (7c745f2188d8) | familiar surface hiding a bigger problem |
| youtube-phone-dreams-hrzc6na62bo | Scientists Have Confirmed What the Body Already Knew (a6ee8afb8283) | brain/body |
| youtube-real-reason-us-cant-beat-iran-ddbysg0alw | The Tournament That Made Cooperation Look Like a Cosmic Filter (74f94b7f5667) | strategic logic / systems (no live geopolitics piece exists) |
| youtube-humanity-never-leave-solar-system-cyl3x88kegg | The Universe Is Expanding Too Fast, and Nobody Can Explain Why (a23f2177db12) | space |
| youtube-why-you-dont-trust-tap-water-wchwqnoe95w | Plants Are Not Here to Help You Breathe (94634dcb6688) | planetary life-support / health-adjacent |

Deploy run 31994262274 succeeded with correct head_sha; all 5 live URLs 200 + marker.
