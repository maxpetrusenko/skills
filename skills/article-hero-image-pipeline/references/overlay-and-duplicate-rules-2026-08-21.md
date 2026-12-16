# Overlay rule, duplicate-image rule, and dual-write lesson (verified 2026-08-21, fusion article)

## Generated-image overlay rule (Max's hard rule, 2026-08-21, applies to EVERY generated image)

Images that are GENERATED (Gemini, FLUX, or any model) MUST receive a text overlay. Generated images are
clean by construction (no baked-in text, logo, or watermark), so they are ideal overlay carriers — Max
stated this explicitly after the chinese-ai round: "images are good but no overlays... for next article
must have a rule update the skill/generation... for that flow also overlay please next time."

- Exactly ONE centered text overlay per generated image. No doubling, no ghosting, no stacked lines.
- The overlay is the article's core line for that image (short, punchy, no em dashes, no title duplication).
- Verify with Luna (vision_analyze): overlay must render legible, centered, single-layer, no cut-off text.
- Applies to BOTH generation flows: Gemini generateContent AND FLUX (ComfyUI). The `hq` images are not
  finished until the overlay step runs.
- Contrast rule: put the overlay in an empty region with a legible backdrop; if the generated scene is
  visually dense, composite a subtle scrim (dark gradient) behind the text before placing it.

### MECHANICALLY ENFORCED (2026-08-21) — overlay-manifest.json gate

The exporter `export-medium-public-preview.mjs` now REFUSES to export when generated images lack a
declared overlay + Luna verification. No flag bypasses it (--allow-low-rating does NOT skip it). So the
package needs `overlay-manifest.json` at its root:

```json
{
  "images": {
    "assets/youtube-frames/selected/alpha-go-move-37-hq.jpg": {
      "generated": true,
      "overlay_text": "THE MOVE HUMANS MISSED",
      "verified_by": "luna",
      "verified_at": "2026-08-21T18:00:00Z",
      "checks": { "legible": true, "centered": true, "single_layer": true, "no_ghosting": true }
    }
  }
}
```

- Gate logic: images with `-hq`, `-gen`, `-generated` filename suffix, inside a `generated/` path, or
  declared `generated: true` are treated as generated. Each must have overlay_text, verified_by=luna,
  verified_at, and all four checks true. Sourced frames need no entry.
- Workflow: generate → crop → composite overlay → Luna-verify → write manifest → export. The manifest is
  the completion record; without it the pipeline stops.
- The chinese-ai package was the trigger case: 4 hq images shipped with no overlay. Any future package
  that repeats this is blocked at export time, on both the Mac and mini (script synced to both).

## Sourced-image overlay rule (Max's hard rule, applies to sourced/thumbnail images)

NEVER stack overlay text on an image that already has baked-in text/watermark (YouTube thumbnails
almost always qualify — hero text, red arrows, logos). Either keep the image CLEAN (no added
overlay) or place any overlay in a DIFFERENT empty region of the image. Always test BOTH variants
(clean vs overlay-in-empty-region) and pick the better one for that article. Max stated this
explicitly: "dont add overlays if there is already an overlay on the image. or add it to another
place in the image (check both variants and select best one for the article). do this for every
article going forward."

Note: a CLEAN image (no baked-in text) still permits an overlay — the rule only forbids stacking on
text that already exists. A clean image + tiny eyebrow overlay can tie with clean (the W7-X hero
scored clean 92/100 vs "THE BORING PART IS THE BREAKTHROUGH" eyebrow also 92/100 in Lane 2). If the
image is visually dense (machinery, cranes, logos), clean usually wins — the machine is the
spectacle and the H1 already sits on the page. Full-title overlays belong on OG/social cards, not
article heroes.

## Duplicate-image / face-free body-frame rule

- Check the whole article for the SAME visual appearing twice. The fusion article shipped with the
  host's face in BOTH the hero thumbnail AND body-frame-3 (same guy, Shure mic, living room) —
  Max spotted it immediately ("duplicate image i can see"). Hero + body must not reuse the same
  face/scene.
- Body frames should be face-free technical content. Talking-head shots in the body break the
  standard. Replace with frames showing hardware/machinery: extract from the source video
  (yt-dlp with `--extractor-args "youtube:player_client=android"`, ffmpeg `fps=1/8` sample
  montage, vision-pick face-free frames) or pull a clean Wikimedia technical photo.

## Factual corrections must be written TWICE (mini md + mirror HTML)

The static mirror (maxpetrusenko.com `nextjs/public/medium/<slug>/index.html`) is a frozen export —
it does NOT follow the mini's `article-medium.md`. When reviewer feedback contains factual fixes,
apply them to BOTH:
1. mini: `social-poster/data/article-workspace/articles/<slug>/article-medium.md` (source of truth)
2. mirror: the `index.html` body text (own `<p>`/`<blockquote>` markup; link markup differs —
   regex-anchor around the sentence text, not the whole markdown line)
Then redeploy the mirror. Verifying only the md (or only the HTML) leaves the other half stale —
the fusion article went live with the old "Proxima is a tokamak" line until the second write.
Also update the `version.json` `approvedTopics`/`tags` on the mini to the reviewer's tag pick.

