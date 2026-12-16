---
name: media-asset-verification
description: Use when verifying article heroes, thumbnails, or site images.
---

# Media Asset Verification

## Purpose

Reliable workflow for replacing article heroes or other media assets when the visual itself carries requirements such as real-source provenance, no-person/no-face rules, or semantic topical fit.

## Workflow

1. Preserve prose scope. For a visual-only update, diff the article before editing. Change only the referenced asset and its accurate caption unless scope expands.
2. Acquire from the named source with a reproducible command; record source URL, tool, quality, and capture date.
3. Extract a documented candidate set with deterministic sampling or scene detection. Keep filenames tied to timestamps and record candidate count.
4. Screen semantically with vision. A face, partial person, silhouette, or ambiguous human presence fails a hard no-person rule. Prefer sharp, legible, on-topic diagrams/graphics.
5. Record winner filename, timestamp, description, and vision verdict. Caption only visible facts.
6. Export the exact article package. Verify expected image count, generated HTML reference, asset existence, and exported hero HTTP status.
7. Recheck the final asset with vision after export and again after deployment. HTTP 200 proves delivery, not semantic compliance.
8. Commit only the requested article slug/export directory. Verify commit diff, push, deployment run, final article URL, final hero URL, and redirect-followed status.

## Evidence Contract

Handoff must include candidate count; source and sampling method; winner timestamp and description; semantic vision verdict; changed files; export `<img>` count; hero HTTP status; commit; deployment status; live article and hero URLs/statuses; and blockers.

## External image rot

An external image URL can rot while every local check stays green, so a visual audit is not complete until
every referenced image URL has been fetched and every rendered image reports a non-zero `naturalWidth` in a
browser. Audit the whole tree, not only the image the request named: the same page usually carries the
asset again in a card, in `og:image`, and in JSON-LD. Report counts (`N of N decode, 0 broken`) rather than
a single URL's status. Procedure, probe snippet, browser proof, and the lazy-loading and CDN-206 traps:
`references/external-image-verification.md`.

## The aspect trap: right ratio, wrong picture

A thumbnail slot can be filled by a file that IS the right aspect ratio and still shows mostly black. Exporters
paste a vertical 9:16 master into a fixed 16:9 canvas, so the file is 640x360 while the picture occupies a
~202px strip between pillarbox bars. In a 16:9 slot the bars are most of the image — which is how a list reads
as "there are no thumbnails" while every file is present and every `<img>` reports a non-zero `naturalWidth`.

Verify by MEASURING, not by eye on a contact sheet and not by decode alone: compare the mean brightness of the
columns at 2% and 98% of the width against the centre. A bar column is dark and uniform; a full-bleed still
varies across the frame. Classify per file, because a set can be MIXED — in one 57-file set, 25 were
pillarboxed and 32 were genuine landscape frames.

Fix at the asset layer, never with CSS and never by editing the originals:

- Derive a parallel set (e.g. `public/<set>-16x9/`) and point the slot at it, keeping the original as the
  fallback for a file added without regenerating.
- Choose which band of a vertical master to keep by edge energy WITH a bias toward the top: a videographer
  frames a talking head high, so pure energy prefers a detailed backdrop and the crop lands under the chin.
  Make a lower window beat the top one only by a margin.
- A wide card takes a vertical master as a blurred fill (the still over a dimmed, blurred blow-up of the whole
  frame), not as a sliver crop.
- Accept the master's own framing as the limit: if the source already clips the crown of the head, no window
  inside it recovers that. Report it instead of over-cropping.
- Keep the originals untouched and regenerate on demand, so a rerun of the generator is always safe.

## The framing trap: the element's own width/height attributes beat the CSS aspect-ratio

A `<video>`/`<img>` that carries `width`/`height` attributes gets them as presentational hints at author
origin. If the stylesheet sets `width:100%` and `aspect-ratio:9/16` but no `height`, the attribute height still
wins: the element renders at the attribute's shape, the ratio rule never applies, and `object-fit:cover` then
crops against the WRONG box. Measured on a free-preview lesson: a 612x1080 portrait clip in a frame written as
16:9 actually rendered 900x900 (the markup said `width="1600" height="900"`), so cover removed ~43% of the
frame height — 21% off the top, exactly where the presenter's head is — on a page a paying lead was about to be
sent, and the 900px-wide square dominated the section.

