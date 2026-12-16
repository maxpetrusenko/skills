#!/usr/bin/env python3
"""Repro the physical sink factory as the worker user to surface SourcePinError.

The live worker only logs the exception CLASS name (e.g. "SourcePinError").
This script runs the exact factory as the worker user so the real error
message / code appears. Run on the Pi:

    sudo setpriv --reuid=995 --regid=985 --init-groups sh -c \
      'cd /run/robolucas-physical && python3 /tmp/repro_sink.py'

Notes:
- setpriv (not `sudo -u`) is required so the process has the systemd unit's
  Group=robolucas-control, matching the real worker.
- pinned-src MUST be inserted at sys.path[0] (mirrors
  physical_worker.build_enabled_protocol); otherwise the import grabs the
  system-installed robot_hat and you get a misleading
  "loaded module path changed" error.
- Constructing the sink constructs Picrawler(), which resets the HAT MCU and
  sweeps servos ~1.8 s. Expect brief motion.
"""
import importlib
import os
import sys
from pathlib import Path

sys.path.insert(0, "/opt/robolucas-control/physical/current")

from hardware.physical_adapter import PICRAWLER_SOURCE_SHA256, make_picrawler_sink_factory

source_root = Path("/opt/robolucas-control/physical/current/pinned-src")
# Mirror physical_worker.build_enabled_protocol: pinned-src must be first.
if str(source_root) not in sys.path:
    sys.path.insert(0, str(source_root))

paths = {}
for name in PICRAWLER_SOURCE_SHA256:
    if name == "picrawler.py":
        relative = "picrawler/picrawler.py"
    elif name in {"robot.py", "servo.py", "pwm.py", "utils.py"}:
        relative = f"robot_hat/{name}"
    else:
        relative = name
    paths[name] = source_root / relative

calibration_path = Path("/etc/robolucas/picrawler.config")
print("euid:", os.geteuid())
print("calibration exists:", calibration_path.exists())
try:
    st = calibration_path.stat()
    print("calibration uid/gid/mode:", st.st_uid, st.st_gid, oct(st.st_mode & 0o777))
except OSError as exc:
    print("calibration stat failed:", exc)

factory = make_picrawler_sink_factory(
    source_paths=paths,
    calibration_path=calibration_path,
    importer=importlib.import_module,
)
print("factory built, constructing sink...")
sink = factory()
print("SINK OK:", type(sink).__name__)
