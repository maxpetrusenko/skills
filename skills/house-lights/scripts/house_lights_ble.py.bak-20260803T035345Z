#!/usr/bin/env python3
"""Control this user's known BLE house lights.

Usage:
  uvx --with bleak python house_lights_ble.py scan
  uvx --with bleak python house_lights_ble.py tall-round-corner-lamp purple
  uvx --with bleak python house_lights_ble.py tall-round-corner-lamp off
  uvx --with bleak python house_lights_ble.py kitchen-sink-light off
"""
import argparse
import asyncio
import re
import sys
from typing import Iterable

from bleak import BleakClient, BleakScanner

MELK_WRITE_UUID = "0000fff3-0000-1000-8000-00805f9b34fb"
GOVEE_WRITE_UUID = "00002b11-0000-1000-8000-00805f9b34fb"

ALIASES = {
    "kitchen-sink-light": {
        "protocol": "govee",
        "names": ["TY"],
        "addresses": ["CD0B933A-17B6-F3C3-B221-C92423C2C0CD"],
        "write_uuid": GOVEE_WRITE_UUID,
        "apply_all": False,
    },
    "tall-round-corner-lamp": {
        "protocol": "melk",
        "names": ["MELK-OA10WCT"],
        "write_uuid": MELK_WRITE_UUID,
        "apply_all": True,
    },
    "unnamed-melk-2073": {
        "protocol": "melk",
        "names": ["MELK-OA10WCT"],
        "addresses": ["2073D906-F9DB-2980-0360-A47CA71527A5"],
        "write_uuid": MELK_WRITE_UUID,
        "apply_all": False,
    },
    "unnamed-melk-9f5e": {
        "protocol": "melk",
        "names": ["MELK-OA10WCT"],
        "addresses": ["9F5E3530-2D32-D6B5-710C-DFDCF8D064A0"],
        "write_uuid": MELK_WRITE_UUID,
        "apply_all": False,
    },
    "govee-h617c-0d38": {
        "protocol": "govee",
        "names": ["Govee_H617C_0D38"],
        "write_uuid": GOVEE_WRITE_UUID,
        "apply_all": False,
    },
}

COLORS = {
    "purple": (160, 0, 255),
    "white": (255, 255, 255),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
}


def clean_name(name: str | None) -> str:
    return (name or "").strip()


def melk_power(on: bool) -> bytes:
    return bytes([0x7E, 0x00, 0x04, 0x01 if on else 0x00, 0x00, 0x00, 0x00, 0x00, 0xEF])


def melk_color(r: int, g: int, b: int) -> bytes:
    return bytes([0x7E, 0x00, 0x05, 0x03, r & 0xFF, g & 0xFF, b & 0xFF, 0x00, 0xEF])


def govee_packet(cmd: int, subcmd: int, value: int, extra: Iterable[int] = ()) -> bytes:
    data = bytearray([cmd & 0xFF, subcmd & 0xFF, value & 0xFF])
    data.extend(x & 0xFF for x in extra)
    while len(data) < 19:
        data.append(0)
    chk = 0
    for byte in data:
        chk ^= byte
    data.append(chk)
    return bytes(data[:20])


def govee_power(on: bool) -> bytes:
    return govee_packet(0x33, 0x01, 0x01 if on else 0x00)


def govee_color(r: int, g: int, b: int) -> bytes:
    # Common Govee BLE color packet: command 0x33, color mode 0x05, RGB selector 0x02, RGB payload.
    return govee_packet(0x33, 0x05, 0x02, [r, g, b])


async def scan(timeout: float):
    found = await BleakScanner.discover(timeout=timeout, return_adv=True)
    rows = []
    for addr, (dev, adv) in found.items():
        name = clean_name(dev.name or adv.local_name)
        if name:
            rows.append((adv.rssi, addr, name, ",".join(adv.service_uuids[:4])))
    for rssi, addr, name, uuids in sorted(rows, reverse=True):
        print(f"{rssi:4}  {addr}  {name!r}  {uuids}")
    return found


async def matching_devices(alias: str, timeout: float):
    spec = ALIASES[alias]
    names = {n.lower() for n in spec.get("names", [])}
    addresses = {a.upper() for a in spec.get("addresses", [])}
    devices = await BleakScanner.discover(timeout=timeout)
    matches = []
    for device in devices:
        name_match = clean_name(device.name).lower() in names if names else False
        address_match = device.address.upper() in addresses if addresses else False
        if address_match or (not addresses and name_match):
            matches.append(device)
    if not spec.get("apply_all") and matches:
        matches = matches[:1]
    return matches


async def write_packets(device, write_uuid: str, packets: list[bytes]):
    async with BleakClient(device, timeout=10) as client:
        chars = {c.uuid.lower() for s in client.services for c in s.characteristics}
        if write_uuid.lower() not in chars:
            raise RuntimeError(f"write characteristic {write_uuid} not present on {device.name} {device.address}")
        for pkt in packets:
            await client.write_gatt_char(write_uuid, pkt, response=False)
            await asyncio.sleep(0.08)


def parse_color_action(action: str) -> tuple[int, int, int] | None:
    if action in COLORS:
        return COLORS[action]
    match = re.fullmatch(r"(?:hex:)?#?([0-9a-fA-F]{6})", action or "")
    if not match:
        return None
    raw = match.group(1)
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


async def command(alias: str, action: str, timeout: float):
    spec = ALIASES[alias]
    parsed_color = parse_color_action(action)
    if parsed_color:
        r, g, b = parsed_color
        if spec["protocol"] == "melk":
            packets = [melk_power(True), melk_color(r, g, b)]
        elif spec["protocol"] == "govee":
            packets = [govee_power(True), govee_color(r, g, b)]
        else:
            raise ValueError(f"Unknown protocol {spec['protocol']}")
    elif action in {"on", "off"}:
        on = action == "on"
        packets = [melk_power(on)] if spec["protocol"] == "melk" else [govee_power(on)]
    else:
        raise ValueError(f"Unknown action {action}; use on/off/" + "/".join(COLORS) + "/#rrggbb")

    devices = await matching_devices(alias, timeout)
    if not devices:
        raise SystemExit(f"No BLE devices found for alias {alias}. Try scan or move closer.")

    print(f"{alias}: matched {len(devices)} device(s): " + ", ".join(f"{clean_name(d.name)} {d.address}" for d in devices))
    for dev in devices:
        await write_packets(dev, spec["write_uuid"], packets)
        print(f"{alias}: sent {action} to {clean_name(dev.name)} {dev.address}")


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("alias", nargs="?", choices=["scan", *ALIASES.keys()])
    parser.add_argument("action", nargs="?", default="scan")
    parser.add_argument("--timeout", type=float, default=10)
    args = parser.parse_args()

    if not args.alias or args.alias == "scan":
        await scan(args.timeout)
        return
    await command(args.alias, args.action, args.timeout)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(130)
