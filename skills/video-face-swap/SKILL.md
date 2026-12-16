---
name: video-face-swap
description: Use when replacing faces in a video.
---

# Video Face Swap

Replace one or more faces in a video with a fixed identity, using FaceFusion headless.
Two facts drive everything below: FaceFusion's face **selector silently discards faces**,
and its swapper applies **one identity per pass**.

## Hard rules

- **Set BOTH `--face-selector-gender` AND `--face-selector-race` explicitly.** If either is
  left on `auto`, FaceFusion derives that attribute from your SOURCE image and then filters
  the target faces down to matches — silently dropping every person who does not match.
  This is the #1 cause of "only one face got swapped". Two different people need two
  different (gender, race) pairs. Setting both explicitly also skips the derivation, so the
  source image's own classification stops mattering.
- **Report coverage, not just success.** A pass that swaps the face-rich part of a clip and
  silently stops partway (wide shots, small faces, occlusions, a picture-in-picture tail)
  looks like a clean result in a single still and is wrong when the clip is watched. Every
  delivered swap gets a per-frame coverage map, and the unswapped spans get stated to the
  user explicitly rather than left to be discovered.
- **One source image = one identity, applied to every face the selector returns.** The
  swapper averages all `-s` paths into a single source face and loops it over the selected
  targets. You cannot give person A and person B different identities in one pass; chain
  passes instead (step 6).
- **Verify a swap by measuring pixels, never by asking a vision model.** Vision produced
  both failure modes on the same job: a false negative at low resolution (called a swapped
  face "identical to the original") and a false positive on a side-by-side grid (named the
  the wrong panel as changed, twice). `scripts/verify_swap_regions.py` settles it in seconds.
- **Calibrate a coverage metric before reporting a gap from it.** A threshold tuned on
  large faces reports small-face swaps as no-ops. Before telling the user a span was not
  swapped, confirm the metric registers a frame you already know was swapped; if every
  sampled frame reads 0.00%, suspect misaligned inputs or a wrong `--start` rather than a
  full-clip failure. An uncalibrated "unswapped span" is a false finding you have to
  retract, and it makes the user distrust the numbers that matter.
- **Never process a file that is still being written.** A file being re-encoded in place has
  a size that grows between reads and an mtime equal to now. Detect a writer in this order:
  `stat -f "%m %z" <path>` against `date +%s` (equal = touched this second); read the size
  twice a few seconds apart (growth = a writer); `lsof <path>` or `lsof +D <dir>` names it,
  with the FD showing `w`. Copying a mid-write file yields a truncated input, and the
  downstream failure presents as a corrupt source rather than as a race.
- **Three disagreeing sizes for one path is a writer, not a failing disk.** `ls`, a
  filesystem stat, and a real `dd` byte count can each return a different number while a file
  is being replaced under them. Do not escalate that disagreement into a volume or
  filesystem verdict: confirm no writer holds the path, wait for its PID to exit, then take
  one real byte count. A *derived* file (a trimmed/edited output the user names) is exactly
  the path a batch job regenerates, so check for a mid-run pipeline there too.
  `maxiclaw-external-volume-access` covers what a genuinely failing volume looks like.
- **Match source skin tone to the target.** The swapper replaces the face region only and
  does not transfer skin tone. A light face on a dark body reads as a pasted mask.
- **On Apple silicon encode with `h264_videotoolbox`** and run `--execution-providers coreml`.
  Set `PATH` so Homebrew's `ffmpeg` resolves inside the venv or FaceFusion aborts with
  `ffmpeg is not installed`.

## Procedure

1. **Prove the target is stable.** Confirm no writer holds it before doing anything else
   (`lsof <path>`, mtime vs `date +%s`, size sampled twice). If the user points at a
   trimmed/edited file, also check whether a trim pipeline is mid-run — that path may be
   regenerating. Wait for the writer to exit, then verify with a real byte count.
2. **Stage the target locally** on the machine that will process it, and check the byte
   count matches the source exactly. Processing straight off an external HFS volume
   re-reads a flaky device for every pass. When locating the file on such a volume, go
   through its read-only `4tb` helper — and treat an empty `4tb find` as "raise `-t` and
   retry", never "not on the volume": a walk that exceeds its timeout returns nothing with
   no error, and `-name` is the only match flag (`-iname` is rejected outright). Match a
   distinctive substring rather than a remembered full name: the chapter-number prefix
   differs between a source file and its trimmed output, so the name the user quotes may not
   be the one on disk. When the stated name disagrees with the filesystem, surface the
   discrepancy and confirm which copy to use rather than silently normalising it.
3. **Contact-sheet the whole timeline and pick the window before running anything.** Sample
   at `fps=1/60`, tile, then re-sample finer (`fps=1/10`, `fps=1/5`) around candidates.
   Swap quality is dominated by face size in frame: a 128px swapper is hopeless on a small
   face. Use `--trim-frame-start`/`--trim-frame-end` (frame numbers at source fps) rather
   than pre-cutting — the pipeline streams frames, so trimming is free.
