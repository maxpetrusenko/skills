# Page-structure gate — the "page looks unformatted" class

Read when: Max reports a page as unformatted / broken / "like a wall of text", or
when adding a page-structure check to CI.

## The bug that produced this gate

`site/about.html` carried this from **2026-08-17** (`2b09ab5 feat(site): standardize
entity schema and breadcrumbs`) and stayed live for a month:

```html
<h1>About the practice.<p>Tantra Studio is a Ubud-based tantra and somatic practice …
… Tantra Studio does not employ practitioners and does not manage sessions, bookings, or
payments for referred practitioners.</p></h1>
```

The commit that added the Ubud/referral disclosure to the hero pasted it straight into
the `<h1>`. Per the HTML5 tree construction rules a nested `<p>` is **not** a reason to
close a heading — the paragraph became a child of the heading, inherited
`.page-hero h1`'s `font-size: clamp(2rem, 4.5vw, 3.2rem); font-weight: 800`, and the
whole hero rendered as one giant bold headline. Nothing errored. `validate-site.py`,
JSON-LD, links, analytics and card-pricing gates all passed, and the live page's only
symptom was that it *looked* unformatted. Root cause was markup, not CSS and not a stale
`?v=` cache-bust (the class of fix tried on 2026-09-07 for the mobile menu).

Diagnose in this order, before changing anything:

```bash
curl -s https://tantrastudio.app/about | python3 -c \
  "import sys,re; h=sys.stdin.read(); m=re.search(r'<h1.*?</h1>',h,re.S); print(m.group(0) if m else 'NO H1')"
```

and in a real browser (heading children + computed sizes), which is the check that
actually distinguishes "the lede is styled like the heading" from "the lede is styled":

```js
const h1 = document.querySelector('main .page-hero h1');
({ children: [...h1.children].map(c => c.tagName),
   h1px: parseFloat(getComputedStyle(h1).fontSize),
   ledepx: parseFloat(getComputedStyle(document.querySelector('.lede')).fontSize) })
```

## The two gates (2026-09-11)

1. `python3 site-tools/check-html-structure.py` — source-level, in
   `.github/workflows/publish-site.yml` (step "Validate page structure") and in
   `site-tools/publish.sh`. Runs BEFORE the wrangler deploy step, so a failure blocks
   the deploy, not just the build.
   - R1 hard: block-level element inside `h1`-`h6`.
   - R2 hard: heading never closed (everything after it draws as part of the heading).
   - R3 hard: `<p>` inside `<p>`.
   - R4 warning only: end tag with no matching open tag (`--strict` promotes it).
2. `tests/browser/heading-structure.spec.ts` — rendered DOM, registered in
   `playwright.static.config.ts` so the static browser job runs it: one test per
   marketing route asserting no block-level element renders inside any heading, plus an
   `/about` hero test (h1 has zero element children, lede font-size < 0.7 × h1 and < 24px,
   and the "does not employ practitioners" disclosure is still visible so a format fix
   cannot silently delete copy).

Both were verified in BOTH directions: they fail on the pre-fix markup and pass on the
fix.

```bash
# negative test (do this whenever you touch either gate)
cp site/about.html /tmp/about-fixed.html
git show origin/main:site/about.html > site/about.html   # pre-fix markup
python3 site-tools/check-html-structure.py               # must exit 1
SITE_DIR="$PWD/site" pnpm exec playwright test --config=playwright.static.config.ts \
  browser/heading-structure.spec.ts -g about             # must fail
cp /tmp/about-fixed.html site/about.html
```

## Pitfalls when writing a checker for this (learned the hard way)

- **Treat inline SVG as opaque.** An inline `<svg>` subtree uses XML-style children
  (`<path …>`, `<path/>`) and loose closes. If the stack keeps `svg` open, `_in_foreign`
  stays true, every later end tag is skipped and the checker reports dozens of phantom
  "heading never closed" errors (shibari pages) — a cascade, not a real defect. Skip the
  whole subtree until the matching `</svg>`.
- **Model the implied end tags you actually need** (`<p>` closed by a block start tag,
  `<li>`/`<td>`/`<tr>`/`<option>` by a sibling). Without that every page trips.
- **Do NOT gate full tag-balance.** With this markup style (compact `<a>`/`<div>` cards)
  a naive stack model reports ~3,000 "closes across still-open <div>" warnings across the
  site — pure noise that trains everyone to ignore the gate. That layer belongs to a real
  validator (`npx html-validate "site/**/*.html"`); the gate here only enforces the rules
  that change what the visitor sees.
