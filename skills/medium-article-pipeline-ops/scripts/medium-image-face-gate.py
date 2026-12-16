#!/usr/bin/env python3
"""Image NO-FACE gate for Max's Medium articles — BLOCKS export on any face.

Usage: python3 medium-image-face-gate.py <article-vN.md> [--facecount /tmp/facecount]

Max (2026-08-25): "for every article images must be rated and gate passed...
images must be good quality." The anti-slop rule is: the hero AND every body
frame must have ZERO faces (facecount == 0), checked via Apple Vision
facecount.swift, never eyeballed. This gate EXECUTES facecount on the actual
assets (it cannot be waved through) and FAILS (exit 1) if:

  - any referenced image (hero or body) contains a face (facecount > 0)
  - any referenced image file is missing / unreadable
  - any referenced image cannot be proven no-face (non-jpg that won't convert,
    facecount ERR) — an unverified image is treated as a FAIL, not a pass

Remote stock URLs (unsplash/wikimedia/etc.) are noted but not facecount-able;
the structure gate already bans them for video-source articles.

Exit code 0 = PASS (all images proven no-face), 1 = FAIL (feedback lists the
exact failing frames + the fix path). Stdlib-only (subprocess pulls in
facecount + sips).

Feedback loop (gate -> article): the gate prints which frame has a face and
the replacement recipe (non-face source frame via time-pool + facecount-screen,
or a generated concept hero). Fix, re-run, only then export.

SUBJECT EXCEPTION (2026-09-04, Max: "if this is a story about someone that
face can be in hero"). The blanket zero-face rule exists to stop an article
accidentally featuring the SOURCE VIDEO's presenter/host/creator -- the person
who made the video, not the article's actual topic. It was never meant to ban
faces when the article genuinely IS a profile/story about a specific named
person (this exception already existed as PROSE in anti-slop-prose-check's
SKILL.md -- "historical/scientific figures who are SUBJECTS of the article's
narrative... stay" -- but was never wired into this script; every face failed
regardless of who it belonged to). Fixed here: pass `--subject-images` with a
comma-separated list of image refs (as they appear in the markdown, e.g.
`assets/hero.jpg`) that are EXPECTED and ALLOWED to show the article's
subject, or declare the same list under `version.json`'s `subjectFaceImages`
key next to the article. Only images on that explicit list are exempted from
the face-fail; every other image, including the hero if it's not on the list,
still fails on any detected face. This is a declared allowlist, not face
RECOGNITION -- it does not verify the detected face IS the named subject
(that needs a much heavier system), it only lets you say "yes, a face here
is expected and intentional," so an accidental presenter face slipping into
an unrelated body image still gets caught.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Image reference: ![alt](target)
IMG_REF = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
STOCK = ("unsplash.com", "wikimedia.org", "pexels.com", "openverse", "picsum.photos")
CONVERT_OK_EXTS = {".png", ".jpeg", ".webp", ".tif", ".tiff", ".heic"}


def find_facecount(explicit=None):
    """Return a runnable facecount binary path, or None."""
    if explicit and os.path.isfile(explicit) and os.access(explicit, os.X_OK):
        return explicit
    for cand in (
        "/tmp/facecount",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "facecount"),
    ):
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    # Try to build it from the sibling facecount.swift
    swift_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "facecount.swift")
    if os.path.isfile(swift_src):
        out = os.path.join(tempfile.gettempdir(), "facecount-mfp")
        try:
            subprocess.run(
                ["swiftc", "-O", swift_src, "-o", out],
                check=True, capture_output=True, timeout=120,
            )
            return out if os.access(out, os.X_OK) else None
        except Exception:
            return None
    return None


def parse_counts(dir_path, binary):
    """Run facecount on a dir; return {filename: int|'ERR'}."""
    proc = subprocess.run([binary, dir_path], capture_output=True, text=True, timeout=300)
    counts = {}
    for line in proc.stdout.splitlines():
        if "\t" not in line:
            continue
        name, _, val = line.rpartition("\t")
        val = val.strip()
        if val == "ERR":
            counts[name] = "ERR"
        elif val.isdigit():
            counts[name] = int(val)
    return counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("article", help="article md path")
    ap.add_argument("--facecount", default=None, help="path to facecount binary")
    ap.add_argument("--convert", dest="convert", action="store_true",
                    help="convert supported non-jpg to jpg for screening")
    ap.add_argument("--subject-images", default=None,
                    help="comma-separated image refs allowed to show the article's subject's face "
                         "(overrides version.json subjectFaceImages if both given)")
    a = ap.parse_args()

    if not os.path.isfile(a.article):
        print(f"FAIL: article not found: {a.article}")
        return 2

    art_dir = os.path.dirname(os.path.abspath(a.article))

    subject_images = set()
    if a.subject_images:
        subject_images = {s.strip() for s in a.subject_images.split(",") if s.strip()}
    else:
        vj_path = os.path.join(art_dir, "version.json")
        if os.path.isfile(vj_path):
            try:
                vj = json.load(open(vj_path, encoding="utf-8"))
                subject_images = set(vj.get("subjectFaceImages") or [])
            except Exception:
                pass
    if subject_images:
        print(f"Subject exception declared for: {sorted(subject_images)} -- faces allowed ONLY in these.")

    text = open(a.article, encoding="utf-8").read()
    refs = [r.strip() for r in IMG_REF.findall(text)]
    if not refs:
        print("FAIL: no image references found in article")
        return 1
    hero = refs[0]
    body = refs[1:]

    binary = find_facecount(a.facecount)
    if not binary:
        print("FAIL: facecount binary unavailable (tried /tmp/facecount, sibling, "
              "swiftc build of facecount.swift). Build it with:\n"
              "  swiftc -O <skill>/scripts/facecount.swift -o /tmp/facecount")
        return 1

    # Resolve local assets; convert non-jpg into a temp screening dir.
    # Map: stripped-ref -> screen_filename (basename as placed in temp dir)
    screen_map = {}         # ref -> screen filename
    missing = []
    convert = a.convert
    tmp = tempfile.mkdtemp(prefix="face-scan-")
    idx = 0
    for r in refs:
        if r.startswith("http"):
            continue  # remote; not facecount-able (structure gate handles stock ban)
        p = os.path.normpath(os.path.join(art_dir, r.lstrip("./")))
        if not os.path.isfile(p):
            missing.append(r)
            continue
        ext = os.path.splitext(p)[1].lower()
        if ext == ".jpg":
            dest = os.path.join(tmp, f"f{idx}.jpg")
            try:
                shutil.copy(p, dest)
                screen_map[r] = os.path.basename(dest)
            except Exception as e:
                screen_map[r] = "UNSUPPORTED"
                print(f"WARN: could not stage {p}: {e}")
        elif ext in CONVERT_OK_EXTS or (convert and ext):
            dest = os.path.join(tmp, f"f{idx}.jpg")
            subprocess.run(
                ["sips", "-s", "format", "jpeg", p, "--out", dest],
                check=False, capture_output=True, timeout=60,
            )
            screen_map[r] = os.path.basename(dest)
        else:
            screen_map[r] = "UNSUPPORTED"
        idx += 1

    if missing:
        print("FAIL — referenced image file missing:")
        for m in missing:
            print(f"  - {m}")
        return 1

    # Ensure we actually placed files for local supported ones
    if not any(f != "UNSUPPORTED" for f in screen_map.values()):
        print("FAIL: no local images could be screened")
        return 1

    counts = parse_counts(tmp, binary) if any(f != "UNSUPPORTED" for f in screen_map.values()) else {}

    fails = []
    rows = []
    for i, r in enumerate(refs):
        role = "HERO" if i == 0 else "BODY"
        if r.startswith("http"):
            stock = any(d in r for d in STOCK)
            rows.append(f"{role:4} {r[:64]:<64} remote ({'STOCK' if stock else 'URL'}) — not facecount-able")
            continue
        sf = screen_map.get(r)
        if sf == "UNSUPPORTED":
            fails.append(f"{role} UNVERIFIED no-face (unsupported format, not converted): {r}")
            rows.append(f"{role:4} {r[:64]:<64} UNSUPPORTED-format")
            continue
        if sf is None:
            fails.append(f"{role} unverified: {r}")
            continue
        cnt = counts.get(sf)
        if cnt is None:
            fails.append(f"{role} UNVERIFIED no-face (facecount returned nothing for {sf}): {r}")
            rows.append(f"{role:4} {r[:64]:<64} no-facecount-result")
        elif cnt == "ERR":
            fails.append(f"{role} ERR reading {r}")
            rows.append(f"{role:4} {r[:64]:<64} ERR")
        elif cnt > 0:
            if r in subject_images:
                rows.append(f"{role:4} {r[:64]:<64} FACES={cnt} EXEMPT (declared subject image)")
            else:
                fails.append(f"{role} FACE PRESENT (facecount={cnt}): {r}"
                              + ("" if not subject_images else
                                 f" -- not in declared subject-images list {sorted(subject_images)}"))
                rows.append(f"{role:4} {r[:64]:<64} FACES={cnt}")
        else:
            rows.append(f"{role:4} {r[:64]:<64} faces=0 OK")

    print("\n".join(rows))
    if fails:
        print("\nFAIL — image no-face gate not satisfied:")
        for f in fails:
            print(f"  - {f}")
        print("\nFix (pick one per failing frame):")
        print("  (1) swap in a face-free source frame: time-pool extract + facecount-screen,")
        print("      crop out any webcam/person pip, re-screenshot the technical content")
        print("  (2) use a generated concept hero (image_generate) with 0 faces, no text/logos")
        print("  (3) if NO face-free frame exists in the source, say so plainly (it is not a")
        print("      pass) and surface it before export — do not wave it through")
        return 1
    print("PASS — hero + every body frame proven no-face (0 faces).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
