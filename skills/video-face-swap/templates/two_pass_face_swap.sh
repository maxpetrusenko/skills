#!/bin/bash
# Two-identity face swap: one pass per person, chained through the output file.
#
# Copy and edit the CONFIG block. Each pass swaps AND enhances its OWN filtered face, so
# both people end up enhanced without a third pass. Set BOTH --face-selector-gender and
# --face-selector-race per pass; leaving either on `auto` makes FaceFusion copy the SOURCE's
# classification and silently drop the other person.
#
# Run behind a disk guard for anything longer than a few minutes.
set -u
export PATH=/opt/homebrew/bin:$PATH          # ffmpeg + uv live here; mandatory

# ---------------- CONFIG ----------------
FF_DIR=${FF_DIR:-$HOME/faceswap/facefusion}
WORK=${WORK:-$HOME/faceswap/work}
OUT=${OUT:-$HOME/faceswap/out}
TARGET=${TARGET:-$WORK/target.mp4}
SRC_A=${SRC_A:-$WORK/src_a.jpg}     # e.g. the woman
SRC_B=${SRC_B:-$WORK/src_b.jpg}     # e.g. the man
SEL_A=${SEL_A:-"--face-selector-gender female --face-selector-race white"}
SEL_B=${SEL_B:-"--face-selector-gender male --face-selector-race black"}
TRIM=${TRIM:-"--trim-frame-start 0 --trim-frame-end 0"}   # frame numbers; empty = whole file
FINAL=${FINAL:-$OUT/face_swap_final.mp4}
# ----------------------------------------

cd "$FF_DIR" || exit 1
# shellcheck disable=SC1091
source .venv/bin/activate
mkdir -p "$OUT" "$(dirname "$FINAL")"

COMMON="--face-detector-model yunet --face-detector-score 0.5 \
 --face-selector-mode one --face-selector-order large-small --face-tracker-score 0.2 \
 --face-swapper-model inswapper_128_fp16 --face-swapper-pixel-boost 512x512 \
 --face-enhancer-model gfpgan_1.4 --face-enhancer-blend 80 \
 --execution-providers coreml --output-video-encoder h264_videotoolbox \
 --output-video-quality 95 --output-audio-encoder aac --log-level info"

PASS1="$OUT/pass1.mp4"

echo "=== PASS 1 (person A) $(date) ==="
# shellcheck disable=SC2086
python facefusion.py headless-run \
  -s "$SRC_A" -t "$TARGET" -o "$PASS1" \
  --processors face_swapper face_enhancer $SEL_A $TRIM $COMMON 2>&1 | tr '\r' '\n'

echo "=== PASS 2 (person B, target = pass 1 output) $(date) ==="
# No trim here: PASS1 is already trimmed.
# shellcheck disable=SC2086
python facefusion.py headless-run \
  -s "$SRC_B" -t "$PASS1" -o "$FINAL" \
  --processors face_swapper face_enhancer $SEL_B $COMMON 2>&1 | tr '\r' '\n'

echo "=== DONE $(date) ==="
ls -la "$FINAL"

# Verify — do not skip this, and do not ask a vision model instead:
#   ffmpeg -v error -ss <t> -i "$TARGET" -frames:v 1 -y orig.png
#   ffmpeg -v error -ss <t - trim_start/fps> -i "$FINAL" -frames:v 1 -y swapped.png
#   python scripts/verify_swap_regions.py orig.png swapped.png "PERSON_A=x,y,w,h" "PERSON_B=x,y,w,h"
