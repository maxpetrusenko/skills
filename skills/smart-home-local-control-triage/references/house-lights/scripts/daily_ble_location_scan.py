#!/usr/bin/env python3
"""Daily BLE presence/RSSI scan for the house-light dashboard.

This is deliberately read-only. It does not connect or write to any device.
It records which known BLE items are visible from this Mac and the current RSSI.
RSSI from one fixed Mac is a weak near/far signal, not real indoor positioning.
"""
from __future__ import annotations

import argparse
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any

from bleak import BleakScanner

DEFAULT_OUTPUT = Path('/Users/maxsmacmini/.openclaw/workspace/light-dashboard/data/ble-location-history.json')

KNOWN = {
    'kitchen-sink-light': {
        'label': 'Kitchen sink light',
        'names': ['TY'],
        'addresses': ['CD0B933A-17B6-F3C3-B221-C92423C2C0CD'],
        'room': 'Kitchen',
    },
    'unnamed-melk-2073': {
        'label': 'Unnamed MELK light 2073',
        'names': ['MELK-OA10WCT'],
        'addresses': ['2073D906-F9DB-2980-0360-A47CA71527A5'],
        'room': 'Living room',
    },
    'unnamed-melk-9f5e': {
        'label': 'Unnamed MELK light 9F5E',
        'names': ['MELK-OA10WCT'],
        'addresses': ['9F5E3530-2D32-D6B5-710C-DFDCF8D064A0'],
        'room': 'Living room',
    },
    'govee-h617c-0d38': {
        'label': 'Govee H617C 0D38',
        'names': ['Govee_H617C_0D38'],
        'addresses': [],
        'room': 'Outdoor',
    },
    'tuya-a553': {
        'label': 'Unnamed Tuya BLE A553',
        'names': ['tuya'],
        'addresses': ['A553D484-044A-FE6A-0C49-912C1117D404'],
        'room': 'Unplaced BLE / entry',
    },
    'ssl-a84d7d': {
        'label': 'Unnamed SSL A84D7D',
        'names': ['SSL-A84D7D'],
        'addresses': ['7DD39EDB-9E1E-39E7-D087-696678645396'],
        'room': 'Unplaced BLE / entry',
    },
    'se1c037daf86cb641c': {
        'label': 'Arber&Nina / formerly Se1c037...',
        'names': [],
        'addresses': ['7776158F-A300-7CA1-B018-F3F31D3EA39B'],
        'room': 'Unplaced BLE / entry',
    },
    'u-bolt-dfe2': {
        'label': 'U-Bolt house lock',
        'names': ['U-Bolt'],
        'addresses': ['DFE2CD4C-72C4-0E3F-7E3F-662F7ED9C2A5'],
        'room': 'Entry / security',
    },
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def clean_name(value: str | None) -> str:
    return (value or '').strip()


def load_history(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {'latest': None, 'entries': []}
    try:
        parsed = json.loads(path.read_text())
        if isinstance(parsed, list):
            return {'latest': parsed[-1] if parsed else None, 'entries': parsed[-30:]}
        return {'latest': parsed.get('latest'), 'entries': list(parsed.get('entries') or [])[-30:]}
    except Exception as exc:
        return {'latest': None, 'entries': [], 'readError': str(exc)}


def matches(alias_spec: dict[str, Any], address: str, name: str) -> bool:
    addresses = {a.upper() for a in alias_spec.get('addresses') or []}
    names = {n.lower() for n in alias_spec.get('names') or []}
    if address.upper() in addresses:
        return True
    if names and name.lower() in names:
        return True
    return False


async def scan(timeout: float) -> dict[str, Any]:
    started = now_iso()
    found = await BleakScanner.discover(timeout=timeout, return_adv=True)
    finished = now_iso()

    visible: dict[str, Any] = {}
    all_named: list[dict[str, Any]] = []
    for address, (device, adv) in found.items():
        name = clean_name(device.name or adv.local_name)
        rssi = getattr(adv, 'rssi', None)
        if name:
            all_named.append({
                'address': address,
                'name': name,
                'rssi': rssi,
                'services': list((adv.service_uuids or [])[:6]),
            })
        for alias, spec in KNOWN.items():
            if matches(spec, address, name):
                entry = visible.setdefault(alias, {
                    'label': spec['label'],
                    'room': spec['room'],
                    'matches': [],
                    'rssiSamples': [],
                })
                entry['matches'].append({
                    'address': address,
                    'name': name,
                    'rssi': rssi,
                    'services': list((adv.service_uuids or [])[:6]),
                })
                if isinstance(rssi, int | float):
                    entry['rssiSamples'].append(rssi)

    for entry in visible.values():
        samples = entry.get('rssiSamples') or []
        entry['rssiAvg'] = round(mean(samples), 1) if samples else None
        entry['seen'] = bool(entry['matches'])

    missing = [alias for alias in KNOWN if alias not in visible]
    return {
        'startedAt': started,
        'finishedAt': finished,
        'timeoutSeconds': timeout,
        'knownCount': len(KNOWN),
        'visibleKnownCount': len(visible),
        'devices': visible,
        'missingKnown': missing,
        'allNamedBleCount': len(all_named),
        'allNamedBleSample': sorted(all_named, key=lambda x: (x.get('rssi') is None, -(x.get('rssi') or -999)))[:40],
        'note': 'Read-only BLE scan from one Mac. RSSI is presence/near-far evidence, not room-grade indoor positioning.',
    }


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--timeout', type=float, default=12)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--keep', type=int, default=30)
    args = parser.parse_args()

    result = await scan(args.timeout)
    history = load_history(args.output)
    entries = list(history.get('entries') or [])
    entries.append(result)
    entries = entries[-max(args.keep, 1):]
    payload = {'latest': result, 'entries': entries}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(args.output.suffix + '.tmp')
    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True))
    tmp.replace(args.output)
    print(json.dumps({
        'output': str(args.output),
        'visibleKnownCount': result['visibleKnownCount'],
        'knownCount': result['knownCount'],
        'missingKnown': result['missingKnown'],
        'finishedAt': result['finishedAt'],
    }, indent=2))


if __name__ == '__main__':
    asyncio.run(main())