## Reviewer feedback as a 4th package

When Max pastes an external reviewer's scoring, feed it into the judge as PACKAGE D rather than
treating it as outside the contest. The fusion reviewer's package ("A Fusion Reactor Has to
Survive Tuesday Morning", 8.99/10) beat all three lanes (A 7.88 / B 8.21 / C 7.79 / ORIGINAL 6.70)
— and Lane 1's challenger had independently converged on the same "Tuesday morning" motif, which
is a strong signal the framing is right. Reviewer picks can be hybrids (D title + B's W7-X image).

## Fusion article worked example

- ORIGINAL (YouTube thumbnail + baked-in "THIS SHOULDN'T EXIST" + "THE STAR MUST RUN" + red arrow):
  6.70/10. Reveal check: the baked-in text leaks part of the operational reveal; host/thumbnail
  treatment weakens credibility.
- WINNER: "A Fusion Reactor Has to Survive Tuesday Morning" + W7-X facility hero (Wikimedia
  CC BY 4.0, face-free, no overlay) + "Europe's new stellarator bet matters because the hard part
  is no longer making plasma. It is building a machine that can run, break, be repaired, and run
  again." subtitle. 8.99/10, judge confidence 94.
- Body-frame-3 replaced with a face-free ITER tokamak plasma cross-section from the source video.
- Tags: Fusion Energy · Engineering · Nuclear Fusion · Clean Energy · Physics (drop
  Science/Technology when the piece is an engineering-operations article).
- Deploy: same worktree clean-ship path (see multi-agent-packaging-contest.md); factual fixes
  needed a SECOND commit after the first deploy because the mirror body wasn't updated with the
  md fixes.

## No-author-name rule (Max, 2026-08-21, applies to EVERY article)

NEVER mention the source creator / channel / presenter / host / featured guest BY NAME in the article body or sources section. The article must read as Max's own analysis, not as a recap of someone's video/interview/podcast.

- BANNED in body prose AND in the Sources block: channel names (Veritasium, Kurzgesagt, SciOne, Big Think, Asian Boss, Modern Wisdom, Sidney Explains, Fireship, 80,000 Hours, AI In Context...), presenter/host names (Chris Williamson...), featured-guest names used as attribution (Arthur Brooks, Sam Corcos, Todd Humphreys, Ramsey Faragher, Rian Doris, Sophie Leroy, Richard Cytowic...).
- Source links still stay in the body/Sources as URLs (the URL text may contain the channel name, that is fine — but the sentence must NOT credit the person/channel as the source of the idea).
- EXCEPTION: historical/scientific figures who are genuine SUBJECTS of the article's own narrative (Hoyle, Keynes, Kleitman, Wakefield, Sunstein, Holmes, Lee Sedol, Altman...) are content, not author credit — keep them.
- Detect with a grep for known channel/creator names; fix by rephrasing to neutral ("the source", "the investigation", "the interview") or dropping the attribution.

## No-transcript-mention rule (Max, 2026-08-21)

NEVER write the word "transcript" in the article (body, subtitle, or Sources). Rephrase: "the transcript keeps returning to X" -> "the source keeps returning to X"; "Source video and transcript:" -> "Source video:"; "Source transcript and visual story" -> "Source video and story". Grep for `transcript` case-insensitive and fix every hit.

## No-presenter-face rule (Max, 2026-08-21)

No image may be a frame showing the source presenter/host/guest's FACE (hero or body). The existing face-free body-frame rule extends to the hero: hero must not be a presenter/interview/thumbnail frame with a recognizable person's face. Replace with face-free technical/scene frames from the source video or clean licensed/generated art. Detect: audit each image (vision_analyze) for a human face; check alt text and frame filenames for presenter/interview/portrait hints.

## No-duplicate-overlay / no-duplicate-image-markup rule (Max, 2026-08-21)

- The SAME hero image must not appear twice consecutively in the markdown or in the rendered HTML (happened across multiple articles: laundry, negative-time, oligarchy, boundary-life-matter, brain-edits). Grep the md for duplicate `![](...)` hero lines and remove the second occurrence.
- An overlay must not duplicate the title/subtitle/alt-text wording, and the same overlay phrase must not appear twice.
- Rule applies to BOTH the mini source `article-medium.md` AND the frozen mirror HTML — fix both, then re-export.

## Pipeline-rules audit checklist (run BEFORE packaging lanes)

- TLDR blockquote: must start with "TLDR:" marker (never "Direct answer"); a bare thesis
  blockquote after the subtitle does NOT satisfy the rule.
- Read-next link: footer needs "For a useful next read..." + About the author + Sources. Grep
  patterns like `read.next|Read Next` are wrong — the actual text is "next read" lowercase.
- Banned patterns: "not-X-but-Y", "uncomfortable", "'honest'" frame, essay glue — grep the body.
- Images: all frames from source video or clean licensed photos; no face duplication with hero;
  no generic stock that could fit ten unrelated articles.
- Hero overlay: check the actual JPEG for baked-in text (vision_analyze) BEFORE deciding overlay
  treatment — the HTML `<img>` alone doesn't tell you what's in the pixels.
