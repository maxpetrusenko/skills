# Course thumbnails and card covers

## The trap: the poster set is pillarboxed

`public/course-posters/*.webp` (57 files, tantra) were exported from VERTICAL 9:16
lesson masters and pasted into a **640x360** canvas. In 25 of the 57 files that
leaves a 202px content strip between black bars; the other 32 came from landscape
masters and are genuinely full-bleed. So "the course has no thumbnails" can be
true in the UI while 57 files sit on disk: in a 16:9 slot the bars are most of
what you see.

Never judge this by eye on a contact sheet. Measure it: the mean brightness of the
columns at 2% and 98% of the width. A bar column is < 40 and the centre is much
brighter; a full-bleed still varies across the frame.

## The fix: derive, never edit the originals

`scripts/make-course-thumbs.py` writes two NEW sets and leaves the posters alone:

  public/course-posters-16x9/<videoId>.webp   320x180 crops for the player's rows
                                              (the 100x56 CSS box, 2x for retina)
  public/course-covers/<name>.webp            1280x720 blurred-fill covers for a
                                              course card

Run it from the repo root after ANY change to the poster set. Both output
directories are committed, so the app never depends on the script at runtime.

Two rules inside the script worth keeping:

- **The 16:9 window is chosen by edge energy WITH a top bias** (`_bias`). A
  videographer frames a seated talking head high in a 9:16 master, so the top
  window is the head-and-shoulders crop YouTube uses. Pure edge energy loses to a
  detailed backdrop (a shelf, a wall of books) and the crop lands below the chin.
  A lower window still wins when it shows clearly more detail, which is how a
  physical-demo lesson keeps its hands in frame.
- **A vertical master covers a wide card with a blurred fill of itself**, not a
  crop to a sliver: scale the still to ~94% of the card height, centre it over a
  blurred, dimmed blow-up of the whole frame. It reads as a designed cover and
  keeps the person in the shot.

Known limit: if the master itself clips the crown of the head, no window inside it
recovers that. The welcome still has headroom, m1-lesson-2/10 do not.

## Where shibari's previews come from: the store's own art

Shibari has no poster files of its own in this repo, and its previews are NOT cut
from the masters (see the dead end below). They are the source store's program
artwork, public on the Uscreen CDN — no token, no session:

  https://alpha.uscreencdn.com/images/programs/<programId>/horizontal/<name>?auto=webp&width=640

- The `horizontal` variant is **already exactly 16:9** at 640x360, so nothing is
  cropped or letterboxed, and `?auto=webp&width=` resizes server-side. Downscale to
  320x180 locally and commit the result; the app never calls the CDN at runtime.
- `<name>` carries a `small_`/`big_` prefix and some URLs an `1110xnull` path
  segment — strip both to get the base name before adding the query.
- Art is per **program**, and the r2 layout is `<module>/<program>/<stem>.mp4`, so a
  lesson's artwork is its SECOND `--` segment: resolve `videoId.split('--')[1]`
  against the map built from the cached store pages.
- programId and poster URL come from the cached store HTML
  (`/Volumes/4TB/shibari/_cache/*.program.html`, the `main_poster` field).
- 306 posters cover **873 of 874** lessons. The live-classes replay has no program
  art on the store and keeps the typographic tile inside the same box.

**The originals are dark, and that is the artwork.** Measured across the 306 files:
244 "very dark" (mean luminance < 50), 50 dark, median 28 — the studio shoots on
black. Never tune the row checks to hide it, and never brighten in place: a
brighter or designed variant is its own pass with its own review.

## The dead end: frames cut from the masters

Extracting frames and scoring them (best-of-four, edge energy + exposure) sounds
right and is not. An independent vision review of the winners read 8 of 14 as
usable; every reject was "subject too small" or "too dark", never "wrong moment".
The masters open straight into black studio footage — no title card at 1s/3s/6s/9s —
so an automatic picker tops out near 60% on this footage. Use the store art instead,
and spend the effort on the box size and the wiring.

## Wiring in the UI

- `components/course/course-player.tsx` `RailThumb` takes TWO sources and then the
  tile: `/course-posters-16x9/<videoId>.webp` -> `/course-posters/<videoId>.webp`
  -> the typographic tile. The raw poster is the fallback for a still added
  without regenerating the derived set, and for the 7 lessons that have no still
  at all.
- **The box size is chosen per COURSE, never per row**: a course that ships
  previews gets the art tile, a course without keeps the 56x32 typographic tile, so
  a list never mixes the two and no row jitters as artwork settles.
- **The art tile is 100x56, which is YouTube's own playlist-panel size — measured
  on the live site, not guessed.** `youtube.com/watch?v=…&list=RD…`: the panel item
  thumbnail is 100x56 CSS, serving a 168x94 image, in 74px rows.
- `tests/e2e/watch-page.mjs` owns the shibari rail checks: artwork on every row,
  each preview **file** loads at **320x180**, the position chip over art, the 100x56
  box. `tests/browser/player-app-tokens.spec.ts` pins `.cp-lesson-n`.
- `tests/course-art.test.mjs` reads the **RIFF/VP8 header of every preview file**.
  A truncated or zero-byte asset passes `existsSync` and still renders as a grey
  box, so existence alone is never evidence.
- The chip in the corner carries the position, and a finished lesson shows a tick
  there instead. The watched bar only exists once `lessonPct(...) > 0`.
- Course cards (members library + admin index) resolve through
  `course-art.js courseCover()` -> `lib/course-covers.json` -> else the art map's
  library hero. The cover is a promise about an asset: if you repoint it, the file
  must exist, because the fallback is an initial letter, not a broken image.
- Explicit stills (m4 buttocks, m7 genitals, m9 nude couple, the m10
  `SEX`/`EROTICO` playlist graphics) are never used as a card. They stay inside the
  member player behind the entitlement.

## Verifying a course-UI change

Run the app locally with every state backend blanked and an admin token (see
`references/isolated-server-proof-gate.md`), then drive it with
`browser-use --session <name> open/eval/screenshot --full`, and LOOK at the
screenshot with `vision_analyze` — the DOM can be correct while the image is a
black-barred strip.

Measure, don't assume, in the DOM:

- `.cp-lesson .cp-thumb-img` count and `naturalWidth > 0` (loaded, right set),
- `.cp-thumb` box in px per row (uniform within a course),
- `img` sizes on the cards (the cover's real pixel size, not its CSS box),
- the edge-column profile of the generated files (bars gone).

Vision QA is worth its cost here: it caught the pillarboxing as "no thumbnails",
the energy-crop losing to the backdrop, and the cover being too dark next to the
shibari card.
