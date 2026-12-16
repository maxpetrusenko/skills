# Structure-gate ending / version-key contract (verified 2026-09-04)

Post-2026-09-04 the `medium-structure-gate.py` changed in ways that catch articles which
passed under the older assumptions. Verified by reading the live script source while
fixing the `youtube-simple-question-socialism-couldnt-answer` article (a video-essay that
initially failed on a stale ending and a `hero`-only version.json).

## Ending format (gate source lines 15-17, 229-230)

Canonical ending = three blocks, each `---`-separated, NO `## About the author` H2:

```
[body]

---

**Read next:** [Title](https://medium.com/@max.petrusenko/...), a closer look at <theme>.

---

Max Petrusenko writes about <topic>. Follow him on [Medium](https://medium.com/@max.petrusenko), [X](https://x.com/petrusenko_max), and [LinkedIn](https://www.linkedin.com/in/max-petrusenko-40574b4a).

*If this changed how you think about <X>, pass it on to someone who needs it.*
```

- Read-next must match `For a useful next read|Read next` (present check).
- Bio block must link Medium + X + LinkedIn (`bio_seg = text`, so the links can be anywhere
  in the article — but put them in the bio for the canonical form).
- A still-present `## About the author` H2 prints a NOTE, not a FAIL — but drop it per Max.
- A still-present `## Sources` section prints a NOTE, not a FAIL; inline-only is canonical.

## RE-SHARE CTA = HARD FAIL (re-enabled 2026-09-04, source lines 333-352)

```python
reshare_re = re.compile(r"\b(repost|re-share|re share|forward (?:this|it)|pass it on|pass this on|share it with|share this with|share (?:the|this) (?:piece|post|article)|send it to)\b", re.I)
```

- Must have a hit ANYWHERE (`reshare_hits`) AND the hit must be AFTER the bio line.
- Bio line = the first line matching `writes about|follow on`; the CTA must be in the remaining
  lines after that index.
- Bare subscribe/follow does NOT count. Canonical accepted form:
  `*If this changed how you think about X, pass it on to someone who needs it.*`

## version.json keys the gate actually reads

- **Hero overlay: `heroOverlay`, NOT `hero`** (source lines 205-226). `hero_overlay = vj.get("heroOverlay")`.
  - If version.json only has a `hero` key, `hero_overlay` is `None` → the overlay-text / wiring /
    centered-position checks are ALL skipped → **LENIENT PASS** that still prints "wired hero overlay".
  - To be truly gate-wired: declare `heroOverlay {text (2-6 words), asset, position: "center"}` AND
    the article hero reference must contain `overlay` (e.g. `assets/hero-overlay.jpg`).
  - `position` must be `center|middle|centered`; a missing position is a FAIL when heroOverlay IS declared.
- **Video-source: `is_video_source()` (source lines 69-79)** returns True when version.json/workflow.json:
  - has `youtubeId`, OR
  - `source` dict with `youtubeId` or a `youtube` url, OR
  - `sourceUrl` / `source_url` / `url` (string) contains `youtube.com/watch`.
  - So a `source_url` snake_case key alone (e.g. `https://www.youtube.com/watch?v=<id>`) is enough to
    treat the article as video-source → body images must be real local video frames (no remote stock, no SVG).

## Exporter + `--allow-low-rating` behavior (export-medium-public-preview.mjs)

- `readJson()` returns `{}` for a missing file (line 54) → `workflow.json` is OPTIONAL for export.
- `assertPreviewGate()` returns immediately when `allowLowRating` is truthy (line 333) → skips the
  title / prepublish / rating eval gates. USE ONLY on an explicit Max deploy/approved instruction.
- `assertOverlayManifestGate()` only fires for GENERATED image paths: filename suffix `-hq|-gen|-generated`
  or a `generated/` path. `assets/hero-overlay.jpg` does NOT match → no `overlay-manifest.json` entry
  is required for a composited-source hero overlay.
- Export needs: the article file, `version.json` (with `slug`), and every referenced `assets/` image
  (else "Referenced image not found"). Missing `workflow.json` is fine.

## GPT-5.6 evidence/image ceiling for a secondary-source video essay (reinforcement)

A video-derived synthesis essay with real secondary citations (Wikipedia + a 2024 SciDirect
study + general-history sources) still caps far below the adversarial bar.

- v8 → v9 evidence rework improved: Title 7.8→8.0, TitleClaimMatch 3.0→5.5, Subtitle 4.2→5.8,
  Overall 5.9→6.1. Structure + image-face + in-house audit all PASS (audit 9.0).
- But **Evidence stayed 3.0→3.5** and **Image dropped 5.3→4.0** (GPT rated the source frames harder
  on re-rate). Both are below their floors (evidence >= 7.0, image >= 6.0).
- GPT's must-fix for this class is ORIGINAL REPORTING, not line edits: "at least two paired,
  documented episodes showing how the same shortage/product failure traveled through East and West
  Berlin's decision systems and how long correction took", plus primary/archival sources. That is a
  genre change (a reported case study), not an edit pass.
- The image floor is also capped by the video-source rule — the gate requires real source frames
  (no swapping in archival/Wikimedia images), so the body-image score is bounded by the source frames.
- Lesson: don't loop more than ~2 rate passes on a secondary-source essay trying to clear evidence
  >= 7.0. If it stays at `revise` on evidence/image, surface to Max (park vs. reported-case-study
  treatment vs. ship-as-labeled-analysis with a waived ceiling). Per Max's rule: strict-gate-fail = park.