4. **Choose one clean source face per person.**
   - Generate them; no login needed:
     ```
     UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126.0 Safari/537.36"
     curl -s -c cj.txt -o /dev/null -A "$UA" "https://this-person-does-not-exist.com/en"
     curl -s -b cj.txt -A "$UA" -H "Referer: https://this-person-does-not-exist.com/en" \
       "https://this-person-does-not-exist.com/new?time=$(date +%s)&gender=male&age=adult&etnic=black"
     # -> {"generated":"true","src":"/img/avatar-gen<hex>.jpg"}
     curl -s -b cj.txt -A "$UA" -H "Referer: https://this-person-does-not-exist.com/en" \
       "https://this-person-does-not-exist.com<img>" -o face.jpg
     ```
     Returns 1024x1024 JPEGs. The cookie jar plus the `Referer` header are both required —
     without them the endpoint returns JSON but the image fetch is refused.
     `thispersondoesnotexist.com/image` 404s; do not use it.
   - Screen every candidate on a contact sheet before committing. Reject: children, a second
     face at the edge, glasses, hands/objects over the face, non-frontal poses. The generator
     returns these often enough that screening is faster than a failed render.
5. **Rehearse on a short window first.** Run ~10 frames and check which face moved before
   paying for the full segment — a 750-frame pass costs ~20 min.
6. **One pass per identity; chain passes through the output.** Each pass swaps AND enhances
   its own filtered face, so two people need only two passes and both end up enhanced:
   ```
   # pass 1 — swap + enhance person A
   facefusion.py headless-run -s srcA.jpg -t target.mp4 -o pass1.mp4 \
     --processors face_swapper face_enhancer \
     --face-selector-mode one --face-selector-order large-small \
     --face-selector-gender female --face-selector-race white \
     --face-detector-model yunet --face-detector-score 0.5 --face-tracker-score 0.2 \
     --face-swapper-model inswapper_128_fp16 --face-swapper-pixel-boost 512x512 \
     --face-enhancer-model gfpgan_1.4 --face-enhancer-blend 80 \
     --execution-providers coreml --output-video-encoder h264_videotoolbox \
     --trim-frame-start <start> --trim-frame-end <end>

   # pass 2 — same, person B, target = pass1 output, no trim args
   facefusion.py headless-run -s srcB.jpg -t pass1.mp4 -o final.mp4 ... --face-selector-gender male --face-selector-race black
   ```
   Do NOT reach for one pass with `--face-selector-mode many`: every face gets the same
   identity, which looks like two people sharing a face.
7. **Verify with measurement**:
   ```
   python scripts/verify_swap_regions.py original.png swapped.png WOMAN=580,110,340,260 MAN=1250,0,350,320
   ```
   A landed swap moves roughly 10-40% of the pixels inside the face box; an untouched face
   sits at 0.00%. Confirm BOTH people moved, and that the count of moved regions matches the
   number of people asked for before reporting success. Those percentages assume the box is
   TIGHT on the face: a swap on a ~50 px face moves only ~0.1% of a full 1080p frame, so a
   full-frame region makes a real swap read as noise. Measure a box around the face.

   Then check coverage across the WHOLE clip — one still cannot show that a pass died
   partway:
   ```
   python scripts/pixel_coverage_map.py original.mp4 swapped.mp4 --start <trim_start_seconds> --every 10
   ```
   It prints contiguous swapped / NOT-SWAPPED spans from the per-frame percentage of pixels
   that moved, and the sampling makes it cheap on a long clip. Do NOT use per-frame PSNR for
   this: a swap on a small face barely moves global PSNR, so a PSNR threshold reports frames
   that WERE swapped as "not swapped".

   Attribute changes to the right pass by diffing an intermediate pass output against the
   final: comparing pass1 against final gave the woman 0.00% and the man 13.8%, proving pass
   2 touched only its own person. A region that moves in the final but not in pass1 belongs
   to the later pass.

## Pitfalls

- **FaceFusion `job-*` steps CONCATENATE, they do not chain.** `job_runner.finalize_steps`
  calls `concat_video` over the per-step outputs, so a multi-step job stitches separate
  clips end to end rather than feeding step 2 the result of step 1. For sequential
  processing on one video, run separate `headless-run` invocations with `-t` set to the
  previous pass's output. See `references/facefusion-internals.md`.
- **A vision model is not a diff.** Do not ask it "did the face change" and act on the
  answer. It misses small-in-frame changes and it confabulates which panel changed on a
  comparison grid. Use it only to describe WHAT a face looks like (hair, apparent age,
  seams, colour mismatch), and use pixel measurement for WHETHER it changed.
- **A landed swap can still be invisible — that is the pose and the source, not a bug.** The
  mask covers the face only: ears, hair, silhouette, body and clothing are untouched, so head
  shape reads as unchanged. A profile subject additionally hides the geometry a swap
  transfers (inter-eye spacing, face width), and a source resembling the target gives the
  blend nothing to work with. When the user says they cannot see the change, do not re-run
  the pipeline: show a magnified tight crop of the features that DID move (mouth, nose tip,
  jaw line), name the reason, and change the SOURCE face for distinctiveness. Source choice
  is the only real lever.
