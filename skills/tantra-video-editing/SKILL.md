---
name: tantra-video-editing
description: "Use when cutting Max's Tantra session videos per person."
---

# Tantra Session Video Editing (ffmpeg)

Max's Tantra/energy-healing videos (e.g. Kundalini activation training, single long session clip) live in `/Users/maxpetrusenko/Desktop/Tantra/`. He iterates on these with precise demands. Follow the workflow below.

## Source
- Downloaded via `youtube-downloader` skill (yt-dlp) into the Tantra folder.
- Confirm resolution (often 4K/30fps) and duration with `ffprobe`.

## Workflow

1. **Ground the plan first** — sample frames (fps filter) into a contact sheet and read with `vision_analyze` before cutting. Max expects you to confirm once before heavy work, and to correct the *person count / segmentation* based on his ground truth (he knows the content better than vision auto-detection).
2. **Identify people** — extract clear portrait frames and ID each distinct person by hair/glasses/clothing. Produce ONE video per person, or per Max's split (e.g. he may say "3 men + women").
3. **Split by person** — cut keepable energy-work (person on mat / facilitator working over them) segments; drop tight close-up faces and pure title/still-life. Count timestamps via frame ORDER (each sampled frame = its interval) — `drawtext=%{pts:hms}` glitches on image streams, don't trust it.
4. **Render** — cut each keepable segment to 1920x1080 mp4 (libx264/crf 20), then concat with the concat demuxer (`-c copy`; re-encode fallback). Use ABSOLUTE paths in the concat list file (paths resolve relative to the list's dir).
5. **Verify** — `ffprobe` every output for duration; spot-check the ending frame with `vision_analyze` that it matches the described subject (Max cares the last frame is the right shot).
6. **Keep re-cut material** — leave every segment clip in `_segments/` and write a plain-text manifest (`energy-wave-manifest.txt`) of per-person windows so re-cuts are one command.

## Verify watermark removal by PIXEL-DIFF, not by reading it
When a clip has a baked-in watermark (Cyrillic text overlay e.g. "ЙОНИ МАССАЖ ДЛЯ ПАР"), a `ffmpeg delogo` won't leave it readable — and the vision model CANNOT reliably read small low-contrast text (it reported "no watermark" even on the ORIGINAL that provably had one). Never trust vision for this. Do a deterministic diff: extract the same content moment from original and processed (`ffmpeg -ss <content_time> -i ... -frames:v 1`), compute `ImageChops.difference` (PIL), and read the mean abs diff in the watermark region vs a control region of the same size. A removed watermark shows a HIGH diff (e.g. 7–10+) in that box vs ~1.0 elsewhere; then confirm the processed region is a clean smear-free natural sample. The 3x-upscaled/contrast-boosted crop is only a sanity check, never the verification.
### A GLOBAL GRADE/SCALE makes source-vs-output pixel-diff meaningless
This method only works when the processed file differs from the original ONLY at the watermark. If the deliverable is darkened/graded/scaled (page backgrounds), the source-vs-output diff is high EVERYWHERE (the grade changes every pixel), so a region-vs-control comparison is inconclusive — a "watermark-region diff low" tells you nothing. To verify removal on a graded deliverable, render a grade-only (no delogo) frame of the SAME source moment and diff THAT against the graded+delogo output: only the delogo region should differ. Elsewhere crop + contrast-boost the region and inspect it.
### Detecting a watermark: require BOTH static AND high-detail
A baked-in watermark is temporally STATIC (low diff across a few seconds while content moves) AND high-detail (has edges). A static BLACK corner is NOT a watermark — it is low-detail background, so a plain temporal-diff scan false-positives on it. Require block edge energy > ~8% AND temporal diff < ~6 before calling it a watermark, and confirm the actual crop by eye; an ~8px right-edge strip gets over-flagged by a block-edge detector that resizes a thin block (vision on the real full-res crop is the arbiter).
### Never trust a subagent's watermark claim — verify independently
A delegated worker reports "watermark found (and removed)" / "no watermark" as a self-report. Re-run the deterministic check yourself before believing it; in practice the "found" was a static black corner (delogo was a no-op) and the "no watermark" was correct. Don't relay a child's conclusion as fact.
### Time-align the two samples or the diff is meaningless
The original and the processed file rarely share a timeline: if the processed clip starts at `T` (e.g. cut from 7s), then processed@`t` corresponds to original@`t+T`. Sampling processed@33s against original@40s when the cut offset is 7s gives a garbage whole-frame diff (40+, everything "different"). Before diffing, compute the offset and sample matching content times: processed@`t` = original@`t + start_cut`. A clean diff shows whole-frame ~1.0 and only the watermark region elevated; a whole-frame diff of tens means the frames aren't the same content moment, so the comparison is invalid, not a verdict.
## When the user "still sees" the watermark after you removed it
That's browser CACHE, not the file. The video was replaced but the browser kept serving the old clip. Bump a cache-busting `?v=N` (increment each rebuild) on the `<source>` URLs and tell the user to hard-refresh. Also re-check the delivered file's watermark region with the pixel-diff above before assuming the file is wrong.
## Honor the user's explicit start time
When Max says the clip should "start at 7s" / "from 7s to the end", use THAT range as the source cut — do not substitute a cropped window you picked yourself. His stated cognitive content range ("from 7 seconds to the end") is the spec; his feedback that a face is visible at 0–5s is exactly why he gives it. Cut with `ffmpeg -ss <start> -i in` and run to end of file (`-t` omitted unless he gives an end). Frame-sample the first seconds to confirm the start frame has no face.
## Max's preferences
- **Continuous single-take over spliced compilations.** He rejected a woman video that was a chopped compilation of many clips and asked to pull the woman as ONE continuous piece from the man2 file instead.
- **Exact second-level cut points** (".end at 17s", "cut first 2s", "start at 17 end at 27"). Honor the exact number; if a cleaner frame (e.g. hand close-up) sits just before the stated mark, use it and tell him why.
- **Trims are relative to each rendered video's own timeline**, not source time, when he speaks in video-seconds.
- **Trust his corrections** over vision auto-identification: he will name the true set ("2 men" -> "3 men + women") and expects re-splitting accordingly.

## Blurring genitals + trimming front/back title text (explicit content)
When Max wants a Tantra video anonymized ("blur so genitals aren't in clear view" + "cut out front and back of text", save as `..._blurred.mp4`), deliver a PROFESSIONAL look — he rejects hard censor boxes and wants a feathered, darker, cinematic blur ("like the woman for tantra page").
1. **vision_analyze is UNRELIABLE and REFUSES on explicit frames** — it contradicts itself, misreads timestamps, and refuses bounding boxes. Use only SAFE yes/no prompts ("is any white title text visible?", "is there a soft feathered blur over the pelvic region?"). NEVER trust it for color: verify chroma programmatically (ffprobe signalstats SATAVG; 0 = grayscale bug).
2. **Text trim, frame-accurate**: sample start (0–14s) and last ~25s at fps=1, build a labeled contact sheet, read the second the front title disappears and the back title reappears. `trim=start=S:end=E,setpts=PTS-STARTPTS`, e.g. keep 10→258.5 (Lingam 1080p), 10→161.5 (Yoni 720p). Output time `t = source_t - trim_start`.
3. **Feathered blur, NOT a box**: precompute a grayscale feathered-ellipse mask PNG in PIL (white center = blur, black edges, smooth falloff). Blur only a generous crop region around the pelvis with `boxblur=35:3` (fast, looks Gaussian; skip `gblur` — large sigma is very slow; skip downscale-upscale — streaky artifacts). Then `[blurred_crop][mask]alphamerge` and `[base][blend]overlay=x:y:enable='between(t,80,242)'` to gate to the genital window. Mask white→blur blends organically; feather hides the region edges.
4. **Darker cinematic grade** to unify the look: `eq=brightness=-0.08:contrast=1.05:saturation=0.95:gamma=0.91,vignette=PI/4.5` on the whole frame. Grading the whole frame (not just the patch) stops the blur reading as a separate element.
5. **PERFORMANCE PITFALLS (critical, each cost me a render)**:
   - `geq` masks are per-pixel and pathologically SLOW — never use `geq` for the mask; generate the mask PNG offline in PIL.
   - `-loop 1 -framerate 25 -i mask.png` makes the mask an INFINITE stream and grinds ffmpeg (20s clip timed out at 180s+). Pass the mask PNG as a SINGLE image input (no `-loop`); `alphamerge` reuses that frame. This was ~50x faster (15s clip: 6.4s).
   - `vignette`/`gblur` on 1080p adds real cost — fine after looping bug is fixed (~110s for 248s 1080p).
6. **Command**: `ffmpeg -y -i in.mp4 -i feather_mask.png -filter_complex_script graph.fg -map "[out]" -an -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -movflags +faststart out_blurred.mp4`. Write the filtergraph to a `.fg` file to dodge shell-quoting of the geq/eq expressions. **Max said "no audio needed"** on the blur case — drop with `-an`.
7. **Verify after render**: sample output frames across the keep window; confirm zero title text at start/end, soft feathered blur through the genital window, unblurred cleanup outside it, darker grade with color retained.

7. **Whole-frame for public pages — PREFERRED for "hint only, not explicit"**: when Max wants the video on a forward-facing massage page (Lingam/Yoni) and says "blur all, not parts" / "hint only, not sexually explicit," blur the ENTIRE frame (so breasts and genitals both go indistinct), not a patch. Simple graph: `[0:v]trim=start=S:end=E,setpts=PTS-STARTPTS,boxblur=40:3,eq=brightness=-0.08:contrast=1.05:saturation=0.95:gamma=0.91,vignette=PI/4.5[out]`, `-an`. boxblur=40:3 is the safe floor that makes genitals/breasts non-identifiable while staying a warm sensual hint (vision on a strength matrix confirmed: 20/30 still explicit, 40 = hint). No mask input needed → simpler and faster.

## Pulled ad clips carry burned-in CAPTIONS + a brand mark ("cut overlay")
A YouTube-sourced spa/ad clip is not clean: expect animated marketing captions AND a brand mark burned into the MIDDLE of the frame (measured on the Ripple couples clip: glyphs at y 245-302, x 380-900, centred on x=640, over the dark gap between the tables). Find them, then remove them.

1. **Detect with a temporal static+bright map, and READ THE MAP — never the raw frame.** Build it offline: over a 1.2 s window compute `sd = frames.std(axis=0)` and `score = where(sd < 3.0, clip(mean - minimum_filter(mean,13),0,255), 0)`, save as PNG (x4). Burned-in text is static while the camera drifts, so it survives as clean glyph shapes — vision reads the MAP correctly and reports exactly one cluster with a bbox. Repeated full-frame reads of the RAW frame are unreliable (it fabricated three different captions on a clip where a plain `>=235` bright test found nothing).
2. **Decisive proof that the text is real (not a vision hallucination):** (a) the strings differ between reads and match the source's own video description copy; (b) split the frame at x=640 and read both halves — text that continues across the seam ("need to esca" | "pe together?") cannot be a hallucination; (c) the static+bright map shows a wide-short cluster (w>=90, h<=50) in the band.
3. **Threshold pitfalls that hid the captions from me:** white caption text over a dim-but-not-black band is missed by `>=235` bright-pixel tests, by `>=35` local contrast (blurred text has soft edges), and by tesseract (returns empty). The `sd<3 AND local-contrast>=12` map above is what actually isolates it. Background content (towel edges, fabric) also passes as "wide+short" — confirm any residual cluster by cropping it and reading the crop, not by shape alone.
4. **Removal = feathered blur band, applied to the whole clip** (no time gating — the caption's text and position change). Build the mask PNG offline in PIL over the measured glyph box, padded ~20px, Gaussian-blurred by ~feather/2, then resaturated (`clip((a-18)*255/237,0,255)`) so the plateau is near-solid and only the rim is soft. Graph: `[0:v]GRADE,split=2[b0][b1];[b1]boxblur=34:2[bb];[bb][1:v]alphamerge[band];[b0][band]overlay=0:0,vignette=PI/4.5`. Pass the mask as a SINGLE image input (`-i mask.png`, never `-loop`).
5. **Verify with the same deterministic map, not with vision on the full frame:** recompute the static+bright map on the OUTPUT over the band — the caption cluster must be gone — then read 3x crops of the band to confirm "text NO / patch edge NO". A residual wide+short cluster outside the mask is content; crop and read it before claiming text.

## Seamless loop for a drift-only source
A 15 s ad clip has no return-to-start moment (frame 0 vs all later frames: diff grows monotonically), and no black dips to hide a seam. Loop it with a tail-into-head crossfade: `[a]trim=0:14.088,setpts=PTS-STARTPTS,fps=25[main];[b]trim=0:1.0,setpts=PTS-STARTPTS,fps=25[head];[main][head]xfade=transition=fade:duration=1.0:offset=13.088`. **Re-assert `fps=25` after each `trim`/`setpts` or xfade dies with "inputs needs to be a constant frame rate; current rate of 1/0 is invalid".** The crossfade roughly halved the seam diff (17.7 -> 8.4 mean abs) and reads as the dissolve style the source itself uses.

## Never render or check out into /tmp
A worktree under /tmp was wiped mid-run by another agent / the tmp cleaner: the worktree registration disappeared, `site-tools/` vanished, and the file I had just written was left in an empty directory. Put lane worktrees at `<repo>/.worktrees/<lane>` and keep render artifacts, masks and scripts under `~/Desktop/Tantra/<page>-bg/`. Re-verify `git rev-list --count HEAD..origin/main` and that `site-tools/` exists before running any gate.

## Page-background videos for TantraStudio (tantrastudio.app)
Max builds darkened, web-ready BACKGROUND videos for TantraStudio pages (session pages like /sessions/lingam-healing and the Yoni page, plus blog posts like /blog/tantra-vs-regular-massage).
- **Sources** are course lesson videos under `/Users/maxpetrusenko/Desktop/Tantra/course/_edited/<N - ...>/Lesson X - ....mp4` — 1928x1080 @60fps, ~5-21 min, each has an unrelated AAC audio stream (drop it with `-an`).
- **Approved look Max called 'perfect'** — use EXACTLY for every page background: `scale=1280:720,eq=brightness=-0.12:contrast=1.05:saturation=0.90:gamma=0.86,vignette=PI/4.5`, encode `-an -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p -movflags +faststart`. Output as `<page>-bg-preview.mp4` in the Tantra folder. This page-background grade is DARKER than the blur-file grade above (which uses brightness=-0.08).
- **Max states the cut window explicitly** (e.g. '2 to 3 minute' = 120→180s, '1 to 2 minute' = 60→120s, '10 sec to 48' = 10→48s). Honor it. `-ss` before `-i` (fast keyframe) is fine for these, or `trim`/`setpts` for frame-accurate.
- **These pages are forward-facing/public.** Aesthetic = a sensual 'hint', NOT sexually explicit. If a clip would show genitals/breasts in clear detail, use whole-frame blur (`boxblur=40:3`) BEFORE the grade (see the whole-frame rule in the blur section).
- **Max wants watermarks gone from page backgrounds.** Verify with the pixel-diff / static+detail method in this skill, never trust vision. The course lesson videos checked so far have NO real baked-in watermark — the static corner is just black background, and low-contrast right-edge detail is a FALSE artifact (my block-edge-resize detector over-flags the ~8px right-edge strip; vision confirms the actual right-edge crops are clean), not a logo. Don't chase it.
- **Max prefers:** (a) show a smaller PREVIEW first and get his OK before wiring it into a page; (b) run these as ASYNC SUBAGENTS (delegate_task) to keep the main context lean. Pass the grade values above verbatim in subagent context, and require the child to report absolute output paths.

## Pitfalls
- `-ss` before `-i` = fast keyframe seek (may be off); `-ss` after `-i` = frame-accurate but slower. For precise cut points on short clips use output `-ss` after input.
- Concat demuxer resolves `file '...'` paths relative to the list file — use absolute paths.
- The woman/man-2 content can overlap in source; when Max says one video "has two videos in it" (man 1-17, woman 17-end), split the SINGLE video at that boundary rather than rebuilding from separate scenes.
- Don't assume the person count from sparse contact sheets — confirm before final render if identity is ambiguous.
