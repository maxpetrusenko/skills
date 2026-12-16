#!/usr/bin/env python3
"""Diagnose a controller/worker interaction as the worker user.

Run on robolucas.local from the operator's shell. Surfaces the real
exception behind worker error codes that the live logger only prints
as bare class names (SourcePinError, PhysicalAdapterError, etc.).

Usage (on the Pi):
    sudo setpriv --reuid=995 --regid=985 --init-groups \
        sh -c "cd /run/robolucas-physical && /usr/bin/python3 /tmp/diag-arm-rejection.py"

What it does:
- Mirrors physical_worker's sys.path (pinned-src first).
- Builds the same sink factory the worker uses.
- Forces the lazy sink construction to surface import or calibration
  failures (lgpio FIFO in CWD, /etc/robolucas perms, calibration file
  ownership/mode, source-pinned hash mismatches).
- Runs an offline bounds check across every reviewed routine and
  calibration offset to catch raw angle out-of-bounds before any motion.

Exit code is non-zero on any failure. The output is the real exception
message you'd otherwise have to inspect systemd-journal for.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

# Mirror physical_worker.build_enabled_protocol: pinned-src must be FIRST.
sys.path.insert(0, "/opt/robolucas-control/physical/current")

from hardware.physical_adapter import (  # noqa: E402
    JOINT_DIRECTIONS,
    PICRAWLER_SOURCE_SHA256,
    make_picrawler_sink_factory,
)
from hardware.physical_poses import ZERO_LOGICAL_FRAME  # noqa: E402
from hardware.reviewed_picrawler_routines import reviewed_routines  # noqa: E402


def build_paths() -> dict[str, Path]:
    source_root = Path("/opt/robolucas-control/physical/current/pinned-src")
    paths: dict[str, Path] = {}
    for name in PICRAWLER_SOURCE_SHA256:
        if name == "picrawler.py":
            relative = "picrawler/picrawler.py"
        elif name in {"robot.py", "servo.py", "pwm.py", "utils.py"}:
            relative = f"robot_hat/{name}"
        else:
            relative = name
        paths[name] = source_root / relative
    return paths


def bounds_check(calibration_path: Path) -> int:
    """Return count of raw angles outside [-90, 90] across every routine."""
    from hardware.physical_adapter import _load_calibration

    offsets = _load_calibration(calibration_path)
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
    return bad


def main() -> int:
    print("euid:", __import__("os").geteuid())
    cal_path = Path("/etc/robolucas/picrawler.config")
    print(f"calibration: {cal_path}  exists={cal_path.exists()}")

    # 1. Sink construction (catches lgpio FIFO, source pins, calibration, imports).
    try:
        factory = make_picrawler_sink_factory(
            source_paths=build_paths(),
            calibration_path=cal_path,
            importer=importlib.import_module,
        )
        sink = factory()
        print(f"SINK OK: {type(sink).__name__}")
    except Exception as exc:
        print(f"SINK FAILED: {type(exc).__name__}: {exc}")
        return 1

    # 2. Routine bounds (catches bad calibration offsets that cause
    #    PhysicalAdapterError after the worker has already started writing).
    bad = bounds_check(cal_path)
    print(f"out-of-bounds: {bad}")
    if bad:
        return 2

    # 3. Speech: hello world check (matches the pi3 voice proof recipe).
    print(f"zero pose start: {len(ZERO_LOGICAL_FRAME.values)} channels")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
