---
name: video-face-swapping
description: Use when swapping a face in a video (FaceFusion).
---

# Video face swapping (FaceFusion)

Replace the face of a subject in a video with a different identity — generated synthetic
or supplied. Run it on the M4 Mac mini (`ssh mini`), which owns the media library and the
ffmpeg install; the main Mac stays the control plane.

Design the job around two facts before touching anything: a good swap costs roughly
**57 s of wall clock per 1 s of 1080p video** on the M4, and the CoreML model cache costs
**~2.6 GB of disk** paid once. Both are budgeted up front, not discovered mid-run.

## Order of work

1. Resolve the target and confirm nothing is still writing it.
2. Pick a face-quality window from a contact sheet. Never swap a whole video to "see if it
   works".
3. Get exactly ONE source face image and verify it with vision.
4. Install FaceFusion once (uv venv, no conda).
5. Smoke-run a handful of frames to force the model download and compile the CoreML cache.
6. Run the real range, disk-guarded, detached.
7. Verify on CROPPED face regions at native resolution, side by side with the original.

### Confirm the target is finished

A file inside a rendered library (e.g. `shibari-trimmed/`) may be an ffmpeg output that is
still growing. Consuming it mid-write gives a silently truncated source: `cp` and `dd`
exit 0 while writing far fewer bytes than the file holds.

    ssh mini 'stat -f "%m %z %N" "<path>"; date +%s'                is mtime == now?
    ssh mini 'lsof "<path>"'                                        names the writer PID
    ssh mini 'while kill -0 <pid> 2>/dev/null; do sleep 10; done'   wait for it to exit

Three signs together mean an active writer: mtime equal to the current epoch second, a
byte count that differs between two reads seconds apart, and an `lsof` entry open for
writing. Wait for that PID to exit, then re-verify size before using the file — and do
not kill a writer that belongs to a user job.

Do not trust `ls -la` size on that volume: it answers from cached metadata and will
disagree with both the growing file and a real read. Full 4TB access procedure lives in
the `maxiclaw-external-volume-access` skill.

Use `os.statvfs` for every free-space number, including disk guards. `df` lags and reports
cached values on a busy volume — it stayed pinned for minutes after a 2.1 GB cleanup while
statvfs moved correctly.

## Install (once per host)

FaceFusion's own installer demands a conda environment unless passed `--skip-conda`.
Skipping conda entirely is cleaner and equivalent:

    ssh mini 'export PATH=/opt/homebrew/bin:$PATH
      mkdir -p ~/faceswap/work
      git clone --depth 1 https://github.com/facefusion/facefusion.git ~/faceswap/facefusion
      cd ~/faceswap/facefusion
      uv venv --python 3.12 .venv
      source .venv/bin/activate
      uv pip install -r requirements.txt'

Verify the execution provider registered before running anything real:

    python -c "import onnxruntime as o; print(o.__version__, o.get_available_providers())"
    # 1.29.0 ['CoreMLExecutionProvider', 'AzureExecutionProvider', 'CPUExecutionProvider']

The PATH trap that looks like a broken install: FaceFusion exits with
`[FACEFUSION.CORE] ffmpeg is not installed` when ffmpeg is not on `PATH`. Non-login ssh
shells do not get `/opt/homebrew/bin`, so every run script must start with
`export PATH=/opt/homebrew/bin:$PATH` — the same applies to the `uv`, `ffmpeg` and
`ffprobe` calls you make around the run.

## Source face

One image, passed as `-s/--source-paths`. A single static source gives a constant identity
across every frame by construction — no per-frame drift, no flicker — so this is the whole
identity budget of the job.

Synthetic faces from `this-person-does-not-exist.com` work and need no account. The
endpoint is session-bound: it returns a JSON stub or a 404 HTML page unless you carry a
cookie jar and a `Referer`:

    curl -s -c cj.txt https://this-person-does-not-exist.com/en
    R=$(curl -s -b cj.txt -H "Referer: https://this-person-does-not-exist.com/en" \
      "https://this-person-does-not-exist.com/new?time=$(date +%s)000&gender=random&age=random&etnic=random")
    SRC=$(echo "$R" | python3 -c "import sys,json;print(json.load(sys.stdin)['src'])")
    curl -s -b cj.txt -H "Referer: https://this-person-does-not-exist.com/en" \
      "https://this-person-does-not-exist.com$SRC" -o face.jpg

Returns 1024x1024 JPEGs. Verify the pick with vision first: one face, front-facing,
centred, unobstructed, evenly lit. Prefer a **neutral closed mouth** — an open-mouth smile
and an exposure that differs from the target both survive into the composite. Anything the
source lacks that the target has (a nose ring, a piercing) is erased by the swap.

## Choosing the window

Contact-sheet the timeline, then narrow. Most of a talking-head library is wide shots and
hands, and a swap only looks convincing where the face is large and frontal.

    # whole edit, one frame per 60 s
    ffmpeg -v error -i target.mp4 -vf "fps=1/60,scale=480:-1,tile=4x4" -frames:v 1 -y sheet.png
    # narrow a candidate span, one frame per 10 s
    ffmpeg -v error -ss <t> -t <dur> -i target.mp4 -vf "fps=1/10,scale=300:-1,tile=4x4" -frames:v 1 -y win.png

vision_analyze each sheet and ask per tile: is a face visible, how large (close-up /
medium / small), and is it front-facing. Pick the span with the largest sustained frontal
face. Cells read row-major, so tile N = (N-1) x the sampling interval.

