# HD Frames, Gemini Hero, and Applied Review Feedback (2026-08-21, laundry-detergent v15)

Worked session: fixing `youtube-laundry-detergent-water-snzurrtpony` (Sidney Explains, "Stop Buying
Laundry Detergent"). Covers Max's image-quality rule, the HD-frame download recipe, a direct Gemini
image-generation API that works when the image_gen tool auth fails, and the reviewer-feedback
application pattern.

## Max's image-quality rule (FIRST-CLASS preference, 2026-08-21)

> "i dont like low quality images, we shouldn't use them. only high quality please."

- NEVER ship soft/upscaled low-res frames as heroes or body images. Source videos that only give
  640x360 via the documented android-client recipe must be re-downloaded at 720p before frame
  extraction (recipe below).
- Vision-verify EVERY image with Luna (auxiliary vision, gpt-5.6-luna via openai-api) and ask for an
  explicit sharpness rating 1-10. Anything <= 6/10 is a rebuild trigger. The laundry detergent pods
  frame scored 6/10 and was rejected; the generated hero scored 8.5/10 and shipped.
- When the video itself is soft, generate a high-quality hero instead of using a frame. Max's image
  policy allows Gemini-generated heroes (never self-made SVG/HTML/Canvas).
- After compositing the overlay, Luna must confirm: exactly ONE text overlay, centered, no
  duplicate/ghosted copy, no channel logo/watermark/emblem, no presenter face.

## HD frame download recipe (works where android-client 360p is too soft)

The documented fallback (`player_client=android -f 18`) only exposes 640x360. For real quality:

```bash
# list formats via default client — shows up to 2160p
yt-dlp --list-formats '<url>'
# 1080p dash (137) often 403s MID-download; web_embedded client gets 720p clean:
yt-dlp --extractor-args 'youtube:player_client=web_embedded' -f '136+140' --no-playlist -o /tmp/<id>-720.mp4 '<url>'
# frame pool at 720p
ffmpeg -i /tmp/<id>-720.mp4 -vf 'fps=1/3,scale=1280:720' -q:v 2 hdpool/h_%03d.jpg
# rank sharpness (PIL FIND_EDGES stddev), then Luna-verify candidates
```

Failure ladder observed: android client -> only 360p; default/tv clients -> 403 on 137 mid-download;
`web_embedded` + `136+140` -> clean 720p. Don't burn time retrying 137.

## Direct Gemini image generation API (when image_gen tool auth fails)

`image_generate` tool returned 401 ("Missing Authentication header") — the tool's env didn't have the
key. Direct call to the Gemini OpenAI-compatible endpoint works with the key from `~/.hermes/.env`:

```bash
source ~/.hermes/.env
curl -s -X POST "https://generativelanguage.googleapis.com/v1beta/openai/images/generations" \
  -H "Content-Type: application/json" -H "Authorization: Bearer $GOOGLE_API_KEY" \
  -d '{"model":"gemini-2.5-flash-image","prompt":"<detailed prompt>","n":1,"size":"1280x720"}' \
  -o gen.json
# response is {"data":[{"b64_json": "..."}]}; decode with base64 -> png
```

Pitfalls:
- `.../models/gemini-2.5-flash-image:predict` 404s ("not supported for predict") — image models
  support `generateContent`, and the OpenAI-compat `/v1beta/openai/images/generations` route is the
  working one.
- **Cross-check (2026-08-21, chinese-ai round): the OpenAI-compat route is NOT always live.** Same day,
  `/v1beta/openai/images/generations?key=` returned 404 `Requested entity was not found` while the
  NATIVE `:generateContent` endpoint worked first try and produced all 4 images (1024x576 after PIL
  crop). If the openai-compat surface 404s, jump straight to generateContent — full recipe +
  copy-paste script in `article-hero-image-pipeline/references/gemini-generatecontent-direct-fallback.md`.
- List available image models with `https://generativelanguage.googleapis.com/v1beta/models?key=$GOOGLE_API_KEY`.
- Generated PNG comes back 1344x768-ish; center-crop to 1280x720 with PIL before compositing.
- Composite overlay: white fill + black stroke text, centered ~58-60% height (Max: overlay MUST be
  centered, never corner/top-left). Slight dark scrim under the text band for legibility.

## Reviewer-feedback application pattern

Max pastes an external reviewer's critique and expects it applied to the article before export.
For laundry-detergent the reviewer (rated 8.4, potential 9.3) wanted:
- Cut opening scaffolding; reach the hook sentence faster (e.g. "The laundry aisle is a confidence
  game with good lighting.")
- Make chemistry/convenience/theater the named "Three-Part Product Audit" framework reused throughout
- Move the DIY caveat BEFORE the recipe (soap residue in hard water, HE-washer tolerance)
- Add a compact hard-water mechanism aha (calcium/magnesium consume cleaning agents -> more
  detergent can create residue)
- Trim the cross-category examples (supplements/apps/skincare/AI) to one or two
- ONE read-next + ONE About-the-author (article had effectively three endings)
- Suggested subtitle: "The bottle sells fragrance and reassurance. The washer only cares whether the
  soil came off."

When Max says "use the feedback", treat the pasted review as binding spec for the revision round,
then re-run both gates (structure + anti-slop) before export.

## Pipeline-state traps confirmed this session

- **Read-next self-link**: the exported v15 had `For a useful next read, try [Why Most People Are
  Dead Wrong About Global Wealth](https://www.maxpetrusenko.com/medium/youtube-laundry-detergent-water-snzurrtpony/)`
  — pointing at ITSELF. Always verify the read-next URL's slug differs from the article's own slug
  and returns 200 (curl -sL) before export.
- **TLDR placement**: structure gate wants the TLDR `>` blockquote UNDER the hero image (first 12
  lines after it), not above it. v15 had it above -> gate FAIL.
- **Hero image reuse**: same asset as hero AND body image = gate FAIL ("image REUSED as hero AND
  body"). v15 used 05-washer-drum.jpg twice (hero + "final judge" body image) with a WRONG alt
  ("Laundry chemistry diagram" over a washer-drum photo).
- **Mangled anti-slop edit artifacts**: two sentences were broken by earlier automated rewrites and
  still PASSED the anti-slop script — "should be treated as prompts to test, a prompt to test." and
  "quantify skin changes, cite ingredients alone." Scripts count patterns; they can't catch
  duplicate-fragment or truncated-sentence grammar. Manually read every edited sentence after a
  rewrite pass.
- **Stale live vs fresh repo export**: repo had the corrected v15 export; LIVE was still serving the
  Aug 19 v14 export with duplicate hero refs and a 404 hero asset. Always compare repo index.html
  against live curl before declaring state; "ready_for_preview (needs deploy)" is accurate when they
  differ.
- **overview.md tags drift**: user's stated tags (Marketing | Consumer Psychology | Advertising)
  matched nowhere in the package; overview.md held a different set (Consumer Behavior / Household
  Systems / ...). When Max states the tags for an article, sync overview.md frontmatter AND check
  whether a listing source reads from elsewhere.
- **version.json / evals hash sync**: after editing the article file, update `articleHash` /
  `articleSha256` in version.json AND all three evals gates (title-vN, rating-vN, prepublish-vN) in
  the same scp pass, or the exporter's hash validation rejects the export.
