#!/usr/bin/env python3
"""Speech-style measurements for one track. Needs ffmpeg and a whisper-cli word json.
  whisper-cli -m ggml-base.en.bin -f track16k.wav -ml 1 -sow -oj -of NAME_words -np
  style_metrics.py AUDIO.wav NAME_words.json [--rel 20] [--max-seconds N]
Pauses: 20 ms frames more than --rel dB (20) under the track's own p90 level, run >= 100 ms, inner only. Works for quiet room noise as well as digital silence.
'speaking' time = duration minus inner pauses >= 0.25 s. Windows are 15 s. Sentences come from whisper punctuation (a proxy).
Prints JSON; keeps measurements and a few short phrases, never the transcript."""
import argparse, collections, json, re, statistics as st, subprocess, sys

ap = argparse.ArgumentParser(); ap.add_argument("audio"); ap.add_argument("words"); ap.add_argument("--rel", type=float, default=20)
ap.add_argument("--max-seconds", type=float, default=0)
a = ap.parse_args()

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

D = dur(a.audio)
if a.max_seconds: D = min(D, a.max_seconds)
import numpy as np  # run with ~/.cache/natural-voice/venv/bin/python
raw = subprocess.run(["ffmpeg", "-v", "error", "-t", str(D), "-i", a.audio, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
nf = len(x) // 320
db = 20 * np.log10(np.sqrt((x[:nf * 320].reshape(nf, 320) ** 2).mean(1)) + 1e-9)
thr = float(np.percentile(db, 90)) - a.rel  # pause = 20 ms frames more than --rel dB under the track's p90 level, >= 100 ms
below = db < thr
sil, i = [], 0
while i < nf:
    if below[i]:
        j = i
        while j < nf and below[j]: j += 1
        if j - i >= 5: sil.append((i * 0.02, j * 0.02))
        i = j
    else: i += 1
sil = [(s_, e_) for s_, e_ in sil if s_ > 0.2 and e_ < D - 0.2]
pauses = [e - s for s, e in sil]

words = []  # (start, text)
for t in json.load(open(a.words))["transcription"]:
    w = t["text"].strip()
    if w and re.search(r"[A-Za-z0-9]", w) and not w.startswith("["):
        words.append((t["offsets"]["from"] / 1000, w))
words = [x for x in words if x[0] < D]
n = len(words)
long_sil = [(s, e) for s, e in sil if e - s >= 0.25]
speak_t = D - sum(e - s for s, e in long_sil)

def sil_in(b, e):
    return sum(max(0, min(e, y) - max(b, x)) for x, y in long_sil)

win = []
b = 0.0
while b + 15 <= D + 1e-6:
    cnt = sum(1 for t, _ in words if b <= t < b + 15)
    sp = 15 - sil_in(b, b + 15)
    if sp > 3: win.append(cnt / sp * 60)
    b += 15

def pct(v, q):
    v = sorted(v); return round(v[min(len(v) - 1, int(q * len(v)))], 2) if v else None

# sentences from punctuation
sents, cur = [], []
for _, w in words:
    cur.append(w)
    if re.search(r"[.?!]$", w): sents.append(cur); cur = []
if cur: sents.append(cur)
sl = [len(s) for s in sents]
norm = lambda w: re.sub(r"[^a-z']", "", w.lower())
openers = collections.Counter(norm(s[0]) for s in sents if s)
openers2 = collections.Counter(" ".join(norm(x) for x in s[:2]) for s in sents if len(s) > 1)
allw = [norm(w) for _, w in words]
contr = sum(1 for w in allw if "'" in w)
trans = {k: sum(1 for w in allw if w == k) for k in ["so", "now", "then", "okay", "alright", "first", "next", "but", "and", "because", "here", "just", "actually", "right"]}
fill = sum(1 for w in allw if w in ("um", "uh", "er", "erm", "hmm", "ah"))
out = dict(duration_s=round(D, 1), words=n, wpm_overall=round(n / D * 60), wpm_speaking=round(n / speak_t * 60),
           wpm_window15=dict(n=len(win), mean=round(st.mean(win)) if win else None, sd=round(st.pstdev(win)) if win else None, min=round(min(win)) if win else None, max=round(max(win)) if win else None),
           pauses=dict(n=len(pauses), per_min=round(len(pauses) / D * 60, 1), median_s=pct(pauses, .5), p90_s=pct(pauses, .9),
                       gt_0_7=sum(1 for p in pauses if p > 0.7), share_gt_0_7=round(sum(1 for p in pauses if p > 0.7) / len(pauses), 3) if pauses else None,
                       lt_0_25=sum(1 for p in pauses if p < .25), s0_25_0_5=sum(1 for p in pauses if .25 <= p < .5), s0_5_1=sum(1 for p in pauses if .5 <= p < 1), ge_1=sum(1 for p in pauses if p >= 1)),
           sentences=dict(n=len(sl), median_words=st.median(sl) if sl else None, mean_words=round(st.mean(sl), 1) if sl else None, p90_words=pct(sl, .9),
                          share_le_8=round(sum(1 for x in sl if x <= 8) / len(sl), 2) if sl else None, share_ge_20=round(sum(1 for x in sl if x >= 20) / len(sl), 2) if sl else None),
           openers_top=openers.most_common(8), openers2_top=openers2.most_common(6),
           transition_word_counts={k: v for k, v in trans.items() if v},
           contraction_rate=round(contr / n, 3) if n else None, fillers_per_min=round(fill / D * 60, 1), fillers_note="whisper base.en often drops um/uh; treat as a floor")
print(json.dumps(out, indent=1))
