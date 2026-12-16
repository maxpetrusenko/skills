# FaceFusion on macOS / Apple silicon

## Install (uv venv, no conda)

The shipped `installer.py` insists on an activated conda env unless `--skip-conda`, but the
requirements install fine into a plain venv:

```
export PATH=/opt/homebrew/bin:$PATH      # uv, git, ffmpeg live here
mkdir -p ~/faceswap && cd ~/faceswap
git clone --depth 1 https://github.com/facefusion/facefusion.git
cd facefusion
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt      # pins onnxruntime; do NOT hand-pin it
```

`requirements.txt` resolves to onnxruntime 1.29.0 for the `default` provider set. Do not
hand-install a different onnxruntime — the installer's job is to swap provider-specific
builds, and pinning the wrong one silently loses CoreML.

## ffmpeg on PATH is mandatory

FaceFusion shells out to `ffmpeg` and aborts immediately with `[FACEFUSION.CORE] ffmpeg is
not installed` when it cannot find it. A non-login `ssh` shell on maxiclaw does NOT have
`/opt/homebrew/bin` on `PATH`, so every invocation needs:

```
export PATH=/opt/homebrew/bin:$PATH
```

Put it at the top of any wrapper script rather than relying on the interactive shell.

## Confirm the provider before a long run

```
python -c "import onnxruntime as o; print(o.__version__, o.get_available_providers())"
```

Expect `['CoreMLExecutionProvider', 'AzureExecutionProvider', 'CPUExecutionProvider']` on
Apple silicon. Pass `--execution-providers coreml`. For output, `h264_videotoolbox` uses the
hardware encoder and is far faster than libx264 at the same quality.

## The real disk cost is the CoreML cache, not temp frames

Frames stream through ffmpeg pipes (read -> process -> encode, all piped), so `temp/` stays
empty and `--temp-frame-format` barely matters. What DOES consume gigabytes is the compiled
model cache:

```
facefusion/.caches/<onnxruntime-version>/<hash>/0_dynamic_nn/compiled_model.mlmodelc/
```

onnxruntime's CoreML EP compiles each ONNX model to an `.mlmodelc` plus
`model.espresso.weights`, and it is roughly the models' size again — **~2.6 GB** for a
typical face_swapper + face_enhancer + detector set. Facts that matter:

- It is a **one-time** cost per (onnxruntime version, model) pair. A re-run after the first
  compile adds almost nothing. Do not delete it to reclaim space and then re-run — you pay
  it again.
- It grows mid-run, on first use of each model, which is why free space can drop by
  gigabytes in the first minutes and then plateau.

## Do not misread a tight disk as the job's fault

APFS purgeable space and Spotlight index churn make `df` and `statvfs` free-space readings
swing by 1+ GB on a loaded host. Sample several times before concluding a job is eating the
disk. Use `os.statvfs` for a numeric reading rather than parsing `df`:

```
python3 -c "import os;s=os.statvfs('/System/Volumes/Data');print(round(s.f_bavail*s.f_frsize/1024**3,2))"
```

## Always run long jobs behind a disk guard

A full internal disk takes down every other service on the host. Wrap the run in a poller
that kills it below a floor instead of discovering the overflow afterwards:

```bash
bash run.sh "$@" & RUNPID=$!
while kill -0 $RUNPID 2>/dev/null; do
  FREE=$(python3 -c "import os;s=os.statvfs('/System/Volumes/Data');print(round(s.f_bavail*s.f_frsize/1024**3,2))")
  python3 -c "import sys; sys.exit(0 if $FREE < 1.5 else 1)" && { kill -TERM $RUNPID; break; }
  sleep 15
done
wait $RUNPID
```

A floor of 1.5 GiB is a reasonable last resort on a host that also runs always-on services;
treat anything under ~5 GiB as a condition worth reporting to the user rather than silently
working around.

## Buffer your logging so you can watch a long run

Piping progress output through `tail` **buffers everything until the process exits**, so a
40-minute job shows an empty log for 40 minutes. Either write the full stream to a log file
(`... 2>&1 | tr '\r' '\n' >> run.log`) or keep the buffering `tail` for the final summary but
monitor progress by another signal — the output encoder's temp file is a reliable one:

```
ss \
  lsof -p <encoder-pid> | grep mp4      # /var/folders/.../T/facefusion/<name>/temp.mp4
```

Its byte size grows linearly; divide final expected size by measured rate for an ETA.

## Measured throughput (M4, 16 GB, CoreML, 1080p25)

- face_swapper + face_enhancer, one face: ~1.2-1.8 s/frame steady state
- first frame after load: 15-30 s (model warmup / CoreML compile)
- face detection pass ("analysing"): ~17 fps, so ~45 s per 750 frames
- 750 frames (30 s of video) = ~20 min per pass

Extrapolate out loud before starting: a 13-minute source is roughly 10 hours.
