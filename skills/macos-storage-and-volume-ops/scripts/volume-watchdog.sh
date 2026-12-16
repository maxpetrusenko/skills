#!/bin/bash
# Keep a long write alive on a macOS volume that has wedged before (EINTR / hangs).
#
#   volume-watchdog.sh <volume-mount> <bsd-disk> <logfile> <writer-cmd...>
#
# Example:
#   volume-watchdog.sh /Volumes/4TB disk4s2 ~/dl/watchdog.log \
#     python3 -u dl2.py --manifest manifest.jsonl --out /Volumes/4TB/library
#
# Every CHECK_EVERY seconds it probes the volume with a bounded `ls`. On two
# consecutive failures it stops the writer, runs `diskutil verifyVolume` (which
# unmounts + fsck + usually remounts), mounts it if fsck left it unmounted, then
# relaunches the writer. THE WRITER MUST BE RESUMABLE or every repair restarts it
# from scratch. If the volume still will not answer after MAX_REPAIR_ROUNDS repair
# attempts it stops and names the physical action, instead of looping forever on a
# device-level wedge that no userland step can reset.
#
# WRITER_PATTERN overrides how the writer is matched for the kill; by default it is
# derived from the first *.py / *.sh argument, which is correct for the usual case.
set -u

VOL="${1:?volume mount path}"; DISK="${2:?bsd disk id}"; LOG="${3:?log file}"; shift 3
CHECK_EVERY="${CHECK_EVERY:-180}"
PROBE_TIMEOUT="${PROBE_TIMEOUT:-30}"
REPAIR_TIMEOUT="${REPAIR_TIMEOUT:-900}"
MAX_REPAIR_ROUNDS="${MAX_REPAIR_ROUNDS:-2}"
rounds=0

PATTERN="${WRITER_PATTERN:-}"
if [ -z "$PATTERN" ]; then
  for a in "$@"; do
    case "$a" in *.py|*.sh) PATTERN="$(basename "$a")"; break;; esac
  done
fi
# bracket the first char so pkill does not match this ssh command line itself
KILLPAT="[${PATTERN:0:1}]${PATTERN:1}"

probe() { perl -e "alarm $PROBE_TIMEOUT; exec @ARGV" ls "$VOL" >/dev/null 2>&1; }
say()   { echo "$(date '+%F %T') $*" >> "$LOG"; }
start_writer() { nohup "$@" >> "$LOG" 2>&1 & say "writer started pid $!"; }

say "watchdog started (volume=$VOL disk=$DISK pattern=$KILLPAT pid $$)"
start_writer "$@"

while true; do
  sleep "$CHECK_EVERY"
  probe && continue
  sleep 10
  probe && continue
  say "volume not answering - stopping writer ($KILLPAT)"
  pkill -f "$KILLPAT" 2>/dev/null
  sleep 5
  perl -e "alarm $REPAIR_TIMEOUT; exec @ARGV" diskutil verifyVolume "$VOL" >> "$LOG" 2>&1
  if ! df -h "$VOL" >/dev/null 2>&1; then
    say "volume unmounted after verify - remounting $DISK"
    diskutil mount "$DISK" >> "$LOG" 2>&1
  fi
  sleep 5
  if probe; then
    say "volume healthy - resuming"
    start_writer "$@"
  else
    rounds=$((rounds + 1))
    say "repair round $rounds/$MAX_REPAIR_ROUNDS: volume still not answering (verify cannot help a device that is not completing I/O)"
    if [ "$rounds" -ge "$MAX_REPAIR_ROUNDS" ]; then
      say "ALERT: $VOL is not completing real I/O after $rounds repair rounds. A device-level wedge cannot be reset from userland - it needs a physical unplug/replug of the enclosure, or a reboot to re-enumerate the port. Stopping; the writer is NOT restarted."
      exit 1
    fi
  fi
done
