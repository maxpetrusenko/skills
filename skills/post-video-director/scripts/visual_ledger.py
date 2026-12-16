#!/usr/bin/env python3
"""Visual ledger: blocks a post's media plan when it would repeat itself.

Rules, checked against ~/.hermes/state/x_daily/visual_ledger.jsonl:
  world   a world used in the last 10 posts is blocked.
  medium  a 4th image/video/recording in a row is blocked. "none" breaks a streak.
  subject the same subject in the last 10 posts is blocked: a new look on the same
          idea is the crops-and-filters failure Max rated 2/10.
  palette the same palette in the last 3 posts is a warning only.

A re-render of a post ignores that post's own row. A corrupt ledger fails closed.
Exit codes: 0 allowed, 2 blocked, 3 ledger or catalog unreadable.

  visual_ledger.py check  --post-id ID --world W --medium M --subject S [--palette P]
  visual_ledger.py record --post-id ID --world W --medium M --subject S [--palette P]
  visual_ledger.py next-allowed
"""
import argparse, fcntl, json, os, re, sys, time
from pathlib import Path

LEDGER = Path(os.environ.get("VISUAL_LEDGER", "~/.hermes/state/x_daily/visual_ledger.jsonl")).expanduser()
CATALOG = Path(os.environ.get("VISUAL_CATALOG", Path(__file__).resolve().parent / "catalog.json"))
WORLD_WINDOW, MEDIUM_MAX, SUBJECT_WINDOW, PALETTE_WINDOW = 10, 3, 10, 3
MEDIA = {"image", "video", "recording", "none"}
STOP = set("a an and the of on in at to for with by is it its my from over under one".split())


class LedgerError(Exception):
    pass


def load_rows(path=None):
    path = Path(path or LEDGER)
    if not path.exists():
        return []
    rows = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            row["post_id"], row["world"], row["medium"]
        except (ValueError, KeyError, TypeError) as e:
            raise LedgerError(f"{path}:{n}: {e}") from e
        rows.append(row)
    return rows


def load_catalog(path=None):
    try:
        return {w["id"]: w for w in json.loads(Path(path or CATALOG).read_text())["worlds"]}
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise LedgerError(f"catalog: {e}") from e


def tokens(subject):
    return {t for t in re.findall(r"[a-z0-9]+", (subject or "").lower()) if t not in STOP}


def similar(a, b):
    a, b = tokens(a), tokens(b)
    return bool(a and b) and len(a & b) / len(a | b) >= 0.6


def check(rows, catalog, post_id, world, medium, subject, palette=None):
    """Return (blocks, warnings). Rows are oldest first."""
    blocks, warns = [], []
    rows = [r for r in rows if r["post_id"] != post_id]
    if medium not in MEDIA:
        return [f"unknown medium {medium!r}; use one of {sorted(MEDIA)}"], warns
    if medium == "none":
        return blocks, warns
    if world not in catalog:
        return [f"unknown world {world!r}: add it to the catalog first"], warns
    if catalog[world].get("status") != "tested":
        warns.append(f"world {world!r} has status {catalog[world].get('status')!r}: review its first frame hard")
    for i, r in enumerate(reversed(rows[-WORLD_WINDOW:]), 1):
        if r["world"] == world:
            blocks.append(f"world {world!r} was used {i} post(s) ago by {r['post_id']} (window {WORLD_WINDOW})")
            break
    streak = 0
    for r in reversed(rows):
        if r["medium"] != medium:
            break
        streak += 1
    if streak >= MEDIUM_MAX:
        blocks.append(f"medium {medium!r} would be {streak + 1} in a row (max {MEDIUM_MAX})")
    for r in reversed(rows[-SUBJECT_WINDOW:]):
        if r.get("medium") != "none" and similar(subject, r.get("subject")):
            blocks.append(f"subject {subject!r} repeats {r.get('subject')!r} from {r['post_id']}")
            break
    if palette and any(r.get("palette") == palette for r in rows[-PALETTE_WINDOW:]):
        warns.append(f"palette {palette!r} used in the last {PALETTE_WINDOW} posts")
    return blocks, warns


def record(path, catalog, post_id, world, medium, subject, palette=None, **extra):
    """Check and append under one lock, so two jobs can't both pass and both write."""
    path = Path(path or LEDGER)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        rows = load_rows(path)
        blocks, warns = check(rows, catalog, post_id, world, medium, subject, palette)
        if blocks:
            return blocks, warns, False
        if any(r["post_id"] == post_id and r["world"] == world and r["medium"] == medium for r in rows):
            return [], warns + ["already recorded"], False
        row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "post_id": post_id, "world": world, "medium": medium,
               "subject": subject, "palette": palette, **extra}
        fh.seek(0, 2)
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    return [], warns, True


def next_allowed(rows, catalog):
    recent = {r["world"] for r in rows[-WORLD_WINDOW:]}
    return [w for w in catalog if w not in recent]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "record", "next-allowed"])
    ap.add_argument("--post-id", default="")
    ap.add_argument("--world", default="none")
    ap.add_argument("--medium", default="none")
    ap.add_argument("--subject", default="")
    ap.add_argument("--palette")
    ap.add_argument("--ledger")
    ap.add_argument("--catalog")
    a = ap.parse_args(argv)
    try:
        catalog = load_catalog(a.catalog)
        if a.cmd == "next-allowed":
            print(json.dumps(next_allowed(load_rows(a.ledger), catalog)))
            return 0
        if not a.post_id or (a.medium != "none" and not a.subject):
            ap.error("--post-id and --subject are required")
        if a.cmd == "check":
            blocks, warns = check(load_rows(a.ledger), catalog, a.post_id, a.world, a.medium, a.subject, a.palette)
            wrote = False
        else:
            blocks, warns, wrote = record(a.ledger, catalog, a.post_id, a.world, a.medium, a.subject, a.palette)
    except LedgerError as e:
        print(json.dumps({"allowed": False, "error": str(e)}))
        return 3
    print(json.dumps({"allowed": not blocks, "blocks": blocks, "warnings": warns, "wrote": wrote}, ensure_ascii=False))
    return 2 if blocks else 0


if __name__ == "__main__":
    sys.exit(main())
