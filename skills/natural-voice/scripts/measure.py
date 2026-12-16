#!/usr/bin/env python3
"""Objective numbers for a narration track.  Stdlib + ffmpeg.
usage: measure.py AUDIO [--plan plan.json | --lines practice_timeline.jsonl] [--gap 1.5]
  --plan   : words per line from render plan.json (lines = segments grouped by `line`)
  --lines  : round-1 style, one text per line in a jsonl; lines are found as speech runs separated by silences >= --gap s
Reports: duration, overall wpm, per-line wpm mean/sd, pause histogram (silencedetect -35 dB, >=100 ms, inner pauses only),
integrated loudness (LUFS) and true peak. These are measurements, not a naturalness verdict."""
import argparse, json, re, statistics as st, subprocess, collections

def run(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

def sil(p, d):
    r = run(["-i", p, "-af", f"silencedetect=noise=-35dB:d={d}", "-f", "null", "-"])
    return [(float(e) - float(l), float(e)) for e, l in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r)]  # (start, end)

def pct(v, q):
    v = sorted(v); return round(v[min(len(v) - 1, int(q * len(v)))], 2) if v else None

ap = argparse.ArgumentParser(); ap.add_argument("audio"); ap.add_argument("--plan"); ap.add_argument("--lines"); ap.add_argument("--gap", type=float, default=1.5)
a = ap.parse_args()
D = dur(a.audio)
s = sil(a.audio, 0.1)
inner = [(st_, en) for st_, en in s if st_ > 0.2 and en < D - 0.2]
pauses = [en - st_ for st_, en in inner]
out = dict(duration_s=round(D, 1))
words_per_line, secs_per_line = [], []
if a.plan:
    pl = json.load(open(a.plan))["segments"]
    g = collections.OrderedDict()
    for p in pl:
        g.setdefault(p["line"], []).append(p)
    for _, ps in g.items():
        w = sum(p["words"] for p in ps)
        t = sum(p["seconds"] for p in ps) + sum(p["pause_after_ms"] for p in ps[:-1]) / 1000
        words_per_line.append(w); secs_per_line.append(t)
    total_words = sum(p["words"] for p in pl)
elif a.lines:
    texts = [json.loads(l)["text"] for l in open(a.lines)]
    gaps = [(st_, en) for st_, en in sil(a.audio, a.gap) if st_ > 0.2 and en < D - 0.2]
    edges = [0.0] + [x for g_ in gaps for x in g_] + [D]
    runs = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    out["runs_found"] = len(runs); out["lines_expected"] = len(texts)
    if len(runs) == len(texts):
        for t, (b, e) in zip(texts, runs):
            words_per_line.append(len(t.split())); secs_per_line.append(e - b)
    total_words = sum(len(t.split()) for t in texts)
else:
    total_words = None
if total_words:
    out["words"] = total_words
    out["wpm_overall_incl_all_silence"] = round(total_words / D * 60)
if words_per_line:
    w = [wl / sl * 60 for wl, sl in zip(words_per_line, secs_per_line)]
    out["line_wpm"] = dict(n=len(w), mean=round(st.mean(w)), sd=round(st.pstdev(w)), min=round(min(w)), max=round(max(w)))
# pause distribution over inner silences >= 100 ms; gaps >= 1.5 s counted apart (between lines / video action in round 1)
short = [p for p in pauses if p < 0.25]; mid = [p for p in pauses if 0.25 <= p < 0.5]; sent = [p for p in pauses if 0.5 <= p < 1.0]; lng = [p for p in pauses if 1.0 <= p < 1.5]; big = [p for p in pauses if p >= 1.5]
out["pauses"] = dict(n=len(pauses), lt_0_25=len(short), s0_25_to_0_5=len(mid), s0_5_to_1=len(sent), s1_to_1_5=len(lng), ge_1_5=len(big),
                     median_s=pct(pauses, .5), p90_s=pct(pauses, .9), max_s=round(max(pauses), 2) if pauses else None)
r = run(["-i", a.audio, "-af", "loudnorm=I=-16:TP=-1.5:print_format=json", "-f", "null", "-"])
j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
out["loudness"] = dict(integrated_lufs=float(j["input_i"]), true_peak_dbtp=float(j["input_tp"]), lra=float(j["input_lra"]))
print(json.dumps(out, indent=1))
