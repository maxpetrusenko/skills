#!/usr/bin/env python3
"""Physical robot control, one-shot ack -> arm -> execute.

Run as root on the robot. Chains the three protocol steps in one process
so the short-lived ACK TTL window cannot expire between human-typed
commands. Drops to the control UID for the execute step (root cannot
execute on the control lane).

Usage:
    sudo python3 physical-robot-control-now.py stand
    sudo python3 physical-robot-control-now.py forward
    sudo python3 physical-robot-control-now.py turn_left
    sudo python3 physical-robot-control-now.py turn_right
    sudo python3 physical-robot-control-now.py sit

Environment overrides:
    ROBOLUCAS_ARM_SOCKET          (default: /run/robolucas-physical/physical-arm.sock)
    ROBOLUCAS_CONTROL_SOCKET      (default: /run/robolucas-physical/control.sock)
    ROBOLUCAS_CONTROL_UID         (default: 999)
    ROBOLUCAS_SUPPORTED_CHASSIS   (default: sunfounder-picrawler-robot-hat-v4)
    ROBOLUCAS_INDEPENDENT_CUTOFF  (default: robot-hat-battery-cutoff)
    ROBOLUCAS_TTL_MS              (default: 5000)
    ROBOLUCAS_SPEED               (default: 5)

Safety notes (from the reviewed physical contract):
- First motion per worker lifetime MUST be `stand`. forward/turn/sit
  require a completed stand.
- Speed is fixed at 5 (matches the protocol's CONTROL_SPEED).
- After a fault, restart the worker before the next command:
      sudo systemctl restart <worker>
- Keep the physical power cutoff switch reachable. This script sends
  stop on failure, but physical stop is not observed by the worker.
"""

from __future__ import annotations

import grp
import json
import os
import socket
import sys


ARM_SOCKET = os.environ.get(
    "ROBOLUCAS_ARM_SOCKET", "/run/robolucas-physical/physical-arm.sock"
)
CONTROL_SOCKET = os.environ.get(
    "ROBOLUCAS_CONTROL_SOCKET", "/run/robolucas-physical/control.sock"
)
SUPPORTED_CHASSIS = os.environ.get(
    "ROBOLUCAS_SUPPORTED_CHASSIS", "sunfounder-picrawler-robot-hat-v4"
)
INDEPENDENT_CUTOFF = os.environ.get(
    "ROBOLUCAS_INDEPENDENT_CUTOFF", "robot-hat-battery-cutoff"
)
TTL_MS = int(os.environ.get("ROBOLUCAS_TTL_MS", "5000"))
SPEED = int(os.environ.get("ROBOLUCAS_SPEED", "5"))
CONTROL_UID = int(os.environ.get("ROBOLUCAS_CONTROL_UID", "999"))
ACTIONS = ("stand", "forward", "sit", "turn_left", "turn_right")


def _request(socket_path: str, payload: dict[str, object]) -> dict[str, object]:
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


def _drop_privileges(control_uid: int) -> None:
    """Drop on the control lane. Root cannot execute there.

    The group GID must be the real `robolucas-control` GID so the
    0660 socket permits the connection. Use grp.getgrnam(), not a
    hardcoded number — the UID and GID usually differ.
    """
    if os.geteuid() != 0 or control_uid == 0:
        return
    try:
        control_gid = grp.getgrnam("robolucas-control").gr_gid
    except KeyError:
        control_gid = control_uid
    os.setgid(control_gid)
    os.setuid(control_uid)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    action = args[0] if args else "stand"
    if action not in ACTIONS:
        print(f"action must be one of {ACTIONS}", file=sys.stderr)
        return 2

    ack = _request(ARM_SOCKET, {
        "op": "ack",
        "supported_chassis": SUPPORTED_CHASSIS,
        "independent_power_cutoff": INDEPENDENT_CUTOFF,
        "ttl_ms": TTL_MS,
    })
    print("ack:", json.dumps(ack, sort_keys=True))
    if ack.get("status") != "ok":
        print("FAILED at ack", file=sys.stderr)
        return 1

    arm = _request(ARM_SOCKET, {"op": "arm", "action": action, "ttl_ms": TTL_MS})
    print("arm:", json.dumps(
        {k: v for k, v in arm.items() if k != "result"}, sort_keys=True
    ))
    if arm.get("status") != "ok":
        print("FAILED at arm:", arm.get("code"), file=sys.stderr)
        return 1
    arm_result = arm.get("result")
    if not isinstance(arm_result, dict):
        print("arm returned malformed result", file=sys.stderr)
        return 1
    capability = arm_result["capability"]

    _drop_privileges(CONTROL_UID)

    execute = _request(CONTROL_SOCKET, {
        "op": "execute",
        "action": action,
        "capability": capability,
        "speed": SPEED,
        "steps": 1 if action == "forward" else 0,
        "deadline_ms": TTL_MS,
    })
    print("execute:", json.dumps(execute, sort_keys=True))
    if execute.get("status") != "ok":
        print("FAILED at execute:", execute.get("code"), file=sys.stderr)
        try:
            print("stop:", json.dumps(
                _request(CONTROL_SOCKET, {"op": "stop"}), sort_keys=True
            ))
        except (OSError, RuntimeError) as stop_error:
            print(f"stop failed: {stop_error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
