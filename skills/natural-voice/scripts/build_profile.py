#!/usr/bin/env python3
"""Build speaker_profile.json from real recordings.
usage: build_profile.py OUT.json NAME=clip.wav[:natural|:read] ...
Each clip needs clip.txt (transcript) next to it. Optional clip.json = whisper.cpp -ojf output (segment timings).
Pauses: ffmpeg silencedetect (-35 dB, >=100 ms), leading/trailing silence dropped.
Pitch: only if librosa imports (run on a host that has it, e.g. the mini's f5env)."""
import json, re, subprocess, sys, statistics as st

def dur(w):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w]).decode())

def silences(w, d_total):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", "silencedetect=noise=-35dB:d=0.1", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    out = []
    for end, dd in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r):
        end, dd = float(end), float(dd)
        if end - dd < 0.15 or end > d_total - 0.15:
            continue  # leading / trailing
        out.append(dd)
    return out

def pitch(w):
    try:
        import librosa, numpy as np
    except Exception:
        return None
    y, sr = librosa.load(w, sr=16000)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=400, sr=sr)
    f = f0[~np.isnan(f0)]
    if len(f) < 20:
        return None
    return dict(median_hz=round(float(np.median(f))), p10_hz=round(float(np.percentile(f, 10))), p90_hz=round(float(np.percentile(f, 90))))

def pct(v, p):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(p * len(v)))], 2) if v else None

FILL = {"um", "uh", "er", "like", "okay", "well"}   # discourse words only; repeats counted separately

def main():
    out, args = sys.argv[1], sys.argv[2:]
    clips, allp = {}, {"natural": [], "read": []}
    tot = {"natural": 0.0, "read": 0.0}
    words = {"natural": 0, "read": 0}
    seg_wpm = {"natural": [], "read": []}
    fills = 0
    pitches = {}
    for a in args:
        name, rest = a.split("=", 1)
        path, _, kind = rest.partition(":")
        kind = kind or "natural"
        txt = open(path[:-4] + ".txt").read()
        ws = re.findall(r"[A-Za-z0-9']+", txt)
        d = dur(path)
        p = silences(path, d)
        sp = d - sum(p)
        c = dict(kind=kind, seconds=round(d, 1), words=len(ws), wpm_overall=round(len(ws) / d * 60),
                 wpm_speaking=round(len(ws) / sp * 60), pauses=len(p))
        try:
            for s in json.load(open(path[:-4] + ".json"))["transcription"]:
                t = s["text"].strip()
                n = len(re.findall(r"[A-Za-z0-9']+", t))
                sec = (s["offsets"]["to"] - s["offsets"]["from"]) / 1000
                if n >= 3 and sec > 0.8:
                    seg_wpm[kind].append(n / sec * 60)
        except Exception:
            pass
        c["pitch"] = pitch(path)
        if c["pitch"]:
            pitches[name] = c["pitch"]
        if kind == "natural":
            fills += sum(1 for x in ws if x.lower() in FILL) + len(re.findall(r"\b(\w+(?: \w+)?),? \1\b", txt.lower()))
        clips[name] = c
        allp[kind] += p
        tot[kind] += d
        words[kind] += len(ws)
    prof = dict(clips=clips, sample_seconds={k: round(v, 1) for k, v in tot.items()},
                note="rough when natural seconds < 60: treat as starting points to tune by listening")
    for k in ("natural", "read"):
        p = allp[k]
        prof[k] = dict(clip_wpm_range=[min(c["wpm_overall"] for c in clips.values() if c["kind"] == k), max(c["wpm_overall"] for c in clips.values() if c["kind"] == k)],
            wpm_overall=round(words[k] / tot[k] * 60) if tot[k] else None,
            pauses=dict(n=len(p), per_minute=round(len(p) / tot[k] * 60, 1) if tot[k] else None,
                        median_s=pct(p, .5), p10_s=pct(p, .1), p90_s=pct(p, .9),
                        short_lt_0_25=sum(x < 0.25 for x in p), mid_0_25_to_0_5=sum(0.25 <= x < 0.5 for x in p),
                        long_ge_0_5=sum(x >= 0.5 for x in p)))
    prof["fillers_and_repeats_per_minute_natural"] = round(fills / tot["natural"] * 60, 1) if tot["natural"] else None
    json.dump(prof, open(out, "w"), indent=1)
    print(json.dumps(prof, indent=1))

main()
