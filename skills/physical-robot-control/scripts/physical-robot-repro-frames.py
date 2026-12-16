#!/usr/bin/env python3
"""Out-of-bounds raw-angle probe for the reviewed physical routines.

Run as the worker user via `setpriv` so the calibration file ownership
checks pass. Walks every frame of every reviewed routine and flags any
frame whose raw angle (after applying calibration offset + direction)
exceeds `[-90, +90]`. Use this BEFORE the first live motion to discover
calibration-vs-pose mismatches without putting current through servos.

Usage (on the robot, as the worker account):
    sudo setpriv --reuid=<worker-uid> --regid=<worker-gid> --init-groups \\
        /usr/bin/python3 physical-robot-repro-frames.py

If channels appear out of bounds:
- Backup the calibration file: `cp /etc/robolucas/picrawler.config{,.bak}`
- Zero the offending channel: `sed -i 's/-4.3/0.0/' /etc/robolucas/picrawler.config`
- Re-run the probe; expect `total out-of-bounds: 0`
- For the proper fix, run SunFounder's interactive calibration:
  /home/maxpetrusenko/picrawler/examples/0_calibration.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/opt/robolucas-control/physical/current")

from hardware.physical_adapter import (
    JOINT_DIRECTIONS,
    _load_calibration,
    validate_calibration_offsets,
)
from hardware.reviewed_picrawler_routines import reviewed_routines


def main() -> int:
    try:
        raw_offsets = _load_calibration(Path("/etc/robolucas/picrawler.config"))
    except (OSError, ValueError, AssertionError) as load_error:
        print(f"could not load calibration: {load_error}", file=sys.stderr)
        return 1
    try:
        offsets = validate_calibration_offsets(tuple(raw_offsets))
    except (TypeError, ValueError) as validate_error:
        print(f"invalid calibration: {validate_error}", file=sys.stderr)
        return 1

    print(f"offsets: {tuple(round(o, 2) for o in offsets)}")
    bad = 0
    for action, routine in reviewed_routines().items():
        for frame_index, frame in enumerate(routine.frames):
            for channel, (direction, value, offset) in enumerate(
                zip(JOINT_DIRECTIONS, frame.values, offsets)
            ):
                raw = direction * (value + offset)
                if not -90.0 <= raw <= 90.0:
                    print(
                        f"OUT_OF_BOUNDS action={action} frame={frame_index} "
                        f"ch={channel} logical={value:.2f} offset={offset:.2f} "
                        f"dir={direction} raw={raw:.2f}"
                    )
                    bad += 1
    print(f"total out-of-bounds: {bad}")
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
