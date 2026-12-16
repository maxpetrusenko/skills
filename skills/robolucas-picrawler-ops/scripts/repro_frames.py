#!/usr/bin/env python3
"""Compute-only check: do calibration offsets push any routine frame out of raw bounds?

The sink writes raw = direction * (logical + offset) and rejects anything
outside +/-90 deg. A bad offset faults at runtime mid-routine
(PhysicalAdapterError, frames_written > 0). Run this AFTER ANY calibration
change, before trying motion. Pure math — no hardware import, no motion.

Run on the Pi (needs read access to the calibration file):

    sudo setpriv --reuid=995 --regid=985 --init-groups sh -c \
      'cd /run/robolucas-physical && python3 /tmp/repro_frames.py'
"""
import sys
from pathlib import Path

sys.path.insert(0, "/opt/robolucas-control/physical/current")

from hardware.physical_adapter import _load_calibration
from hardware.physical_poses import JOINT_DIRECTIONS
from hardware.reviewed_picrawler_routines import reviewed_routines

offsets = _load_calibration(Path("/etc/robolucas/picrawler.config"))
print("offsets:", offsets)

bad = 0
for action, routine in reviewed_routines().items():
    for index, frame in enumerate(routine.frames):
        for channel, (direction, value, offset) in enumerate(
            zip(JOINT_DIRECTIONS, frame.values, offsets)
        ):
            raw = direction * (value + offset)
            if not -90.0 <= raw <= 90.0:
                print(
                    f"OUT_OF_BOUNDS action={action} frame={index} ch={channel} "
                    f"logical={value:.2f} offset={offset:.2f} dir={direction} raw={raw:.2f}"
                )
                bad += 1
print("total out-of-bounds:", bad)