- **Keep exactly one `.lede` per hero.** Other specs assert `.lede` count (`video-hero`),
  and the FAQ page's hero lede is the same referral disclosure — so /about gets the
  approved h1 + its own lede, and the disclosure lives as a normal `<p>` in "The short
  version", verbatim, matching the page's own JSON-LD `mainEntity` description.

## Stray end tag (`</div>`) — resolved, and how to prove a markup fix is inert

The gate's only site-wide end-tag warning was `site/blog/tantra-vs-regular-massage.html`:
the article closed one extra `</div>` after `.btn-row`. Browsers drop an end tag with no
open element in scope, so the page rendered correctly the whole time — the warning is
real but cosmetic, and `--strict` is what fails on it. The fix is deleting that line
(branch `fix/stray-div`).

**Never delete a "stray" tag on the checker's word alone.** The source-level stack model
is LOOSER than the real parser: it can report "no matching `<div>` open" while the browser
still has one, in which case that tag IS closing something and deleting it moves content.
Settle it in a browser first — dump the repaired tree of `main` (tag, class, box size) and
confirm the rendered nesting equals the source minus that tag (here: `article.article` →
`header.article-hero` + `div.article-body`, with `div.btn-row` as `article-body`'s LAST
child and `.related-guides` a sibling of `article`).

`scripts/render-probe.mjs` is the cheap version of that (computed styles per selector);
`scripts/inert-preview.mjs` runs the whole pre/post + control comparison below in one
command (`PRE_ROOT=… POST_ROOT=… ROUTE=… node <skill>/scripts/inert-preview.mjs`).
For a fix that is supposed to change nothing, prove it deliberately inert:

```js
// one probe(url, shotPath) per variant, then compare. Key detail: the pre/post roots
// must be SEPARATE FILES, not hardlinks to the same inode (see the trap below).
await page.evaluate(async () => {                 // trigger every loading="lazy" image
  for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight * 0.8) {
    scrollTo(0, y); await new Promise(r => setTimeout(r, 120));
  }
  scrollTo(0, 0);
  await Promise.all([...document.images].filter(i => !i.complete).map(i => new Promise(
    r => { i.addEventListener("load", r, { once: true }); i.addEventListener("error", r, { once: true }); })));
});
await page.addStyleTag({ content: "*,*::before,*::after{animation:none!important;transition:none!important}" });
await page.waitForLoadState("networkidle").catch(() => {});
// per variant return: normalized main outerHTML (hash + length), EVERY element's box,
// scrollHeight, scrollWidth, and page.screenshot({ fullPage: true }) bytes
```

Then diff band-wise, not just overall — the overall number is dominated by one noisy band:

```bash
magick compare -metric AE pre.png post.png null:            # whole page, raw count
for i in $(seq 0 9); do Y=$((i*445)); \
  magick pre.png -crop 1280x445+0+$Y +repage /tmp/b-pre.png; \
  magick post.png -crop 1280x445+0+$Y +repage /tmp/b-post.png; \
  echo "band $Y: $(magick compare -metric AE /tmp/b-pre.png /tmp/b-post.png null: 2>&1)"; done
```

Result to report (this is the shape of an honest "preview"): rendered `main` DOM identical,
every box identical, doc height/width identical, and **0 differing pixels from the article
body down** — with the only nonzero bands being the looping background video, which also
differs between two loads of the SAME page (control run: same-root-vs-same-root diff).

### Traps in this workflow

- **Hardlink write-through.** `cp -al site /tmp/pre-site` then `git show … > /tmp/pre-site/x.html`
  writes through the shared inode and silently reverts the file in the ORIGINAL tree (the
  two files hash identical afterwards, and your fix is gone). `rm` the target path first so
  the redirect creates a new inode, then write. Verify with `md5 -q` on both paths before
  probing — equal hashes mean you just clobbered your own fix.
- **`cp -al` is still the right way to fork a 100 MB site dir** — it copies instantly and
  only the file you replace gets its own inode (once you `rm` first).
- **Full-page screenshot bytes are not a proof.** Two loads of the same page differ
  (video frame, lazy decode, third-party badge). Byte hashes and whole-page `AE`
  comparisons both lie without the same-root control; `doc_height` + every-element boxes
  + band-wise `AE` is what actually localises a real change.
- **`grep -o` with `\{0,300\}` fails on macOS** (BRE repetition cap 255). Use `grep -oE`,
  `awk`, or a python one-liner when you need a wide context window around a match.
- Re-apply the fix after any such accident and re-run the gates — a reverted file still
  passes every other gate, so the structure checker going clean is your signal it is back.