- **Count moved clusters, do not trust one box.** When faces are small or boxes overlap,
  project the changed-pixel mask onto columns (and rows) and count contiguous clusters: N
  clusters = N regions that moved. That is how you prove both people changed in a wide shot
  instead of assuming one box covers both.
- **Create the log directory BEFORE launching a `nohup` render.** The shell sets up
  `> dir/log 2>&1` before the command runs, so a `mkdir` inside the script is too late: the
  redirect fails and the background job never starts, leaving you polling a log that does not
  exist.
- **Never pipe a long render through `tail`.** It buffers until the process exits, so you lose
  live progress on a job that costs ~20 min per pass. Pipe `| tr '\r' '\n' >> logfile` and poll
  the file instead.
- **The classifier fails on small or turned faces, and that presents as a coverage gap, not
  a detector failure.** `one`/`many` re-filter EVERY frame, so a person whose face is too
  small (or too far in profile) to classify gets dropped on exactly those frames and the swap
  silently stops for that span. Separate the two causes before changing anything: draw boxes
  with `--processors face_debugger --face-debugger-items bounding-box` (valid items are
  `bounding-box`, `face-landmark-5`, `face-landmark-5/68`, `face-landmark-68`,
  `face-landmark-68/5`, `face-mask` — NOT `bbox`). Boxes drawn + still no swap = the
  classifier dropped the face, not the detector.
- **`reference` mode is the fix for small faces — reach for it when `one`+filters leaves
  gaps.** In reference mode `sort_and_filter_faces` runs only over the faces of ONE reference
  frame; the per-frame targets come from `track_faces` UNfiltered and are then chosen by
  embedding distance. So the classifier has to succeed once, and identity is matched across
  the whole clip — including wide shots where per-frame classification fails. Measured
  separable on a two-person shot: `--reference-face-position 0` moved only the woman, `1`
  only the man, while `one`+filters had swapped neither. Requirements: set
  `--workflow-mode image-to-video` (otherwise `--reference-frame-number` is ignored and a
  still is read from a video path), pick a reference frame where the targeted face is large
  and cleanly detected, keep the explicit filter pair set anyway (it gates which reference
  face is eligible), and **rebase `--reference-frame-number` for every chained pass** — pass
  2's target is already trimmed, so the same instant is `frame - trim_frame_start`; an
  out-of-range number silently yields no reference face and no swap at all. `one` + explicit
  filters stays the simpler default whenever both faces classify reliably.
- **`--temp-frame-format` is a red herring.** Frames stream through ffmpeg pipes; the real
  disk cost of a FaceFusion install is the CoreML compiled-model cache. See
  `references/facefusion-macos-setup.md` before blaming temp frames for a full disk.
- **Long runs need a disk guard.** A full-disk condition takes down every other service on
  the host. Poll free space while the job runs and kill it below a floor rather than
  discovering the overflow afterwards.
- **Budget honestly.** Measured on an M4 with CoreML: ~1.2-1.8 s/frame at 1080p25 for
  swap+enhance. A 30 s clip is ~20 min per pass; a 13 min video is ~10 h. Say the number
  before starting, and always test a window first.

## Out of scope for FaceFusion

- **No body, skin-tone or body-shape processor.** The complete processor set is
  `age_modifier, background_remover, deep_swapper, expression_restorer, face_debugger,
  face_editor, face_enhancer, face_swapper, frame_colorizer, frame_enhancer, lip_syncer` —
  `frame_colorizer` colourises black-and-white footage, it does not recolour skin. Say this
  plainly when asked rather than implying the pipeline can be talked into it.
- A skin-tone shift is a masking problem (person/skin mask plus a LAB colour transfer), not a
  FaceFusion setting; `background_remover` supplies the person silhouette.
- Body reshaping is a generative problem. A displacement warp inside a person mask bends
  whatever is draped on the body — rope, straps, tight clothing — and against a dark
  background those artefacts read as broken. State the real cost (GPU, a separate pipeline)
  instead of shipping a warp.
- For anonymisation work, say out loud that a face swap leaves tattoos, scars and the setting
  intact, and those are often stronger re-identification vectors than a profile face.

## Support files

- `references/facefusion-internals.md` — read-from-source truth about the selector, the
  swapper's single-source loop, the job runner's concat behaviour, and how to drive
  FaceFusion's own API from an ad-hoc Python script.
- `references/facefusion-macos-setup.md` — install recipe, the `ffmpeg`/`PATH` requirement,
  execution providers, and the CoreML cache disk trap.
- `scripts/verify_swap_regions.py` — pixel-difference verifier: MAD + %-pixels-changed per
  named region between two images.
- `scripts/pixel_coverage_map.py` — per-frame coverage map by pixel delta; the default tool
  for finding spans that were never swapped. `--clusters` also counts how many separate
  regions moved in a frame.
- `scripts/psnr_coverage_map.py` — PSNR-based predecessor, kept for large-face-only clips.
  Blind to small-face swaps; prefer the pixel map.
- `templates/two_pass_face_swap.sh` — copy-and-edit driver for the two-identity chain.
