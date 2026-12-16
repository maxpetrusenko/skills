---
name: article-hero-image-pipeline
description: "Use when creating hero images for articles."
metadata:
  version: 1.0.0
---

# Article Hero Image Pipeline

Max's rule (learned 2026-08-19 after work rated 2/10):
**SEMANTIC DIVERSITY > TREATMENT DIVERSITY.** The job is to determine the strongest visual representation of the article — NOT to beautify an existing image.

## The core correction

- Extraction + treatment (crops, filters, typography on an existing thumbnail/video frame) is NOT image creation. It is local optimization. Max rated that output 2/10: "better than none, but not usable."
- "Find or generate a different image totally" means new pixels / new concepts, not 6 crops of the same source.
- 5 source concepts × 1 treatment each beats 1 source image × 10 treatments.
- Do NOT jump to "want me to swap the live hero?" after generating. Present a contact sheet, explain why each works, and wait for approval (review gate).
- Don't let the ranker overfit to negative space — it biases toward boring/dark compositions. Semantic fit and editorial strength dominate; negative space is a feasibility constraint, not a top weight.

## Workflow (10 steps, from Max's spec)

1. **UNDERSTAND** — read the full title + article. Extract: central argument, emotional tone, key tension/contrast, concrete subjects, possible visual metaphors, historical/documentary opportunities, clichés to avoid.
2. **DIVERGE** — produce exactly six concept families:
   - literal/documentary, human consequence, environment/place, historical/archive, metaphorical, abstract/editorial
   - At least TWO concepts must communicate the argument WITHOUT depicting the primary keyword.
   - Different crops/colors/angles/treatments of the same subject count as ONE concept.
