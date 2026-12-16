#!/usr/bin/env python3
"""Answer "is this model version actually callable?" for a generation vendor.

Point it at an OpenAPI document (URL or saved JSON) plus a regex for the model family and it prints:
  * every path that matches the regex
  * the version-like tokens present in the document (v1, 2.0, 2_5 ...)
  * for each matching operation, the duration / resolution / aspect-ratio enums or maxima
so a route can be verified before a rate is quoted or a paid test is planned.

Usage:
  python3 provider_model_probe.py https://docs.<vendor>.com/docs/openapi.json seedance
  python3 provider_model_probe.py /tmp/spec.json 'bytedance|seedance'
  python3 provider_model_probe.py https://api.<vendor>.com/v3/openapi.json --list-paths

Stdlib only. Read-only: it never submits a generation.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request


def load(source: str) -> dict:
    if source.startswith("http"):
        req = urllib.request.Request(source, headers={"User-Agent": "model-probe/1"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    with open(source) as fh:
        return json.load(fh)


def walk_fields(schema: dict, depth: int = 0) -> list[str]:
    """Collect names of interest from a request schema, one level of $ref deep."""
    found = []
    if not isinstance(schema, dict) or depth > 3:
        return found
    for key, val in (schema.get("properties") or {}).items():
        if key in ("duration", "duration_ms", "resolution", "aspect_ratio", "ratio",
                   "generate_audio", "seed", "image", "image_url", "reference_images",
                   "last_frame", "return_last_frame", "content"):
            bits = []
            if isinstance(val, dict):
                for field in ("enum", "maximum", "minimum", "default", "type"):
                    if field in val:
                        bits.append(f"{field}={val[field]}")
            found.append(f"{key}({'; '.join(bits) if bits else 'no-constraint'})")
        if isinstance(val, dict):
            found += walk_fields(val, depth + 1)
    for key in ("allOf", "oneOf", "anyOf"):
        for sub in schema.get(key) or []:
            found += walk_fields(sub, depth + 1)
    return found


VERSION = re.compile(r"\bv?\d+[._]\d+(?:[._]\d+)?\b")


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    source = sys.argv[1]
    pattern = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
    spec = load(source)
    paths = spec.get("paths") or {}
    print(f"document: {source}")
    print(f"paths: {len(paths)}, version: {spec.get('openapi') or spec.get('swagger')}")

    versions = sorted(set(m.group(0) for m in VERSION.finditer(json.dumps(paths))))
    print(f"version-like tokens in paths: {', '.join(versions[:40]) or 'none'}")
    if not pattern:
        for path in sorted(paths)[:200]:
            print("  ", path)
        return

    rx = re.compile(pattern, re.I)
    hits = sorted(p for p in paths if rx.search(p))
    print(f"matches for /{pattern}/i: {len(hits)}")
    for path in hits:
        print("  ", path)
        for method, op in (paths[path] or {}).items():
            if method.lower() not in ("post", "put", "patch"):
                continue
            print(f"      {method.upper()}: {(op.get('summary') or '').strip()[:90]}")
            body = (((op.get("requestBody") or {}).get("content") or {})
                    .get("application/json") or {}).get("schema") or {}
            fields = walk_fields(body)
            if fields:
                print("        fields:", ", ".join(sorted(set(fields))))
    if not hits:
        print("  none - the version advertised elsewhere is not exposed by this API surface.")


if __name__ == "__main__":
    main()
