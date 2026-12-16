#!/usr/bin/env python3
"""Shot-grammar extractor: cuts, shot durations, per-shot brightness/motion, keyframes.

Usage: analyze.py FILE [--scene-th 0.30] [--sheet-prefix NAME] [--max-shots 32]
Writes JSON to stdout. Keyframes + contact sheets to ./sheets/.
"""
import argparse, json, os, re, subprocess, sys

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace")

def probe(f):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration", "-show_entries",
             "stream=codec_type,width,height,r_frame_rate", "-of", "json", f])
    d = json.loads(r.stdout)
    dur = float(d["format"]["duration"])
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    num, den = v["r_frame_rate"].split("/")
    return dur, int(v["width"]), int(v["height"]), float(num) / float(den)

def scene_cuts(f, th):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vf",
             f"select='gt(scene,{th})',metadata=print:file=-", "-f", "null", "-"])
    times, score = [], None
    for line in r.stdout.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            if score is not None:
                times.append((float(m.group(1)), score))
            score = None
        m2 = re.search(r"scene_score=([0-9.]+)", line)
        if m2:
            score = float(m2.group(1))
    return times

def frame_stats(f, step=2):
    """YAVG (brightness), YDIF (temporal delta), SATAVG per sampled frame."""
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vf",
             f"select='not(mod(n\\,{step}))',signalstats,metadata=print:file=-",
             "-f", "null", "-"])
    rows, cur = [], {}
    for line in r.stdout.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            if cur:
                rows.append(cur)
            cur = {"t": float(m.group(1))}
        for key in ("YAVG", "YDIF", "SATAVG"):
            m2 = re.search(rf"signalstats\.{key}=([0-9.]+)", line)
            if m2:
                cur[key.lower()] = float(m2.group(1))
    if cur:
        rows.append(cur)
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--scene-th", type=float, default=0.30)
    ap.add_argument("--sheet-prefix", default="sheet")
    ap.add_argument("--max-shots", type=int, default=32)
    a = ap.parse_args()

    os.makedirs("sheets", exist_ok=True)
    dur, w, h, fps = probe(a.file)
    cuts = scene_cuts(a.file, a.scene_th)
    stats = frame_stats(a.file)

    bounds = [0.0] + [t for t, _ in cuts] + [dur]
    bounds = sorted(set(round(b, 2) for b in bounds))
    shots = []
    for i in range(len(bounds) - 1):
        s, e = bounds[i], bounds[i + 1]
        if e - s < 0.28:
            continue
        win = [r for r in stats if s <= r["t"] < e]
        yavg = sum(r.get("yavg", 0) for r in win) / len(win) if win else None
        ydif = sum(r.get("ydif", 0) for r in win) / len(win) if win else None
        ymax = max((r.get("ydif", 0) for r in win), default=None)
        shots.append({
            "n": len(shots) + 1, "start": round(s, 2), "end": round(e, 2),
            "dur": round(e - s, 2),
            "yavg": round(yavg, 1) if yavg else None,
            "motion_mean": round(ydif, 2) if ydif else None,
            "motion_max": round(ymax, 2) if ymax else None,
        })
        if len(shots) >= a.max_shots:
            break

    # keyframes at shot midpoints + tiled contact sheets
    mids = [((s["start"] + s["end"]) / 2) for s in shots]
    frames = []
    for idx, t in enumerate(mids, 1):
        out = f"sheets/{a.sheet_prefix}_{idx:02d}.jpg"
        run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{t:.2f}", "-i", a.file,
             "-frames:v", "1", "-vf", "scale=480:-2", "-q:v", "4", "-y", out])
        if os.path.exists(out) and os.path.getsize(out) > 2000:
            frames.append((idx, t, out))

    sheets = []
    per = 12  # 4x3 grid of 480px frames = 1920x810
    for g in range(0, len(frames), per):
        chunk = frames[g:g + per]
        if not chunk:
            continue
        args = []
        for _, _, p in chunk:
            args += ["-i", p]
        n = len(chunk)
        layout = "4x3" if n > 8 else ("3x2" if n > 4 else "2x2")
        out = f"sheets/{a.sheet_prefix}_CONTACT_{g // per + 1}.jpg"
        run(["ffmpeg", "-hide_banner", "-nostats"] + args +
            ["-filter_complex", f"xstack=inputs={n}:layout=" + "|".join(
                f"{(i % (4 if n > 8 else (3 if n > 4 else 2))) * 480}_{(i // (4 if n > 8 else (3 if n > 4 else 2))) * 270}"
                for i in range(n)) + "[v]", "-map", "[v]", "-q:v", "4", "-y", out])
        sheets.append({"sheet": out, "frames": [(i, round(t, 1)) for i, t, _ in chunk]})

    print(json.dumps({
        "file": a.file, "duration": round(dur, 2), "res": f"{w}x{h}", "fps": fps,
        "scene_threshold": a.scene_th,
        "shot_count": len(shots),
        "cuts_per_min": round(len(shots) / (dur / 60), 2),
        "median_shot_s": round(sorted(s["dur"] for s in shots)[len(shots) // 2], 2) if shots else None,
        "shots": shots,
        "contact_sheets": sheets,
    }, indent=1))


if __name__ == "__main__":
    main()
