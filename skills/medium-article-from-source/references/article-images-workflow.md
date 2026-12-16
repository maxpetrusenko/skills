# Article Images: generation, verification, manifest, placement

Worked recipe from the want-management article (2026-08-14). Use for any
Medium article preview that needs a hero + section images.

## Generation

Use the baoyu-image-gen skill (Google default, gemini-3-pro-image-preview).

API KEY FIRST (2026-08-14: running without it fails with "GOOGLE_API_KEY or
GEMINI_API_KEY is required"; wasted a full batch). On Max's machine the key
lives in Doppler, project `api_keys`, config `dev`, as
`MEDIUM_AUTOMATION_GOOGLE_AI_API_KEY`. Export it as GOOGLE_API_KEY before every
run (never echo the literal):

```bash
export GOOGLE_API_KEY="$(doppler secrets get MEDIUM_AUTOMATION_GOOGLE_AI_API_KEY --plain -p api_keys -c dev 2>/dev/null)"
```

```bash
npx -y bun ~/Desktop/Projects/skills/skills/baoyu-image-gen/scripts/main.ts \
  --prompt "<prompt>" --image artifacts/images/<name>.jpg \
  --ar 16:9 --quality 2k --provider google --json
```

- 16:9 for Medium hero/section images. quality 2k.
- Run each generation as a background terminal process with
  notify_on_complete=true; they take ~1.5-2.5 min each and can run in
  parallel.
- Prompt pattern that worked: "Documentary editorial photograph, <scene>,
  no text, cinematic shallow depth of field, film grain, 35mm". The "no
  text" clause matters — AI image models add captions/watermarks otherwise.
- Scene prompts should mirror article beats: hero = the opening image
  (mule/field for the Leroy story), sections = phone-at-dawn, eye-contact,
  gravel path.

## Hero selection: click-match over literary fit (Max 2026-08)

The hero must match the CLICK-FIRST title's emotional promise, not the
article's opening anecdote. A beautiful image that fits the story but not
the title's promise is the wrong hero.

- Case: title became "Why Your Life Feels Empty Even When You're Never
  Bored". The mule-in-field hero (perfect literary fit for the Leroy story,
  ~8/10 as an image) was only ~5/10 as a click match — it reads as nostalgia,
  not modern emptiness. The winning hero was the subway car full of people
  alone on their phones ("alone together"): instantly recognizable, ~9/10
  click match, no text needed.
- Selection process: for a click-first title, generate 2-3 candidate heroes
  matching the title's promise (not the anecdote), vision-check them, then
  pick the one with the strongest immediate recognition. Keep the literary
  opening image as a body/story image or social image — it does not get
  deleted, it gets demoted.
- Rate the image twice: (1) quality/cleanliness (vision_analyze, reject on
  text/watermark/deformity), (2) click-worthiness for the exact title. The
  second rating is what decides the hero slot.

## Verification (do NOT skip)

Every generated image gets vision_analyze before it goes live. Ask for a
one-sentence verdict: "is this image clean (no text, no watermarks, no AI
deformities like extra fingers/legs or floating objects) and does it show
<expected scene>?" Reject and regenerate on any text/deformity.

## Manifest

Write `artifacts/images/image-manifest.json` matching the format other
articles use (see youtube-google-interface-reality-9oq5vaybgv0 and
hermes-agent-control-room/section-images/manifest.json):

```json
[
  {
    "file": "artifacts/images/hero-mule.jpg",
    "source": "AI generated (Gemini 3 Pro image, Google)",
    "description": "<scene description>",
    "publicCaption": "",
    "alt": "<alt text>",
    "containsNonEnglishText": false,
    "containsTimestamp": false,
    "selectionReason": "Hero: <why this image for this section>"
  }
]
```

## Real video frames instead of AI generation (2026-08-16, amazon-inflate-prices)

When the source is a YouTube video, real frames are the preferred images
(task rule: "prefer real frames"). Recipe that worked:

```bash
# low-res sample (480p is plenty for preview), then extract at transcript-anchored times
/opt/homebrew/bin/yt-dlp -f 'bv*[height<=480]+ba/b[height<=480]' --merge-output-format mp4 -o /tmp/video.mp4 '<url>'
for t in 12 40 115 255 395 590 785; do   # seconds mapped to transcript [MM:SS] beats
  /opt/homebrew/bin/ffmpeg -y -ss $t -i /tmp/video.mp4 -frames:v 1 -q:v 3 frame-$t.jpg
done
```

- Pick timestamps from the transcript's `[MM:SS]` markers (opening scene,
  seller interview, evidence-graphics section, algorithm section, ending).
- No-vision verification when vision_analyze is unavailable: md5 must be
  unique per frame (`md5 -q *.jpg | sort | uniq -c`), and mean luma from
  `ffmpeg -i f.jpg -vf signalstats,metadata=print:file=- -frames:v 1 -f null -`
  (grep `YAVG=`) should be well clear of 0 (black) and 255 (blown out);
  observed range 47-209 across 7 good frames.
- Reference in markdown as `![alt](assets/frame-*.jpg)`; the preview export
  copies package-relative image paths into `public/medium/<slug>/assets/`.

## Medium placement rules

- Medium-ready copy opens: `# title`, subtitle, hero image, THEN body. The
  hero goes immediately after the subtitle, never before it.
- Section images sit inside the body at the relevant section, with a short
  italic caption under each (e.g. "Five minutes of eye contact.").
- Keep alt text descriptive; publicCaption can be empty.

## Preview build

Build a standalone HTML preview (title/subtitle/hero/sections/images), copy
images into an `images/` dir next to index.html, deploy to Cloudflare Pages
branch (see cloudflare-pages-static-launch pitfall 12: verify BOTH the
branch alias and the deployment hash URL — alias lags on fresh paths).
