#!/usr/bin/env python3
"""Image HOSTING gate for Max's Medium articles (2026-09-04).

Makes hosted images a hard gate requirement, not an afterthought. Max: "hosting
images on imgur must be part of the gate so i can copy paste."

Rationale: the copy-paste artifact (article-medium.md) must carry images that
render in Medium's editor. A local `assets/...` path does NOT port across a
copy-paste the way a hosted URL does, so the paste step silently loses every
image. This gate blocks export until every image reference is a hosted URL.

HOSTED_PREFIXES (default):
  - https://i.imgur.com/   (default host used by upload-to-imgur.js / curl)
  - any other http(s) URL to a real image host (Pexels/Unsplash/Wikimedia/etc.)
    is accepted too -- the point is "not a local path", not a specific vendor.
  - data: URIs are rejected (bloat Medium's editor and break for some pastes).

What it checks, on every `![alt](src)` in the article:
  1. LOCAL_PATH  -- src is a relative/absolute local path (assets/..., ./..., /...).
     Hard FAIL: a paste artifact must not reference local files.
  2. DATA_URI    -- src starts with data:image/... Hard FAIL.
  3. HOSTED      -- src is http(s) URL. Soft PASS. If it's Imgur, the URL is
     additionally liveness-checked with a HEAD request and 404s are a FAIL
     (a dead hosted image is as broken as a local path). Non-Imgur http(s)
     hosts are accepted but NOT network-checked (can't assume HEAD support).
  4. NO_IMAGES   -- article has zero images. Hard FAIL (hero is mandatory).

No API key needed. `requests` is optional (falls back to urllib); this gate
hard-blocks only on a dead Imgur URL, never on a network hiccup (it degrades
to a warning, not a fail, if it can't reach the host).

Usage: python3 medium-image-hosting-gate.py <article.md>
Exit 0 = PASS (all images hosted); exit 1 = FAIL (any local path, data URI,
dead Imgur URL, or no images).
"""

import os
import re
import sys
import urllib.request

IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
HOSTED_OK = re.compile(r"^https?://")
IMGUR = re.compile(r"^https?://i\.imgur\.com/")
DATA_URI = re.compile(r"^data:image/")


def _head_ok(url, timeout=8):
    """Return True if the host responds 2xx/3xx (i.e. the image is live).

    Imgur rate-limits plain requests (429) unless a browser-like User-Agent is
    sent, so we set one. 429 is treated as INCONCLUSIVE (None) -- it's a
    transient rate limit, not a broken image, and must not hard-fail the gate.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
        "Accept": "image/*,*/*;q=0.8",
    }
    try:
        req = urllib.request.Request(url, method="HEAD", headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return 200 <= r.status < 400
    except urllib.error.HTTPError as e:  # noqa: F821 -- urllib.error is a submodule
        if e.code == 429:
            return None  # rate-limited: live, just throttled -- do not fail
        return 200 <= e.code < 400
    except Exception:
        return None  # inconclusive (network hiccup) -- do NOT hard-fail on this


def find_images(text):
    """Yield (alt, src) for every markdown image in the article."""
    for m in IMAGE_RE.finditer(text):
        yield m.group(1), m.group(2)


def main(path):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as exc:
        print("ERROR %s" % exc, file=sys.stderr)
        return 2

    imgs = list(find_images(text))
    findings = []
    if not imgs:
        findings.append("NO_IMAGES -- article references zero images; a hero is mandatory")
    else:
        for alt, src in imgs:
            if DATA_URI.match(src):
                findings.append(f"DATA_URI: {src[:40]}... -- base64 images bloat the paste and break in some editors; host it instead")
                continue
            if not HOSTED_OK.match(src):
                findings.append(f"LOCAL_PATH: {src} -- local assets/ paths do not survive a copy-paste to Medium; host the image (e.g. Imgur) and reference the URL")
                continue
            if IMGUR.match(src):
                status = _head_ok(src)
                if status is False:
                    findings.append(f"DEAD_IMGUR: {src} -- hosted URL returns bad status; re-upload")
                elif status is None:
                    print("  (warning: could not liveness-check %s -- treating as pass)" % src)
                else:
                    print("  OK: %s" % src)
            else:
                print("  OK (non-Imgur hosted): %s" % src)

    status = "PASS" if not findings else "FAIL"
    print("%s -- image hosting gate (%d image ref(s))" % (status, len(imgs)))
    for f in findings:
        print("  - %s" % f)
    return 0 if not findings else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python3 medium-image-hosting-gate.py <article.md>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
