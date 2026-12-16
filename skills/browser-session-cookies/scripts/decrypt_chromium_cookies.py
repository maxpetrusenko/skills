#!/usr/bin/env python3
"""Decrypt Chromium (Brave/Chrome/Edge/Arc) cookies on macOS into gstack-compatible JSON.

Verified 2026-08: recovered a live Facebook login (c_user + xs) from Brave Default
after `cookie-import-browser brave --domain facebook.com` imported 0 cookies.

Usage:
  python3 decrypt_chromium_cookies.py --browser brave --domain facebook.com -o /tmp/cookies.json
  python3 decrypt_chromium_cookies.py --browser chrome --profile "Profile 2" --domain instagram.com

Then (gstack browse):
  $B goto https://<site>/        # navigate FIRST — cookie-import validates domain against current page
  $B cookie-import /tmp/cookies.json
  $B reload
Verify login before trusting the session (e.g. page body contains account-specific UI).
"""
import argparse
import base64
import hashlib
import json
import os
import sqlite3
import subprocess

BROWSERS = {
    "brave":  {"dir": "BraveSoftware/Brave-Browser", "service": "Brave Safe Storage"},
    "chrome": {"dir": "Google/Chrome",              "service": "Chrome Safe Storage"},
    "edge":   {"dir": "Microsoft Edge",             "service": "Microsoft Edge Safe Storage"},
    "arc":    {"dir": "Arc/User Data",              "service": "Arc Safe Storage"},
}

def keychain_password(service: str) -> str:
    # gstack uses `security find-generic-password -s <service> -w` (no -a)
    r = subprocess.run(["security", "find-generic-password", "-s", service, "-w"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"keychain lookup failed for {service}: {r.stderr.strip()}")
    return r.stdout.strip()

def derive_key(pw: str) -> bytes:
    # GOTCHA: PBKDF2 input is the base64 STRING itself, not its decoded bytes.
    # Using base64.b64decode(pw) silently decrypts to garbage.
    return hashlib.pbkdf2_hmac("sha1", pw.encode(), b"saltysalt", 1003, 16)

def decrypt_value(enc: bytes, key: bytes) -> str | None:
    if enc[:3] != b"v10":
        return None  # v20 (Windows app-bound) or other — cannot decrypt here
    with open("/tmp/_ce.bin", "wb") as f:
        f.write(enc[3:])
    r = subprocess.run(
        ["openssl", "enc", "-d", "-aes-128-cbc", "-K", key.hex(),
         "-iv", "20" * 16, "-nopad", "-in", "/tmp/_ce.bin", "-out", "/tmp/_cd.bin"],
        capture_output=True)
    if r.returncode != 0:
        return None
    pt = open("/tmp/_cd.bin", "rb").read()
    if len(pt) <= 32:
        return None
    val = pt[32:]  # strip Chromium 32-byte metadata prefix — value starts at byte 32
    # PKCS7 unpad. NOTE: pad can be exactly 16 (full block), so use <= 16 —
    # with `< 16` a full pad block survives and lands in the cookie value as
    # 0x10 bytes, which makes servers reject the header with
    # "found an invalid character in header value" (400).
    if val and val[-1] <= 16:
        pad = val[-1]
        if pad and val[-pad:] == bytes([pad]) * pad:
            val = val[:-pad]
    return val.decode("utf-8", "replace")

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--browser", required=True, choices=list(BROWSERS))
    ap.add_argument("--profile", default="Default")
    ap.add_argument("--domain", required=True, help="e.g. facebook.com (host_key LIKE match)")
    ap.add_argument("-o", "--output", default="/tmp/cookies.json")
    args = ap.parse_args()

    b = BROWSERS[args.browser]
    db = os.path.expanduser(f"~/Library/Application Support/{b['dir']}/{args.profile}/Cookies")
    if not os.path.exists(db):
        raise SystemExit(f"no cookie DB at {db}")

    key = derive_key(keychain_password(b["service"]))
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rows = con.execute(
        """SELECT host_key,name,encrypted_value,path,expires_utc,is_secure,is_httponly,has_expires,samesite
           FROM cookies WHERE host_key LIKE ?""", (f"%{args.domain}%",)).fetchall()
    con.close()

    out = []
    for host, name, enc, path, exp, secure, httponly, has_exp, ss in rows:
        val = decrypt_value(enc, key)
        if val is None:
            print(f"SKIP {host} {name} (undecryptable)", file=os.sys.stderr)
            continue
        expires = int((exp / 1_000_000) - 11644473600) if has_exp else -1
        same_site = {0: "Strict", 1: "Lax", 2: "None"}.get(ss, "Lax")
        out.append({"name": name, "value": val, "domain": host, "path": path,
                    "expires": expires, "httpOnly": bool(httponly),
                    "secure": bool(secure), "sameSite": same_site})
    with open(args.output, "w") as f:
        json.dump(out, f)
    print(f"decrypted {len(out)} cookies -> {args.output}")
    for c in out:
        v = c["value"]
        print(f"  {c['domain']} {c['name']} = {v[:24]}{'...' if len(v) > 24 else ''}")

if __name__ == "__main__":
    main()