`--trim-frame-start` / `--trim-frame-end` run a sub-range without pre-cutting the file.
They are SOURCE frame numbers: at 25 fps, t=505 s = frame 12625.

## Run

`scripts/mini_facefusion_run.sh` carries the verified flag set, the PATH export, the disk
guard and a log that keeps progress live. Prefer it over hand-writing the invocation. The
flag set it encodes:

    --processors face_swapper face_enhancer
    --face-detector-model yunet --face-detector-score 0.5
    --face-selector-mode one --face-selector-order large-small
    --face-tracker-score 0.2
    --face-swapper-model inswapper_128_fp16 --face-swapper-pixel-boost 512x512
    --face-enhancer-model gfpgan_1.4 --face-enhancer-blend 80
    --execution-providers coreml
    --output-video-encoder h264_videotoolbox --output-video-quality 95
    --output-audio-encoder aac

`--face-selector-mode one` swaps exactly ONE face per frame — with `large-small` it took
the closer, more frontal subject and left the other person untouched. To target a specific
subject, that needs `--face-selector-mode reference` plus the reference-face options (see
`headless-run --help`); confirm which subject with the user before spending a render on it.

Launch detached, and **create the log directory before the redirect** — the shell
evaluates `> ~/faceswap/logs/x.log` before the script can `mkdir` it, so a missing
directory means the job silently never starts:

    ssh mini 'mkdir -p ~/faceswap/logs; cd ~ && nohup bash ~/mini_facefusion_run.sh 12625 13375 clip1 > ~/faceswap/logs/wrap.log 2>&1 &'

## Cost and progress

First frame after a cold start takes ~20-28 s while CoreML compiles; steady state is
~1-2 s/frame. Measured: 30 s of 1080p25 (750 frames) = **23.3 min**. A 13-minute edit
extrapolates to ~10 h. Price the scope to the user before launching a full-length render.

Read progress from the encoder's temp file, not from the process output:

    ssh mini 'stat -f %z /private/var/folders/*/T/facefusion/target/temp.mp4'

Final size is roughly `duration_s x output_bitrate / 8`; that against the current size
gives the ETA.

## Disk

- `--execution-providers coreml` compiles every model to CoreML and caches it in
  `facefusion/.caches/<ort-version>/`. That cache is the dominant disk cost (~2.6 GB) and
  is one-time. Budget for it, and do not delete it to "free space" — the next run pays it
  again.
- Frames stream through ffmpeg pipes; no extracted frame files land on disk. The only
  large transient is the encoder output above.
- On a tight host, guard the run instead of watching it: sample real free space with
  `os.statvfs` and kill the job below a floor. The floor belongs above the host's comfort
  line, not at zero, because the machine is usually also serving always-on services.

## Verifying the swap (where this goes wrong)

Verify on a CROP of the face region at native resolution, original against output, side by
side. A downscaled full frame or a ~470 px contact-sheet strip reads as "identical" even
when the swap landed cleanly — the face is too small to judge, and the check returns a
false negative that looks like a failed swap.

    ffmpeg -i orig.png -i swap.png -filter_complex \
      "[0:v]crop=340:260:580:110,scale=680:520[a];[1:v]crop=340:260:580:110,scale=680:520[b];[a][b]hstack" \
      -frames:v 1 -y faces_cmp.png

Global per-frame PSNR is not diagnostic on its own: a mean of ~40 dB across a full swap is
re-encode noise, not evidence the swap failed. Do not use it to decide.

Check two things separately:

- **Identity** — one timestamp, crop of the face region, original vs output. Different
  person or not.
- **Consistency** — a strip of ~24 crops sampled every 0.5 s
  (`fps=2,crop=W:H:X:Y,tile=6x4`). Same identity throughout, no flicker or drift.

Then judge integration from a crop that includes neck and chest: a jaw/chin seam, a
face-vs-neck colour mismatch (the swapped face often reads cooler/greyer than the target's
own skin), and a softness discontinuity against surrounding hair and props.

## Quality knobs, in order of impact

1. `--face-swapper-model hyperswap_1a_256` — 256 px identity against `inswapper_128`'s
   128 px. On a close-up face this is the ceiling; `--face-swapper-pixel-boost` only
   upscales a low-resolution result and cannot add identity detail.
2. `--face-enhancer-model codeformer` at `--face-enhancer-blend 60-70`; `gfpgan_1.4` at 80
   tends to read soft against a sharp surrounding frame.
3. `--face-mask-types box occlusion` plus `--face-mask-blur 0.2-0.4` to soften the face
   boundary.
4. Source image: neutral mouth, lighting matched to the target (see Source face above).

An `inswapper_128_fp16` + `gfpgan_1.4` result is casual-pass at best on a close-up — good
enough to prove the pipeline works, not good enough to pass as real footage. Say so plainly
and offer the upgrade rather than presenting it as finished quality.

## Pitfalls

- Do not pipe a long-running run through `tail` to "see progress". `tail` buffers until EOF,
  so the log stays empty for the whole job and every intermediate signal is lost. Redirect
  to a file (`python -u ... > run.log 2>&1`) and read progress from the encoder temp file.
- Do not launch a full-length swap to test whether the pipeline works. Smoke-run a few
  frames first; that forces the model download and the CoreML compile, so the real run does
  not pay the cold-start cost again.
- Do not judge the result from a downscaled viewer, and do not let a low-resolution vision
  check talk you into "the swap didn't apply". Crop the face region, then look.
- Do not report a swap as done on the strength of the process exit code alone. Exit 0 means
  frames were written, not that the face changed.