- Always declare `height:auto` beside `aspect-ratio` when overriding intrinsic sizing, and correct the
  attributes to the real pixel dimensions rather than leaving plausible-looking ones.
- Make the frame follow the footage: `aspect-ratio` matching the SOURCE, plus `max-width:min(<px>,<vw>)` and
  `margin:0 auto` for a portrait clip inside a wide text column. Scale the overlay chrome (play ring, label)
  down too, or it crowds a narrower frame.
- Every surface that renders the same media changes together — the hand-maintained page AND the generator's
  copy deck (`site-tools/courses-copy.json`) — with the regenerated output and its `--check` in the SAME
  commit, or the drift gate fails the deploy.

## Verifying a rendered layout when you cannot reach the media origin

Measure and reconstruct; never eyeball it, and never infer rendering from the HTML alone.

1. **Geometry first.** `getBoundingClientRect()` on the element vs `videoWidth`/`videoHeight`. A rendered box
   ratio within ~1% of the source ratio means cover crops nothing meaningful; report the crop as a number
   (`1 - (srcW/srcH)/(boxW/boxH)`). A few px off-centre is usually the scrollbar — compare against
   `innerWidth` minus the scrollbar width, not `innerWidth`.
2. **Pull the real bytes from the SHELL when the browser session cannot reach the media host.** Signed object
   storage URLs (R2/S3) are unreachable from the agent's browser while `curl` reaches them fine: mint a URL,
   prove it streams (`curl -r 0-200000 <url>` → 206 + `video/mp4`), then `ffmpeg -ss <t> -i file -frames:v 1
   out.png` for the exact frame the complaint is about.
3. **See the true rendered result by injecting that still as the element's `poster`,** screenshotting the page,
   and vision-checking centring/crop/overlay placement — then delete the temp asset so it never enters a
   commit (`git status --porcelain` clean before staging).
4. **A local port that another process already owns serves the WRONG content, silently.** A stale stub on the
   same port made an `.mp4` request answer `200 text/html`, so the element stayed at `readyState 0` and the
   page looked like a broken player. Before blaming the page: `lsof -nP -iTCP:<port> -sTCP:LISTEN` (two
   listeners — one bound to `127.0.0.1`, one to `*` — means the more specific bind wins), then confirm
   `content-type` with `curl -sI`.
5. **Verify the ship on the live URL, per surface.** Grep the served CSS for the new rule
   (`curl -s <url> | grep -o '<selector>{[^}]*}'`) on the detail page AND on any hub/card that renders the same
   player — one fix usually has to land in two surfaces, and only the served bytes prove it did.

## Hard Blockers

- Vision review unavailable or inconclusive for a hard semantic requirement: report **semantically unverified**; do not claim compliance.
- Caption cannot be grounded in visible content: revise it.
- Export image count or hero HTTP check fails: stop before commit/deploy.
- Live asset is stale or fails verification: do not claim live success.

## Pitfalls

- Never substitute generated art when a real source frame is requested.
- Do not conclude a thumbnail set is missing because the list looks bare. Measure the asset's own content box
  first: bars, letterboxing, or a still stretched to fill the slot all pass "an image exists" checks while
  reading as empty in the UI.
- Do not choose by timestamp alone; timestamp is provenance, not visual suitability.
- Do not call an image “verified” merely because curl returns 200.
- Do not silently downgrade a hard no-face/no-person rule when vision is unavailable.
- Do not mix unrelated generated/export files into the commit.
- Do not declare images healthy from a single curl 200, or from a page where most images are still pending: force lazy images eager and rescan before reporting.

## Reference

See `references/video-hero-runbook.md` for the reusable command/evidence template and failure-handling notes.
See `references/external-image-verification.md` for proving that every external image URL on a site still
loads, and for the CI gate that keeps it that way.
