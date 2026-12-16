#!/usr/bin/env python3
"""Report how far a derived pack has drifted from its source exercise repo.

Usage:
    python3 scripts/compare_repos_1to1.py <source-repo> <derived-repo> [--show-secrets]

Prints MISSING / DIFFERS / EXTRA with sizes + md5 prefixes, then a summary. Exit code is 1 when
anything is MISSING or DIFFERS, so it can gate a "the copy is 1:1" claim; 0 otherwise.

Every MISSING/DIFFERS line still needs a verdict from you: intentional divergence (a rename with
an identical md5, stripped proctoring wording, a bench extra, a deliberately blanked stub) versus
a real gap. The md5 prefixes make the rename case obvious at a glance.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys

SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".ruff_cache",
             "node_modules", ".mypy_cache", ".idea", ".vscode"}

# Never copy credentials between repos; ignore them in the walk and report them separately.
SECRET_FILES = {".interview.env", ".interview_state.json", ".env", ".netrc", "credentials.json"}
SECRET_PATTERNS = (re.compile(rb"at_[A-Za-z0-9_-]{8,}"), re.compile(rb"sk-[A-Za-z0-9_-]{8,}"),
                   re.compile(rb"(?:TOKEN|SECRET|PASSWORD|API_KEY)\s*=\s*\S+"))
SKIP_SUFFIXES = (".pyc", ".pyo")


def walk(root: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name in SECRET_FILES or name.endswith(SKIP_SUFFIXES) or name == ".DS_Store":
                continue
            path = os.path.join(dirpath, name)
            with open(path, "rb") as fh:
                out[os.path.relpath(path, root)] = hashlib.md5(fh.read()).hexdigest()
    return out


def secrets_in(root: str) -> list[str]:
    hits: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name.endswith(SKIP_SUFFIXES):
                continue
            path = os.path.join(dirpath, name)
            try:
                with open(path, "rb") as fh:
                    blob = fh.read()
            except OSError:
                continue
            if any(p.search(blob) for p in SECRET_PATTERNS):
                hits.append(os.path.join(root, path))
    return hits


def size(root: str, rel: str) -> int:
    try:
        return os.path.getsize(os.path.join(root, rel))
    except OSError:
        return -1


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    source, derived = (os.path.abspath(a) for a in args)
    src, dst = walk(source), walk(derived)

    print(f"source : {source} ({len(src)} files)")
    print(f"derived: {derived} ({len(dst)} files), excluded {sorted(SECRET_FILES)}")

    missing = sorted(set(src) - set(dst))
    differs = sorted(k for k in src if k in dst and src[k] != dst[k])
    extra = sorted(set(dst) - set(src))

    print(f"\n=== MISSING from derived ({len(missing)}) ===")
    for k in missing:
        print(f"  MISSING  {k:58} {size(source, k):>8}B  md5 {src[k][:8]}")
    print(f"\n=== DIFFERS ({len(differs)}) ===")
    for k in differs:
        print(f"  DIFFER   {k:58} src={size(source, k):>8}B md5 {src[k][:8]}  "
              f"dst={size(derived, k):>8}B md5 {dst[k][:8]}")
    print(f"\n=== only in derived ({len(extra)}) ===")
    for k in extra:
        print(f"  EXTRA    {k:58} {size(derived, k):>8}B")

    leaked = secrets_in(source)
    if leaked:
        print("\n=== files in SOURCE matching a token/credential pattern (do NOT copy) ===")
        for p in leaked:
            print(f"  SECRET   {p}")

    total = len(src)
    print(f"\nidentical: {total - len(missing) - len(differs)}/{total} source files")
    print("classified verdicts still owed for every MISSING/DIFFER line above")
    return 1 if (missing or differs) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
