#!/usr/bin/env python3
"""Safe Home Assistant bridge helper for Hermes house-device work.

This is intentionally conservative:
- reads HASS_URL/HOMEASSISTANT_URL and HASS_TOKEN/HOMEASSISTANT_TOKEN from env
- supports status/state listing without side effects
- supports service calls only when explicitly requested
- blocks high-risk lock/code/user actions unless --confirm-dangerous is supplied

Examples:
  python smart_home_bridge.py status
  python smart_home_bridge.py state climate.downstairs
  python smart_home_bridge.py call climate.set_temperature '{"entity_id":"climate.downstairs","temperature":72}'
  python smart_home_bridge.py call lock.unlock '{"entity_id":"lock.front_door"}' --confirm-dangerous
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DANGEROUS_SERVICES = {
    "lock.unlock",
    "lock.open",
    "zwave_js.set_lock_usercode",
    "zwave_js.clear_lock_usercode",
    "keymaster.add_code",
    "keymaster.disable_code",
    "keymaster.delete_code",
}


def env(name: str, *fallbacks: str) -> str | None:
    for key in (name, *fallbacks):
        value = os.getenv(key)
        if value:
            return value.rstrip("/") if key.endswith("URL") or key.endswith("_URL") else value
    return None


def ha_request(method: str, path: str, payload: dict | None = None) -> dict | list | str:
    base = env("HASS_URL", "HOMEASSISTANT_URL")
    token = env("HASS_TOKEN", "HOMEASSISTANT_TOKEN")
    if not base or not token:
        raise SystemExit("Missing HASS_URL/HOMEASSISTANT_URL or HASS_TOKEN/HOMEASSISTANT_TOKEN")

    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", "replace")
            if not body:
                return {"ok": True, "status": resp.status}
            try:
                return json.loads(body)
            except json.JSONDecodeError:
                return body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise SystemExit(f"Home Assistant HTTP {e.code}: {body}") from e


def parse_json_arg(text: str | None) -> dict:
    if not text:
        return {}
    try:
        value = json.loads(text)
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON payload: {e}") from e
    if not isinstance(value, dict):
        raise SystemExit("Payload must be a JSON object")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Conservative Home Assistant helper for Hermes house devices")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Check HA API reachability")

    p_state = sub.add_parser("state", help="Get one entity state, or all states if no entity_id")
    p_state.add_argument("entity_id", nargs="?")

    p_call = sub.add_parser("call", help="Call a Home Assistant service")
    p_call.add_argument("service", help="domain.service, e.g. climate.set_temperature")
    p_call.add_argument("payload", nargs="?", help="JSON object payload")
    p_call.add_argument("--confirm-dangerous", action="store_true", help="Required for unlock/passcode/user-code actions")

    args = parser.parse_args()

    if args.cmd == "status":
        print(json.dumps(ha_request("GET", "/api/"), indent=2))
        return 0

    if args.cmd == "state":
        path = "/api/states" if not args.entity_id else f"/api/states/{args.entity_id}"
        print(json.dumps(ha_request("GET", path), indent=2))
        return 0

    if args.cmd == "call":
        service = args.service.lower()
        if "." not in service:
            raise SystemExit("Service must be domain.service")
        if service in DANGEROUS_SERVICES and not args.confirm_dangerous:
            raise SystemExit(f"Refusing dangerous service {service} without --confirm-dangerous")
        domain, service_name = service.split(".", 1)
        payload = parse_json_arg(args.payload)
        result = ha_request("POST", f"/api/services/{domain}/{service_name}", payload)
        print(json.dumps(result, indent=2))
        return 0

    raise SystemExit("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())
