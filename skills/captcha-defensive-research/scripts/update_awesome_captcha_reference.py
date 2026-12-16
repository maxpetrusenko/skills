#!/usr/bin/env python3
"""Refresh the safe awesome-captcha reference index.

This script intentionally excludes the bypass-oriented "Crack" section from
ZYSzys/awesome-captcha. It preserves safe bibliography sections useful for
owned-product CAPTCHA generation, verification, accessibility, and defensive
research.
"""

from __future__ import annotations

import datetime as _dt
import re
import sys
import textwrap
import urllib.request
from pathlib import Path

RAW_URL = "https://raw.githubusercontent.com/ZYSzys/awesome-captcha/master/README.md"
SKILL_ROOT = Path(__file__).resolve().parents[1]
OUT = SKILL_ROOT / "references" / "awesome-captcha-safe-index.md"

SAFE_TOP_LEVEL = {
    "Libraries",
    "Generation",
    "Tools",
    "Other",
}
BLOCKED_TOP_LEVEL = {
    "Crack",
}
# Even outside the upstream Crack section, some entries are wrappers around
# CAPTCHA-solving services. Those are not safe default action sources.
BLOCKED_LINE_PATTERNS = [
    re.compile(r"captcha[_ -]?solver", re.I),
    re.compile(r"captcha solving service", re.I),
    re.compile(r"different captcha solving services", re.I),
    re.compile(r"solver farm", re.I),
]


def fetch_readme() -> str:
    req = urllib.request.Request(
        RAW_URL,
        headers={"User-Agent": "Hermes-CAPTCHA-defensive-reference/1.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def heading_level(line: str) -> int | None:
    match = re.match(r"^(#+)\s+(.+?)\s*$", line)
    if not match:
        return None
    return len(match.group(1))


def heading_text(line: str) -> str | None:
    match = re.match(r"^(#+)\s+(.+?)\s*$", line)
    if not match:
        return None
    return re.sub(r"\s*#+\s*$", "", match.group(2)).strip()


def extract_safe_sections(markdown: str) -> str:
    lines = markdown.splitlines()
    selected: list[str] = []
    current_top: str | None = None
    include = False

    for line in lines:
        level = heading_level(line)
        text = heading_text(line) if level else None

        if level == 2 and text:
            current_top = text
            include = text in SAFE_TOP_LEVEL
            if text in BLOCKED_TOP_LEVEL:
                include = False
            if include:
                selected.append(line)
            continue

        if include:
            # Drop maintainers/contribute/license snippets if nested strangely.
            if level == 2 and text not in SAFE_TOP_LEVEL:
                include = False
                continue
            if any(pattern.search(line) for pattern in BLOCKED_LINE_PATTERNS):
                continue
            selected.append(line)

    cleaned = "\n".join(selected).strip()
    # Keep the link list, but remove empty runs.
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned


def main() -> int:
    markdown = fetch_readme()
    safe = extract_safe_sections(markdown)
    if not safe:
        print("No safe sections extracted; refusing to overwrite output.", file=sys.stderr)
        return 2

    now = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    content = f"""# awesome-captcha safe index

Source repository: https://github.com/ZYSzys/awesome-captcha
Source README: {RAW_URL}
Updated: {now}

This file is generated for defensive/authorized CAPTCHA research only.
The upstream repository includes a `Crack` section; that section is intentionally excluded here and must not be used as a default action source for Hermes or OpenClaw.
Some solver-service wrapper entries also appear outside the upstream `Crack` section; those are filtered out too.

Allowed uses:
- compare CAPTCHA generation or verification libraries for owned systems,
- build local synthetic fixtures,
- review accessibility/usability tradeoffs,
- threat-model CAPTCHA deployment choices.

Blocked uses:
- solving live third-party CAPTCHAs,
- CAPTCHA solver farms/APIs,
- stealth browser/proxy/fingerprint evasion,
- automating protected public services.

---

{safe}
"""

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(content, encoding="utf-8")
    print(str(OUT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
