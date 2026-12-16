#!/bin/bash
# Verified FaceFusion run on maxiclaw (M4) with a disk guard.
#
#   usage: mini_facefusion_run.sh <start_frame> <end_frame> <out_name>
#
# start/end are SOURCE frame numbers at the target fps (25 fps -> t=505s = 12625).
# Expects ~/faceswap/work/source_face.jpg and ~/faceswap/work/target.mp4 to exist.
#
# Launch detached, and create the log dir in the SAME command before the redirect --
# the shell evaluates the redirect before this script can mkdir, so a missing directory
# means the job silently never starts:
#
#   ssh mini 'mkdir -p ~/faceswap/logs; cd ~ && \
#     nohup bash ~/mini_facefusion_run.sh 12625 13375 clip1 > ~/faceswap/logs/wrap.log 2>&1 &'
#
# Watch progress from the encoder temp file. Do NOT pipe the process through tail --
# tail buffers to EOF and hides every progress line:
#
#   ssh mini 'stat -f %z /private/var/folders/*/T/facefusion/target/temp.mp4'

set -u
export PATH=/opt/homebrew/bin:$PATH   # FaceFusion exits if ffmpeg is not on PATH

FF_DIR="$HOME/faceswap/facefusion"
WORK="$HOME/faceswap/work"
START=${1:?start frame}
END=${2:?end frame}
NAME=${3:?output name}
FLOOR_GIB=${FLOOR_GIB:-1.5}

cd "$FF_DIR" || exit 1
# shellcheck disable=SC1091
source .venv/bin/activate
mkdir -p "$HOME/faceswap/out" "$HOME/faceswap/logs"
LOG="$HOME/faceswap/logs/$NAME.log"
OUT="$HOME/faceswap/out/$NAME.mp4"

# statvfs, not df: df lags and reports cached values on a busy volume.
free_gib() {
  python3 -c "import os;s=os.statvfs('/System/Volumes/Data');print(round(s.f_bavail*s.f_frsize/1024**3,3))"
}

# -u keeps tqdm progress lines live in the log instead of block-buffered.
python -u facefusion.py headless-run \
  -s "$WORK/source_face.jpg" \
  -t "$WORK/target.mp4" \
  -o "$OUT" \
  --processors face_swapper face_enhancer \
  --face-detector-model yunet \
  --face-detector-score 0.5 \
  --face-selector-mode one \
  --face-selector-order large-small \
  --face-tracker-score 0.2 \
  --face-swapper-model inswapper_128_fp16 \
  --face-swapper-pixel-boost 512x512 \
  --face-enhancer-model gfpgan_1.4 \
  --face-enhancer-blend 80 \
  --execution-providers coreml \
  --output-video-encoder h264_videotoolbox \
  --output-video-quality 95 \
  --output-audio-encoder aac \
  --trim-frame-start "$START" \
  --trim-frame-end "$END" \
  --log-level info > "$LOG" 2>&1 &
RUNPID=$!

echo "job=$NAME pid=$RUNPID frames=$START-$END log=$LOG"

while kill -0 "$RUNPID" 2>/dev/null; do
  FREE=$(free_gib)
  if python3 -c "import sys;sys.exit(0 if float('$FREE') < $FLOOR_GIB else 1)"; then
    echo "DISK_GUARD_TRIPPED free=${FREE}GiB < ${FLOOR_GIB}GiB -- killing $RUNPID"
    pkill -f "facefusion.py"
    break
  fi
  sleep 15
done

wait "$RUNPID" 2>/dev/null
RC=$?
echo "exit=$RC"
ls -l "$OUT" 2>/dev/null || echo "NO_OUTPUT"
echo "free now: $(free_gib)GiB"
