#!/usr/bin/env python3
"""Fingerprint a secret from a .env-style file WITHOUT printing its value.

Usage:
  python3 fingerprint_env_secret.py TELEGRAM_BOT_TOKEN ~/.hermes/.env
  python3 fingerprint_env_secret.py DEEPSEEK_API_KEY /root/.hermes/.env --length 16

Why: a shared platform that breaks on every restart is usually ONE bot/API identity
being polled from two hosts. Comparing sha1 prefixes across hosts proves (or clears)
shared identity without exposing the secret. Also confirms a synced or rotated key
actually landed on a remote home:

  scp fingerprint_env_secret.py <host>:/tmp/ && \
    ssh <host> 'python3 /tmp/fingerprint_env_secret.py TELEGRAM_BOT_TOKEN ~/.hermes/.env'
"""
import argparse
import hashlib
import os
import re
import sys


def read_value(path: str, key: str):
    if not os.path.isfile(path):
        return None
    pattern = re.compile(rf"^\s*(?:export\s+)?{re.escape(key)}\s*=\s*(.*)$")
    with open(path, "r", errors="replace") as handle:
        for line in handle:
            match = pattern.match(line)
            if match:
                value = match.group(1).strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                    value = value[1:-1]
                return value
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("key")
    parser.add_argument("path")
    parser.add_argument("--length", type=int, default=12)
    parser.add_argument("--show-shape", action="store_true",
                        help="also print length and two leading/trailing chars (never the middle)")
    args = parser.parse_args()

    value = read_value(args.path, args.key)
    if value is None:
        print(f"{args.key}: absent in {args.path}")
        return 2
    if not value:
        print(f"{args.key}: empty in {args.path}")
        return 3
    digest = hashlib.sha1(value.encode()).hexdigest()[: args.length]
    print(f"{args.key}: sha1={digest} len={len(value)} in {args.path}")
    if args.show_shape:
        print(f"  shape: {value[:2]}...{value[-2:]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
