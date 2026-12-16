# Hero regeneration + image path rules (Medium previews)

Two recurring problems on the Medium preview pipeline, and the fixes. Both surfaced
during a 2026-08-24 revision of a cognitive-bias essay.

## Problem 1: an image 404s after every re-export (and reappears)

Symptom: the article renders the hero fine after a manual file copy, then the next
`export-medium-public-preview.mjs` run breaks it again — the image 404s even though
it's still in the package `assets/` dir.

Root cause: `export-medium-public-preview.mjs` has two image code paths.

- `renderMarkdown` builds `<img src>` via `imageSrcForPreview(src, assetBasePath)`.
  If `src` already starts with `/` (absolute) or `http(s)://`, it's returned
  VERBATIM. Otherwise it's rewritten to `${assetBasePath}/${src}` (e.g.
  `/medium/<slug>/assets/...`).
- `copyReferencedLocalImages(markdown, packageDir, outputDir)` uses an
  `isLocalImageReference` guard: `!(/^(https?:)?\/\//i.test(src)) && !src.startsWith("/") && !src.startsWith("data:")`.
  Only RELATIVE refs (e.g. `assets/hero-overlay.jpg`) get copied from the package
  into the output. Absolute `/medium/<slug>/...` refs are treated as already-in-place
  and are NOT copied.
- The export publishes via `publishPreviewDirAtomically(tempDir, outputDir)`, which
  renames a freshly-built temp dir over the slug dir. Any file you copied into
  `outputDir` manually is wiped on the next export.

Result: a hero referenced as `![...](/medium/<slug>/hero-overlay.jpg)` renders once
(after a manual `cp`), then 404s the moment a new export swaps the directory in.

Fix: reference every markdown image by a RELATIVE `assets/...` path, exactly like the
body frames. Then both `copyReferencedLocalImages` (copies it into the temp dir) and
`imageSrcForPreview` (rewrites it to `/medium/<slug>/assets/...`) do the right thing,
and the atomic swap keeps it.

```markdown
# GOOD — auto-copied + rewritten, survives re-export
![Alt text](assets/hero-overlay.jpg)

# BAD — kept verbatim but never copied; wiped on next export
![Alt text](/medium/youtube-monster-head-cognitive-biases-hwzjwzni_dc/hero-overlay.jpg)
```

Verification after export:
```
find <slug-output-dir> -name '*.jpg'   # confirm all referenced images present
grep -oE 'src="[^"]*"' index.html       # confirm each src path resolves
curl -s -o /dev/null -w '%{http_code}\n' "http://<preview>/medium/<slug>/<img>" -- cache-bust with ?nocache=<epoch>
```

## Problem 2: the hero is a solid-black banner with tiny white text

Symptom: the "hero" image is literally a black rectangle with small white words —
not a face (so it passes the no-face rule), but it reads as a broken/blank hero and
a user will flag it ("hero img is black? what?").

This is a quality defect, not a compliance pass. A text-only overlay composited over
black is a placeholder, not a hero.

Recipe to regenerate a proper, non-black, face-free hero:

1. Generate a lit base with the configured image model (e.g. `image_generate`),
   prompt explicitly: "no text, no words, no letters, no face, no person, no
   watermark, no logo ... dark but not black." Prefer a subject that maps to the
   article (a brain, a scene) rather than a logo/anchor.
2. Check the returned dimensions. Some backends ignore the aspect-ratio enum and
   return a square (e.g. 1024x1024). Crop to a wide banner centered on the subject.
3. Composite overlay text with PIL:
   - open base (RGB), crop a center band,
   - build a vertical gradient mask and darken only the lower band so the text is
     legible (don't darken the whole image back to black),
   - draw the text centered in the lower band with a soft shadow, fitted to ~86% width,
   - save as JPEG quality ~88.
   Fonts: `/System/Library/Fonts/HelveticaNeue.ttc` (macOS) or
   `/System/Library/Fonts/Helvetica.ttc`.
4. Vision-verify (vision_analyze): not black, no face, no baked-in text/watermark,
   text crisp and not clipped.
5. Update the article's alt text to describe the generated image honestly — never
   label generated art as "a source frame from the original video." Record
   provenance in version.json (`heroChange.source = AI-generated base + PIL
   composite`; overlay wording), and set the image provider to something like
   `ai_generated_hero_plus_source_frame`.
6. Reference it by the relative `assets/...` path (Problem 1), ship it into the
   package `assets/`, and re-export.

## Inspect image paths quickly

```
grep -nE '!\[[^]]*\]\(' article-vN.md   # every markdown image ref
grep -oE 'src="[^"]*"' index.html       # every <img src> in generated HTML
```

Remember: a reference that starts with `/` is treated as pre-placed and will NOT be
copied by the exporter. Keep them all relative.