3. **SOURCE STRATEGY per concept** — choose the strongest acquisition path: generated (FLUX), source-video frame, public-domain/archive, licensed/open stock, owned photography, composite/illustrative. Explain why (e.g. historical → archive is stronger than synthetic retro; conceptual metaphor → generate, it doesn't exist as photography).
4. **ACQUIRE** — two genuinely different candidates per concept when feasible. No text or overlays yet.
5. **RANK RAW IMAGES** — score actual candidates (not concept descriptions): semantic fit 30%, editorial strength 25%, originality 20%, composition 15%, authenticity 10%. Penalize: AI artifacts -30%, misleading representation -40%, generic stock feel -20%, concept duplication -25%. Reject anything that could plausibly accompany ten unrelated articles.
6. **CHOOSE PER FORMAT** — separate winners for article hero / OG landscape / portrait social / thumbnail. Do NOT force one universal winner.
7. **APPLY DESIGN SYSTEM** — frozen treatments only (dark-documentary, soft-analog, warm-editorial, archive-monochrome, minimal-clean). Never invent styles. AI creates/edits imagery; Satori/Sharp renders ALL typography, labels, gradients, logo, masks, layout. Never ask the image model to draw article text — it produces malformed type. For article heroes, image-only or a tiny eyebrow is often stronger (the H1 is already on the page); full-title overlay is for OG/social.
   - **HARD RULE (2026-08-21): every GENERATED image (Gemini or FLUX) gets exactly ONE centered text overlay** — the article's core line for that image, composited in PIL with a subtle scrim, Luna-verified. Generated images are clean by construction, so they are overlay carriers. The "clean usually wins" guidance applies only to sourced photos that already contain baked-in text/watermarks (YouTube thumbnails, presenter frames) — see `references/overlay-and-duplicate-rules-2026-08-21.md`.
8. **RANK FINISHED ASSETS** — after overlay rendering: visual hierarchy 25%, title integration 20%, crop quality 20%, thumbnail impact 15%, brand consistency 10%, legibility 10%. The best raw image may not be the best OG image.
9. **REVIEW GATE** — contact sheet of top 3 per important format, with source method, concept, score, why it works, known limitations. NO production changes or deploy without explicit approval.
10. **APPROVAL / DEPLOY** — only after Max picks.

## Generation stack (local, proven 2026-08-19)

- ComfyUI (local, MPS) + FLUX.1 Schnell fp8 = free, Apache-2.0, commercial-OK generation.
- FLUX.1 Dev / Fill / Kontext Dev = non-commercial license — experimentation only, never ship without a commercial license.
- Frozen API workflow + queue client: `templates/flux-schnell-t2i.api.json` and `scripts/queue_flux.py` (agent patches prompt/seed/dims ONLY — never redesign the workflow per article).
- Full install recipe, model file paths, MPS pitfall: `references/comfyui-flux-local-setup.md`.
- Gemini image generation: plugin config in `references/image-gen-backend-gemini-config-2026-08-21.md`; when the plugin/OpenAI-compat surface fails, the direct `generateContent` fallback (verified 4/4 images 2026-08-21, 1024x576, key from ~/.hermes/.env) is in `references/gemini-generatecontent-direct-fallback.md`.
- Overlay after generation: Satori + resvg (deterministic typography under version control).
- Store generation metadata for reproducibility: model, workflowVersion, prompt, negativePrompt, seed, width, height, conceptId.

## Pitfalls

- **Lane separation**: never mix Tantra Studio / somatic branding into tech or Medium-article imagery (Max's two-practice rule). Max corrected this explicitly this session.
- **Don't anchor on the existing asset** (thumbnail, hero, video frame). Ask "does this concept itself work?" before optimizing crop/grade/overlay.
- **Don't implement before concept exploration** — the expensive part is deciding WHAT to depict, not rendering it.
- **Source video is ONE candidate pool, not the default pool.** Also consider: generated, public-domain/archive, licensed stock, owned photography.
- **Sharing review images**: tunnels (localhost.run, trycloudflare quick tunnels) proved unreachable from Max's AI-reviewer environments, and paste hosts (catbox, 0x0.st) are dead (bot spam). Proven path: copy gallery to a throwaway PUBLIC GitHub repo, serve via raw.githack.com — stable and AI-fetchable. See `temporary-subdomain-hosting` skill.
- **YouTube frame extraction** (when the source video IS the right pool): default yt-dlp client often 403s — retry with `--extractor-args "youtube:player_client=android"`. Sample frames with `ffmpeg -vf fps=1/4`, build a montage contact sheet (`montage -tile 8x5 -geometry 160x90`), then pick distinct scenes — do not eyeball hundreds of frames.
- **YouTube-source article: the "frames" you extract are often the channel's clickbait graphics, NOT usable body images (2026-09-04, `youtube-diamond-scam-collapsing-qf78spqj37o`).** yt-dlp `--write-thumbnail --write-all-thumbnails` returns the channel's thumbnail slides — text banners ("LINK IN THE DESCRIPTION"), arrows, maps with numbered pins, borders, a manipulated figure. These FAIL the image gate (they are not clean documentary frames) and would look broken next to real prose. If the video is data-driven (maps, infographics, presenter slides), DO NOT assume you can pull clean frames. Generate clean editorial images instead and drop the video-frame plan; check a frame with `vision_analyze` before committing to a source-frame pool. See `references/youtube-source-image-generation.md`.
- **Generated images come back square (e.g. 1024×1024) and must be rebuilt to 16:9 ≥1600px to pass the image-quality gate (2026-09-04).** `image_generate` (OpenRouter gemini-2.5-flash-image / deferred tool, call via `tool_call` — the direct helper name is NOT available) ignores `aspect_ratio` and returns square. After generation, center-crop to 16:9 and upscale: `ffmpeg -y -i <in> -vf "crop=1024:576:0:224,scale=1600:900:flags=lanczos" <out>.jpg` (crop offsets assume a 1024×1024 source; recompute the center y for other sizes). Then verify dimensions with `sips -g pixelWidth -g pixelHeight` and run `facecount`.
- **A hero overlay is only "wired" when the FILENAME and version.json both say so (2026-09-06).** `medium-structure-gate.py` checks: (a) `version.json` declares `heroOverlay.asset` pointing at a file that exists, (b) `heroOverlay.text` is present (2-6 word hook), (c) `heroOverlay.position` is `center`/`middle`/`centered`, and (d) the article's FIRST `<img>` ref points at a LOCAL file whose name contains `overlay`. Publish your composited hero as `assets/hero-overlay.png` (or `...-overlay.jpg`) and set all four fields; a file named `assets/hero.png` FAILs with "hero overlay NOT WIRED" even though the overlay is visually correct. Naming the composited asset `hero-overlay.*` and declaring it in version.json is the minimal correct package; the gate skips the wiring check entirely if `heroOverlay` is absent from version.json.
- **facecount.swift scans a DIRECTORY, not a single file — compile it once and pass the assets dir (2026-09-04).** `swiftc -O facecount.swift -o /tmp/facecount`, then `/tmp/facecount <assets-dir>` prints `<file> <count>` per `.jpg` (and `ERR` on non-jpg). To make the image-face gate happy, every referenced hero/body image must be facecount `0`. Grep for zero-face files rather than eyeballing: `/tmp/facecount <dir> | grep -c $'\t0$'.`
- **Keep the old face-bearing hero from sneaking back in.** If you generate a replacement hero, delete/ignore the old `assets/hero-*.jpg` that still contains a face — an unreferenced face-bearing file is harmless, but a stale `assets/hero-diamond-factory.jpg` that the structure gate's overlay wiring still points at will re-fail the face gate. Verify the article's actual `<img>` refs point at the new file.
- **ComfyUI install**: use the DEFAULT PyPI torch wheel for MPS on Apple Silicon — the `--index-url .../whl/cpu` wheel silently disables MPS (see reference).

## Working recipe for YouTube-source images

See `references/youtube-source-image-generation.md` for the recipe that replaced unusable YouTube clickbait thumbnails with generated clean editorial images (crop to 16:9, upscale to 1600×900, facecount-zero proof) and passed every gate on `youtube-diamond-scam-collapsing-qf78spqj37o` (2026-09-04).
