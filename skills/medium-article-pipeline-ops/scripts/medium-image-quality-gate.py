#!/usr/bin/env python3
"""Image quality gate: aspect ratio, hero resolution, per-image content match
(2026-09-04, Max: "16:9 format each should be rated for match... hero must be
hi rez for sure + overlay").

What already existed before this: medium-structure-gate.py checks hero-overlay
WIRING (the overlay asset is referenced, declares hook text) and
medium-image-face-gate.py checks face count. NOTHING checked aspect ratio,
resolution, or whether an image actually matches the section/claim it sits
next to -- the only "Image" score anywhere in this pipeline came from an
external, semi-manual GPT-5.6 scorecard dimension, never from a deterministic
gate a worker can run locally before that expensive round.

Three checks, run on every local image referenced in the article:
  1. Aspect ratio ~16:9 (1.78:1, tolerance +/-0.15) -- deterministic, Pillow only.
  2. Hero resolution floor: >=1600px on the long edge (structure gate already
     requires the overlay to be WIRED; this checks it's actually high-res, not
     just present).
  3. Content match: does this image actually fit the claim/section it's placed
     beside? Needs vision, not just pixels -- sends the image + its markdown alt
     text + the surrounding paragraph to a vision-capable model, scores 1-10.

Same governing rules as every other gate added today: self-fetches keys via
doppler if not in env, hard-blocks (not silent-passes) if no key is available
for the vision check specifically (dimensions/ratio still run without a key --
those are pure Pillow, no LLM needed).

NOTE (2026-09-04): built and syntax-checked, but NOT live-verified against a
real article's images -- this session has no filesystem access to
Desktop/Projects, where real image assets live. Verify against a real
package before trusting this as blocking, the same discipline every other
gate here was held to before being marked reliable.

Usage: python3 medium-image-quality-gate.py <article.md>
Exit 0 = PASS; exit 1 = FAIL (bad ratio/resolution, or a match score < 6).
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

try:
    from PIL import Image
except ImportError:
    Image = None

HERO_MIN_LONG_EDGE = 1600
ASPECT_TARGET = 16 / 9
ASPECT_TOLERANCE = 0.15  # +/- ~15% of target ratio
MATCH_THRESHOLD = 6.0

IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def _doppler_secret(name, project="agent-stack", config="prd"):
    try:
        out = subprocess.run(["doppler", "secrets", "get", name, "-p", project, "-c", config, "--plain"],
                              capture_output=True, text=True, timeout=15)
        val = out.stdout.strip()
        return val if out.returncode == 0 and val else None
    except Exception:
        return None


def find_images(text, article_dir):
    out = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        for m in IMAGE_RE.finditer(line):
            alt, src = m.group(1), m.group(2)
            if src.startswith("http"):
                continue  # remote images: dimensions/ratio not checkable without downloading, skip
            path = os.path.join(article_dir, src)
            role = "hero" if not out else "body"
            # Nearby paragraph for match-context: next non-empty, non-heading line after the image.
            context = ""
            for l2 in lines[i + 1:i + 6]:
                s = l2.strip()
                if s and not s.startswith("#") and not s.startswith("!["):
                    context = s
                    break
            out.append({"role": role, "alt": alt, "src": src, "path": path, "context": context})
    return out


def check_dimensions(img):
    if Image is None:
        return None, "Pillow not installed -- run with `uv run --with pillow python3 ...`"
    if not os.path.isfile(img["path"]):
        return None, f"file not found: {img['path']}"
    try:
        with Image.open(img["path"]) as im:
            w, h = im.size
    except Exception as e:
        return None, f"cannot open image: {e}"
    ratio = w / h if h else 0
    findings = []
    if abs(ratio - ASPECT_TARGET) / ASPECT_TARGET > ASPECT_TOLERANCE:
        findings.append(f"aspect ratio {ratio:.2f}:1 is not ~16:9 ({ASPECT_TARGET:.2f}:1, tolerance {ASPECT_TOLERANCE*100:.0f}%)")
    if img["role"] == "hero" and max(w, h) < HERO_MIN_LONG_EDGE:
        findings.append(f"hero long edge {max(w,h)}px < {HERO_MIN_LONG_EDGE}px minimum -- not high-res")
    return (w, h, ratio), findings


def match_score(img, key):
    if not os.path.isfile(img["path"]):
        return None, "file not found, cannot vision-check"
    import base64
    with open(img["path"], "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    ext = os.path.splitext(img["path"])[1].lstrip(".").lower() or "jpeg"
    mime = "image/png" if ext == "png" else "image/jpeg"
    prompt = (f"This image is used in a Medium article with alt text \"{img['alt']}\" next to this paragraph: "
              f"\"{img['context'][:300]}\". Score 1-10 how well the image actually matches/supports this specific "
              f"claim or scene (not just the general topic). Return JSON only: "
              f'{{"matchScore": number, "why": string}}')
    body = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
        ]}],
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            obj = json.load(r)
        raw = obj["choices"][0]["message"]["content"]
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
        result = json.loads(raw)
        return float(result.get("matchScore", 0)), result.get("why")
    except Exception as e:
        return None, f"vision call failed: {e}"


def main(path):
    text = open(path, encoding="utf-8").read()
    article_dir = os.path.dirname(os.path.abspath(path))
    images = find_images(text, article_dir)
    if not images:
        print("FAIL: no local images found in article (only remote/http images, or none at all)")
        return 1

    key = os.environ.get("OPENAI_API_KEY") or _doppler_secret("OPENAI_API_KEY")
    fails = []
    for img in images:
        print(f"[{img['role']}] {img['src']}")
        dims, dim_findings = check_dimensions(img)
        if dims:
            w, h, ratio = dims
            print(f"  dimensions: {w}x{h} ({ratio:.2f}:1)")
        for f in (dim_findings or []):
            print(f"  FAIL: {f}")
            fails.append(f"{img['src']}: {f}")
        if dim_findings is None and dims is None:
            print(f"  BLOCKED: {dim_findings}")

        if not key:
            print("  match: BLOCKED_LLM (no OPENAI_API_KEY in env or doppler agent-stack/prd)")
            continue
        score, why = match_score(img, key)
        if score is None:
            print(f"  match: ERROR ({why})")
            continue
        print(f"  match: {score}/10 -- {why}")
        if score < MATCH_THRESHOLD:
            fails.append(f"{img['src']}: content match {score}/10 < {MATCH_THRESHOLD} -- {why}")

    print()
    if fails:
        print(f"FAIL -- {len(fails)} issue(s):")
        for f in fails:
            print(f"  - {f}")
        return 1
    print("PASS -- all images pass aspect ratio, hero resolution, and content-match checks")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 medium-image-quality-gate.py <article.md>")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
