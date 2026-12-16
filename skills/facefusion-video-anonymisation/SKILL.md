---
name: facefusion-video-anonymisation
description: Use when face-swapping or matting video with FaceFusion.
---

# FaceFusion video anonymisation

## Setup that works (macOS / Apple Silicon, headless over ssh)

- FaceFusion exits with `[FACEFUSION.CORE] ffmpeg is not installed` when ffmpeg is not on PATH. A non-login ssh shell usually lacks `/opt/homebrew/bin` — `export PATH=/opt/homebrew/bin:$PATH` first.
- Its own installer demands conda. Use `uv venv --python 3.12` instead, then `uv pip install -r requirements.txt`.
- Target and output path extensions must match, or it errors `match the target and output extension!`. To run a pass on an already-produced clip, remux into a matching container first.
- `--execution-providers coreml` is roughly 10x CPU speed on Apple Silicon.

## The trap that silently swaps only one face

`face_selector.py::sort_and_filter_faces` derives gender and race **from your source image**, then filters target faces to match. With the defaults (`--face-selector-gender auto --face-selector-race auto`) a synthetic source classified female+white silently drops every other face. Symptom: one person swapped, everyone else untouched, no warning, exit code 0.

Rule: set BOTH explicitly. Setting both disables the derivation branch, so your values are used verbatim.

```
--face-selector-gender female --face-selector-race white   # one person
--face-selector-gender male   --face-selector-race black   # the other
```

Setting only one still triggers derivation for the other (the guard is `(source_faces and gender == 'auto') or (race == 'auto')`, and Python `and` binds tighter than `or`), so a half-explicit filter still misfires.

## Small faces need reference mode, not filters

Per-frame gender/race classification fails on small faces in wide shots and silently drops them. For clips mixing close-ups and wide shots use `--face-selector-mode reference`: the classifier only has to succeed on the single reference frame, then identity is matched by embedding across the whole clip.

```
--workflow-mode image-to-video \
--face-selector-mode reference --face-selector-order left-right \
--reference-frame-number <frame with a clear face> --reference-face-position 0 \
--reference-face-distance 0.35
```

`--reference-frame-number` is absolute in the target video. When chaining a pass onto an already-trimmed clip, convert it: `frame = original - trim_start`. An out-of-range number yields no reference face and therefore no swap, silently.

## Jobs CONCATENATE, they do not chain

`job-add-step` steps each run independently and `finalize_steps` concatenates their outputs via `concat_video`. A multi-step job produces clips stitched end to end, NOT operations applied in sequence. To apply operations in sequence, run separate `headless-run` passes, feeding pass N's output as pass N+1's `-t`.

## The face swapper applies ONE identity to every selected face

`process_frame` averages all source images into a single face (`average_face_identity`) and applies it to each selected target face. Passing two source images blends them; it does not assign one per person. Two people cannot get two identities in one pass — target them separately with gender/race filters or reference mode, in sequential passes.

## Model speed and quality (M4 16 GB, 1080p, CoreML)

| model | s/frame | 750 frames |
|---|---|---|
| birefnet_portrait (background_remover) | 14.5 | ~3 h |
| u2net_human (background_remover) | 2.2 | ~28 min |
| modnet (background_remover) | 1.4 | ~17 min |
| inswapper_128_fp16 + gfpgan_1.4 | ~1.45 | ~20 min |

Default to modnet: near-birefnet quality at 10x the speed. u2netp and silueta produced holes in the subject and background bleed on high-contrast studio footage — do not use them for matting.

## Disk: the CoreML cache is the cost, frames are not

`facefusion/.caches` stores compiled `.mlmodelc` weights and grows to several GB. Frames stream through ffmpeg pipes and cost almost nothing. On a nearly-full volume this cache is what trips a disk guard — check free space before a long run and abort below a floor rather than discovering it mid-render.

## Verify a swap with pixel arithmetic, never by eye

- **Never use global PSNR to decide whether a swap happened.** A swap on a ~70 px face changes too few pixels to move global PSNR below a naive threshold, so a correct render reads as "no swap". Measure **percent of pixels changed above a delta of ~12** within the region instead.
- **Measure the region, not the frame.** 0.1-0.3% changed inside a face region is a real small-face swap; a close-up is 20-40%.
- **Isolate each pass** by diffing pass 1's output against the final: only pass 2's target region should differ (0.00% everywhere else).
- **Align frames before diffing.** Comparing frame N of one video against frame M of another produces huge fake differences from motion alone. Match the sampling cadence or compute the frame index mapping explicitly.
- **Vision models invert the truth on small faces.** In practice a vision model called a real swap "identical", then reported swaps in the wrong panels twice more. Use vision for gross quality judgement only; settle every yes/no with pixel arithmetic.

## Background replacement

- Solid colour works and is clean: `--processors background_remover --background-remover-model modnet --background-remover-fill-color R G B A`.
- Pick a background value near the subject's edge luminance. A light background exposes dark fringes around dark hair and skin; a saturated colour fringes light elements such as rope; a mid-tone neutral is cleanest.
- Arbitrary/image backgrounds: **do not** fill with a key colour and `colorkey` in ffmpeg — it leaves visible fringe in hair. FaceFusion also cannot emit alpha: `--temp-pixel-format bgra --output-video-encoder libvpx-vp9` still yields `yuv420p`. Compute the matte yourself from the model ONNX and composite in Python.

## Two people, two identities, whole clip (working recipe)

Two sequential `headless-run` passes, both `--processors face_swapper face_enhancer`, second pass target = first pass output:

```
pass 1: --face-selector-gender female --face-selector-race white --reference-frame-number <N>
pass 2: --face-selector-gender male   --face-selector-race black --reference-frame-number <N - trim_start>
```

Each pass swaps and enhances only its own person, so both end up swapped and enhanced with distinct identities in two passes. Match each source to the target's skin tone — a light source on dark skin reads as an obvious paste-on.

## Speed: the pipeline floor dominates, passes are the only real lever

Measured on M4 16 GB, 1080p, CoreML, 125-frame passes (includes ~35 s model load):

| config | s/frame |
|---|---|
| face_enhancer alone (no swap at all) | 1.10 |
| face_swapper only, yunet | 1.52 |
| face_swapper only, retinaface | 1.50 |
| face_swapper + face_enhancer, yunet | 1.66 |
| face_swapper + face_enhancer, retinaface | 1.75 |

The frame pipeline (decode, detect, encode) alone costs ~1.10 s/frame, and the swap itself adds only ~0.4-0.6 s. Therefore:

- Dropping the enhancer saves ~8%. Not worth the quality loss.
- Swapping detector saves ~5%. Keep retinaface: it catches small faces that yunet silently drops, which is a correctness issue, not a speed one.
- **The only meaningful lever is the number of passes.** One identity per pass means two people cost 2x. Rule of thumb: 1 pass = 1.7 s/frame = ~22 min per 13 min of 1080p25; 2 passes = ~44 min.

If time matters more than distinct identities, `--face-selector-mode many` with the filter bypassed swaps every face in ONE pass at the same identity. Never promise two distinct identities and one-pass speed together.

## What FaceFusion cannot do

No body reshaping. No skin-tone or body-colour editing. `frame_colorizer` is for colourising black-and-white footage, not for shifting skin tone. Do not promise these from this tool.

A colour-threshold (YCrCb) skin mask **is not viable on rope footage**: the light tan rope falls inside the skin chroma range and dominates the mask, and pale clothing false-positives. Separating skin from rope or clothing needs a human-parsing model, not colour thresholds.
