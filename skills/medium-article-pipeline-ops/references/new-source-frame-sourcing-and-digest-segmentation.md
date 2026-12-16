# Sourcing frames for a NEW source video + digest-segment isolation (2026-08-25, negative-time)

Worked recipe for producing real hero + body images from a source video that has never been
framed, and the local-preview 404 trap that follows.

## 0. The key insight: digest/roundup videos are multi-story

Many Russian science channels (e.g. «Пушка» / SciOne) are NEWS DIGESTS: one episode carries
several unrelated stories. Extracting frames across the whole video gives you OTHER stories'
material (a programming-languages chart, a schizophrenia-drug slide, Patreon credits) mixed
with the target. This is exactly what poisoned a frame pool for the negative-time article —
the Steinberg/Sinclair negative-time content was only ONE segment.

ALWAYS isolate the target segment BEFORE pooling frames.

## 1. Resolve the right video + its table of contents

```bash
# find the exact video (search may return lookalikes; pick by title + duration)
yt-dlp --flat-playlist --print "%(id)s | %(duration)s | %(title)s" "ytsearch8:Физики открыли ОТРИЦАТЕЛЬНОЕ время"

# the description carries a table of contents ("Оглавление") with per-story timestamps
yt-dlp --no-update --skip-download --print "%(description)s" "https://www.youtube.com/watch?v=<id>" | head -20
```

The TOC looks like:
```
00:00 - темы выпуска
06:51 - главные языки... 
08:41 - отрицательное время   <-- target story start
16:19 - слизевик...           <-- end of target window
```
Use those timestamps to set the segment window (`-ss <start> -t <len>`).

## 2. Download (only 640×360 is reliably obtainable)

Default player client 403s (`HTTP Error 403: Forbidden`) on the main Mac too, not just the
mini. The known-good recipe is the android client + legacy combined format 18, and it yields
**640×360 only**:

```bash
yt-dlp -f "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720]/18" \
  --extractor-args "youtube:player_client=android" \
  -o "frames/<slug>.mp4" "https://www.youtube.com/watch?v=<id>"
```

Attempting `-f "best[height<=1080]"` without the android client 403s. Accept 640×360 for the
review; state the resolution cap to the user and offer an image-model-generated hero if they
want sharper.

## 3. Segment-scoped frame pool + labeled contact sheet

```bash
mkdir -p frames/neg
ffmpeg -hide_banner -loglevel error -y -ss 521 -t 458 -i frames/<slug>.mp4 \
  -vf "fps=1/4,scale=1280:-1" -q:v 3 frames/neg/n_%04d.jpg   # -ss/-t from the TOC window
ls frames/neg/*.jpg | wc -l
```

Build a contact sheet in PIL that labels each cell `filename  ts=<start + i*step>s` so you can
tie each frame back to a timestamp. Vision-select for NO-FACE physics visuals: diagrams, graphs,
apparatus, equations. Skip quote-slides with a person's portrait and anything from outside the
segment window.

## 4. Re-verify picks at NATIVE res

Downscaled contact sheets can misassign filenames between adjacent cells. After shortlisting,
re-check the final candidates in a native-resolution montage (no downscale) before compositing —
labels are the tiebreaker.

## 5. Composite the hero overlay (PIL)

Use a bold system font (e.g. `/System/Library/Fonts/Supplemental/Arial Bold.ttf`), a semi-
transparent dark band across the lower ~third, and the article's confirmed overlay text
(uppercase short line, e.g. "THE NUMBER / WAS NEGATIVE"). Save to `assets/hero-overlay.jpg`.
Verify legibility + no-face via vision_analyze before wiring.

## 6. Wire into source + preview, and the LOCAL PREVIEW 404 TRAP

The md source uses RELATIVE refs (`assets/hero-overlay.jpg`). But the preview exporter rewrites
relative asset refs to ABSOLUTE deployed URLs
(`https://www.maxpetrusenko.com/medium/<slug>/assets/hero-overlay.jpg`). For an article that was
never deployed (new source, no package), that URL **404s** → the review preview shows a broken
hero even though the local file exists.

Pitfall set, in order:
- Symptom: "I don't see images/hero" → NOT a render bug until you prove it. Diagnose before
  assuming: `grep -o '<img[^>]*>' <preview>.html` (count + srcs), `curl -s -o /dev/null -w "%{http_code}" <each src>`,
  `ls assets/` next to the article, and `grep -nE '!\[|<img' <article>.md`.
- Root cause seen: 1 hero `<img>` pointing at the deployed URL → 404, plus zero body frames
  because the frames genuinely didn't exist yet (new source).
- Fix for a LOCAL review (no deploy): repoint the hero `src` to `assets/hero-overlay.jpg` and
  patch the body `<img>` tags into the styled HTML at their matching paragraph anchors. This is
  sometimes easier than re-running the exporter (which will re-rewrite to absolute URLs). Serve
  from the article dir with `python3 -m http.server <port>`, then curl every asset for 200.

## 7. Verify the images actually RENDER, not just 200

200 on the asset ≠ proven render. The definitive check is a real DOM load:

```bash
browser-use open "http://localhost:8899/<slug>-preview.html"
browser-use eval "Array.from(document.querySelectorAll('img')).map(i=>i.src.split('/').pop()+' -> '+(i.complete&&i.naturalWidth>0?'loaded':'BROKEN'))"
browser-use close
```

Every entry must report `loaded`. (The browser-use CLI `open` + `eval` route works reliably for
this; keep the server running so the user can refresh after you're done.)
