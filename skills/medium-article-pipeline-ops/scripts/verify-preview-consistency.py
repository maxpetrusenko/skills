#!/usr/bin/env python3
"""Verify md<->export consistency for Medium article previews (run on the mini).

Usage: python3 verify-preview-consistency.py <slug> [<slug> ...]
       [--package-base <dir>] [--site-root <dir>]

For each slug under data/article-workspace/articles/ (package) and
maxpetrusenko.com/nextjs/public/medium/ (preview):
- every image reference in the article md must exist in the preview dir at the
  same relative path (catches stale exports where the md was edited after export)
- exported HTML <img> count must equal md image-ref count
- body frames must have DISTINCT sha256s (catches a worker copying one image
  into every slot)
- no remote stock refs for video-source packages
Stdlib only. Default paths match the mini layout.
"""
import argparse
import hashlib
import json
import os
import re
import sys

IMG_REF = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
STOCK = ("unsplash.com", "wikimedia.org", "pexels.com", "openverse", "picsum.photos")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--package-base", default="/Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles")
    ap.add_argument("--site-root", default="/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs")
    a = ap.parse_args()
    bad = False
    for slug in a.slugs:
        pkg = os.path.join(a.package_base, slug)
        site = os.path.join(a.site_root, "public", "medium", slug)
        md = None
        for cand in ("article-medium.md", "article-v5.md", "article-v3.md"):
            p = os.path.join(pkg, cand)
            if os.path.exists(p):
                md = p
                break
        if not md:
            print(f"FAIL {slug}: no article file found")
            bad = True
            continue
        text = open(md, encoding="utf-8").read()
        refs = [r.strip() for r in IMG_REF.findall(text)]
        html_path = os.path.join(site, "index.html")
        if not os.path.exists(html_path):
            print(f"FAIL {slug}: preview index.html missing")
            bad = True
            continue
        html = open(html_path, encoding="utf-8").read()
        html_imgs = re.findall(r'<img[^>]+src="([^"]+)"', html)
        issues = []
        if len(refs) != len(html_imgs):
            issues.append(f"md_refs={len(refs)} != html_imgs={len(html_imgs)}")
        local_pkg = []
        for r in refs:
            if r.startswith("http"):
                if any(d in r for d in STOCK):
                    issues.append(f"REMOTE STOCK ref: {r[:70]}")
                continue
            rel = r.lstrip("./")
            if not os.path.exists(os.path.join(site, rel)):
                issues.append(f"preview missing: {rel}")
            local_pkg.append(os.path.join(pkg, r.lstrip("./")))
        if len(local_pkg) > 1:
            hashes = set()
            for p in local_pkg[1:]:  # skip hero
                if os.path.exists(p):
                    hashes.add(hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])
            if len(hashes) < len(local_pkg[1:]):
                issues.append(
                    f"DUPLICATE body frames: only {len(hashes)} unique sha256 for {len(local_pkg[1:])} slots"
                )
        vj = {}
        vp = os.path.join(pkg, "version.json")
        if os.path.exists(vp):
            try:
                vj = json.load(open(vp))
            except Exception:
                vj = {}
        if vj.get("youtubeId"):
            for r in refs[1:]:
                if r.startswith("http"):
                    issues.append(f"REMOTE body image for video-source article: {r[:70]}")
        if issues:
            print(f"FAIL {slug}: {'; '.join(issues)}")
            bad = True
        else:
            print(f"PASS {slug}: md={len(refs)} html={len(html_imgs)} frames-distinct")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
