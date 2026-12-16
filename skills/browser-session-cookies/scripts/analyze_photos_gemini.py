#!/usr/bin/env python3
"""Bulk photo analysis via direct Gemini REST API.

Use when the harness vision pipeline returns 'Image attached natively...' with no
text description (model without real native vision), or when you must analyze many
images (e.g. compare N rental listings x 4 photos each).

Verified 2026-08: analyzed 9 FB Marketplace Ubud rental listings (~36 photos).

Prereqs:
  - API key: GEMINI_API_KEY in ~/.hermes/.env (or GEMINI_API_KEY_BACKUP env).
  - Listing image URLs collected from browse JS (see facebook-marketplace-workflow.md).

Key gotchas:
  - gemini-2.5-pro is a THINKING model: with default output tokens it returns
    finishReason=MAX_TOKENS and an EMPTY response (KeyError 'parts').
    Use gemini-2.5-flash (no thinking), or set maxOutputTokens >= 4096 for pro.
  - Fetch CDN images with a User-Agent header or you may get 403s.
  - fbcdn URLs: swap size params (p720x720 -> p960x960) for better resolution;
    t45.5328* URLs are video previews and often 403 — skip them.
"""
import base64
import json
import os
import urllib.error
import urllib.request

KEY = None
with open(os.path.expanduser("~/.hermes/.env")) as f:
    for line in f:
        line = line.strip()
        if line.startswith("GEMINI_API_KEY=") and not line.startswith("#"):
            KEY = line.split("=", 1)[1].strip().strip('"').strip("'")
            break
if not KEY:
    KEY = os.environ.get("GEMINI_API_KEY_BACKUP", "")

MODEL = "gemini-2.5-flash"  # pro is a thinking model — needs maxOutputTokens>=4096


def fetch_b64(url: str) -> str | None:
    for u in [url.replace("p720x720", "p960x960"), url]:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return base64.b64encode(r.read()).decode()
        except Exception:
            continue
    return None


def analyze_images(urls: list[str], prompt: str, max_tokens: int = 1500) -> str:
    parts = [{"text": prompt}]
    for url in urls[:6]:
        b64 = fetch_b64(url)
        if b64:
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": b64}})
    if len(parts) == 1:
        return "no images fetched"
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": max_tokens}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            resp = json.load(r)
        return resp["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read()[:200]}"


if __name__ == "__main__":
    # Example: analyze a listing whose images are in /tmp/fb_listings.json
    import sys
    listing_id = sys.argv[1] if len(sys.argv) > 1 else None
    if not listing_id:
        raise SystemExit("usage: analyze_photos_gemini.py <listing_id>")
    imgs = []
    for f in ["/tmp/fb_listings.json", "/tmp/fb_listings2.json", "/tmp/fb_listings3.json"]:
        try:
            data = json.load(open(f))
            for rec in data:
                if rec.get("id") == listing_id and rec.get("images"):
                    imgs = rec["images"]
                    break
        except Exception:
            pass
    prompt = ("Photos of a rental property. For each: room type, furniture quality/condition, "
              "AC present?, kitchen equipment, bathroom (shower/toilet/hot water), overall condition. "
              "End with a 2-3 sentence value assessment. Concise, factual.")
    print(analyze_images(imgs, prompt))
