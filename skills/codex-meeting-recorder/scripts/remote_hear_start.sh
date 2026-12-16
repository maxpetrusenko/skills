#!/bin/bash
# Start rolling two-sided capture on a remote Mac. Must be launched from the GUI
# user's Terminal (Apple Events hop), not from plain ssh.
#
#   q_*.wav  = far side: ScreenCaptureKit system-audio tap. App-agnostic — any
#              browser call, Meet, Zoom, web app; no UI driving, no mute risk.
#   m_*.wav  = near side: your own voice from the default input (AirPods or USB).
#              Optional: set MIC=0 for far-side only.
#
# Usage: edit the variables, copy to the target as /tmp/hear_start.sh, then:
#   ssh admin@TARGET 'ssh -o BatchMode=yes guiuser@127.0.0.1 \
#     "osascript -e 'tell application \"Terminal\" to do script \"/tmp/hear_start.sh\"'"'
#
# Note on audio quality: capturing the AirPods mic forces HFP (call mode) and
# degrades output. If a browser call already uses that mic, HFP is already on and
# nothing is lost; otherwise prefer a wired/USB mic or the iPhone continuity mic.
set -u
RECORDER=/Users/CHANGE_ME/bin/systemhear   # compiled ScreenCaptureKit helper
FFMPEG=/Users/CHANGE_ME/bin/ffmpeg         # static ffmpeg (osxexperts arm zip)
DIR=/tmp/hear
CHUNK=${CHUNK:-8}                          # seconds per segment; 8 keeps latency ~13-15s
MIC=${MIC:-1}                              # 1 = also capture your own voice
MIC_DEV=${MIC_DEV:-:0}                     # avfoundation default input index

mkdir -p "$DIR/incoming"
pkill -f "systemhear stream-pcm" 2>/dev/null
pkill -f "hear_mic_" 2>/dev/null
sleep 1
rm -f "$DIR/incoming"/*.wav

# far side: system audio (what the Mac plays, i.e. the other person)
nohup bash -c "$RECORDER stream-pcm --no-microphone 2>$DIR/stream.err \
  | $FFMPEG -hide_banner -loglevel error -f s16le -ar 24000 -ac 1 -i - \
    -ac 1 -ar 16000 -f segment -segment_time $CHUNK -reset_timestamps 1 \
    -strftime 1 $DIR/incoming/q_%Y%m%d_%H%M%S.wav" >/dev/null 2>&1 &

# near side: your own mic (separate track so the transcript can label speakers;
# ScreenCaptureKit's mic output is silent on this target, avfoundation is not)
if [ "$MIC" = "1" ]; then
  nohup bash -c "exec -a hear_mic_ffmpeg $FFMPEG -hide_banner -loglevel error \
    -f avfoundation -i '$MIC_DEV' -ac 1 -ar 16000 -f segment -segment_time $CHUNK \
    -reset_timestamps 1 -strftime 1 $DIR/incoming/m_%Y%m%d_%H%M%S.wav \
    2>$DIR/mic.err" >/dev/null 2>&1 &
fi

# prune old chunks so the target disk never fills
nohup bash -c "while true; do find $DIR/incoming -name '*.wav' -mmin +3 -delete 2>/dev/null; sleep 60; done" >/dev/null 2>&1 &

echo "started chunk=${CHUNK}s mic=${MIC}"
