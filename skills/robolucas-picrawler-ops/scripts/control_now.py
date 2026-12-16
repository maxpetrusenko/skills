#!/usr/bin/env python3
"""RoboLucas one-shot physical control: ack -> arm -> execute (root, on the Pi).

Chains the three protocol steps in one process so the 5-second ACK/ARM TTL
windows cannot expire between human-typed commands. Run as root on robolucas:

    sudo python3 control_now.py stand
    sudo python3 control_now.py forward
    sudo python3 control_now.py turn_left
    sudo python3 control_now.py turn_right

Safety notes (from the reviewed physical contract):
- First motion per worker lifetime MUST be `stand` (forward/turn/sit require a
  completed stand).
- Speed is fixed at 5 and forward is exactly one step.
- After `forward` the executor requires a worker restart before any further
  motion (stand readiness resets). `sit` leaves the stand pose; prefer turns.
- If the worker reports a fault, restart it first:
      sudo systemctl restart robolucas-physical-worker
- Keep the Robot HAT power cutoff switch reachable. This script sends `stop`
  on failure, but physical stop is not observed by the worker.
"""

from __future__ import annotations

import grp
import json
import os
import socket
import sys

ARM_SOCKET = "/run/robolucas-physical/physical-arm.sock"
CONTROL_SOCKET = "/run/robolucas-physical/control.sock"
SUPPORTED_CHASSIS = "sunfounder-picrawler-robot-hat-v4"
INDEPENDENT_POWER_CUTOFF = "robot-hat-battery-cutoff"
TTL_MS = 5_000
ACTIONS = ("stand", "forward", "sit", "turn_left", "turn_right")


def request(socket_path: str, payload: dict[str, object]) -> dict[str, object]:
    encoded = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode() + b"\n"
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(12)
        connection.connect(socket_path)
        connection.sendall(encoded)
        response = bytearray()
        while len(response) <= 4096:
            chunk = connection.recv(4097 - len(response))
            if not chunk:
                break
            response.extend(chunk)
            if response.endswith(b"\n"):
                break
    if not response:
        raise RuntimeError("worker did not respond")
    parsed = json.loads(response)
    if not isinstance(parsed, dict):
        raise RuntimeError("worker returned an invalid response")
    return parsed


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    action = args[0] if args else "stand"
    if action not in ACTIONS:
        print(f"action must be one of {ACTIONS}", file=sys.stderr)
        return 2

    ack = request(ARM_SOCKET, {
        "op": "ack",
        "supported_chassis": SUPPORTED_CHASSIS,
        "independent_power_cutoff": INDEPENDENT_POWER_CUTOFF,
        "ttl_ms": TTL_MS,
    })
    print("ack:", json.dumps(ack, sort_keys=True))
    if ack.get("status") != "ok":
        print("FAILED at ack", file=sys.stderr)
        return 1

    arm = request(ARM_SOCKET, {"op": "arm", "action": action, "ttl_ms": TTL_MS})
    print("arm:", json.dumps({k: v for k, v in arm.items() if k != "result"}, sort_keys=True))
    if arm.get("status") != "ok":
        print("FAILED at arm:", arm.get("code"), file=sys.stderr)
        return 1
    arm_result = arm.get("result")
    if not isinstance(arm_result, dict):
        print("arm returned malformed result", file=sys.stderr)
        return 1
    capability = arm_result["capability"]

    # The control lane accepts only the configured control UID (root is not
    # allowed to execute). Drop privileges before the execute/stop steps:
    # setgid to the real robolucas-control group GID so the 0660 socket
    # permits the connection, then setuid to the control UID.
    control_uid = int(os.environ.get("ROBOLUCAS_CONTROL_UID", "999"))
    if os.geteuid() == 0 and control_uid != 0:
        try:
            control_gid = grp.getgrnam("robolucas-control").gr_gid
            os.setgid(control_gid)
            os.setuid(control_uid)
        except (KeyError, PermissionError) as exc:
            print("cannot drop to control UID:", exc, file=sys.stderr)
            return 1

    execute = request(CONTROL_SOCKET, {
        "op": "execute",
        "action": action,
        "capability": capability,
        "speed": 5,
        "steps": 1 if action == "forward" else 0,
        "deadline_ms": 5_000,
    })
    print("execute:", json.dumps(execute, sort_keys=True))
    if execute.get("status") != "ok":
        print("FAILED at execute:", execute.get("code"), file=sys.stderr)
        print("stop:", json.dumps(request(CONTROL_SOCKET, {"op": "stop"}), sort_keys=True))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
