#!/usr/bin/env python3
"""segments JSON -> rendered, concatenated, loudness-normalised audio.  Stdlib + ffmpeg only.

usage: render_segments.py SEGMENTS.json OUTDIR --engine kokoro|f5 [--name round2] [--url URL] [--voice af_heart]
         [--base-speed 1.0] [--lexicon lex.json] [--no-post] [--wait-health SECONDS]
Segment: {id, text, delivery, relative_speed, pause_after_ms[, ref]}
Engines (adapters below):
  f5     POST {url}/v1/audio/speech  (Max-voice server_8891.py, default http://127.0.0.1:8891). delivery -> ref clip,
         base speed 0.9 x relative_speed. The server runs the Whisper gate and up to 3 seeds itself.
  kokoro POST {url}/v1/audio/speech  (Kokoro-FastAPI, default http://100.121.158.120:8882 (mini tailnet; 8880 local server retired 2026-12-05)). voice + speed = base x relative_speed.
  kokoro-local  in-process kokoro-onnx (venv ~/.cache/natural-voice/venv, model + voices in that folder; --model/--voices override).
Resumable: finished segment wavs are kept in OUTDIR/segs. Writes OUTDIR/<name>.wav, <name>.mp3, plan.json, DONE (bad=N).
"""
import argparse, hashlib, json, os, subprocess, sys, time, urllib.request, wave

FFMPEG = os.environ.get("FFMPEG", "ffmpeg" if subprocess.call(["which", "ffmpeg"], stdout=subprocess.DEVNULL) == 0 else "/opt/homebrew/bin/ffmpeg")
SR = 24000
DELIVERY_REF = {"natural": "B_freetalk", "walkthrough": "D_memo", "steady": "C1_script1_s1", "bright": "E1_energetic"}
F5_BASE_SPEED = 0.9

def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)

def post(url, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=timeout).read()

def ff(*args):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args], check=True)

def wav_seconds(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()

# ---- adapters: return raw audio bytes for one segment ----
def adapt_f5(seg, a):
    ref = seg.get("ref") or DELIVERY_REF.get(seg.get("delivery", "walkthrough"), "D_memo")
    speed = round(F5_BASE_SPEED * a.base_speed * float(seg.get("relative_speed", 1.0)), 3)
    return post(a.url + "/v1/audio/speech", {"input": seg["text"], "ref": ref, "natural": True, "fillers": 0, "speed": speed, "gate": True}, 600), dict(ref=ref, speed=speed)

def adapt_kokoro(seg, a):
    text = seg["text"]
    for k, v in (a.lexicon or {}).items():
        text = text.replace(k, v)
    speed = round(a.base_speed * float(seg.get("relative_speed", 1.0)), 3)
    return post(a.url + "/v1/audio/speech", {"model": "kokoro", "input": text, "voice": a.voice, "speed": speed, "response_format": "wav"}, 300), dict(voice=a.voice, speed=speed)

_KOK = {}
def adapt_kokoro_local(seg, a):
    """in-process kokoro-onnx (onnxruntime, no torch, no server). Run with the venv python: ~/.cache/natural-voice/venv/bin/python."""
    import io, soundfile as sf
    if "k" not in _KOK:
        from kokoro_onnx import Kokoro
        d = os.path.expanduser("~/.cache/natural-voice")
        _KOK["k"] = Kokoro(a.model or f"{d}/kokoro-v1.0.onnx", a.voices or f"{d}/voices-v1.0.bin")
    text = seg["text"]
    for k, v in (a.lexicon or {}).items():
        text = text.replace(k, v)
    speed = round(a.base_speed * float(seg.get("relative_speed", 1.0)), 3)
    samples, sr = _KOK["k"].create(text, voice=a.voice, speed=speed, lang="en-us")
    buf = io.BytesIO(); sf.write(buf, samples, sr, format="WAV", subtype="PCM_16")
    return buf.getvalue(), dict(voice=a.voice, speed=speed)

ADAPT = {"f5": adapt_f5, "kokoro": adapt_kokoro, "kokoro-local": adapt_kokoro_local}

def clean(raw, out):
    """trim leading/trailing silence already in the clip, 10 ms boundary fades, mono 24 kHz pcm."""
    tmp = out + ".raw"
    open(tmp, "wb").write(raw)
    ff("-i", tmp, "-ar", str(SR), "-ac", "1",
       "-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,"
              "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,"
              "afade=t=in:d=0.01,areverse,afade=t=in:d=0.01,areverse", "-c:a", "pcm_s16le", out)
    os.remove(tmp)

def silence(ms, path):
    ff("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{ms / 1000:.3f}", "-c:a", "pcm_s16le", path)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("segments"); ap.add_argument("outdir")
    ap.add_argument("--engine", required=True, choices=list(ADAPT))
    ap.add_argument("--name", default="round2"); ap.add_argument("--url")
    ap.add_argument("--voice", default="af_heart"); ap.add_argument("--base-speed", type=float, default=1.0)
    ap.add_argument("--model"); ap.add_argument("--voices"); ap.add_argument("--lexicon"); ap.add_argument("--no-post", action="store_true"); ap.add_argument("--wait-health", type=int, default=0)
    a = ap.parse_args()
    a.url = (a.url or {"f5": "http://127.0.0.1:8891", "kokoro": "http://100.121.158.120:8882", "kokoro-local": ""}[a.engine]).rstrip("/")
    a.lexicon = json.load(open(a.lexicon)) if a.lexicon else None
    segs = json.load(open(a.segments))["segments"]
    a.outdir = os.path.abspath(a.outdir)
    sd = f"{a.outdir}/segs"; os.makedirs(sd, exist_ok=True)
    if a.wait_health:
        end = time.time() + a.wait_health
        hp = "/health" if a.engine == "f5" else "/health"
        while True:
            try: urllib.request.urlopen(a.url + hp, timeout=5); break
            except Exception:
                if time.time() > end:
                    open(f"{a.outdir}/DONE", "w").write("bad=99 server never came up\n"); sys.exit(1)
                time.sleep(10)
    bad, plan = 0, []
    for i, s in enumerate(segs):
        key = hashlib.sha1(f"{a.engine}|{a.voice}|{a.base_speed}|{s['text']}|{s.get('delivery')}|{s.get('relative_speed')}".encode()).hexdigest()[:10]
        w = f"{sd}/{s['id']}_{key}.wav"
        meta = {}
        if not (os.path.exists(w) and os.path.getsize(w) > 1000):
            for n in range(3):
                t0 = time.time()
                try:
                    raw, meta = ADAPT[a.engine](s, a)
                    if raw[:4] != b"RIFF" or len(raw) < 1000: raise RuntimeError("bad audio")
                    clean(raw, w + ".part.wav"); os.replace(w + ".part.wav", w)
                    log(f"[{s['id']}] ok {time.time()-t0:.0f}s try{n} {meta}"); break
                except Exception as e:
                    log(f"[{s['id']}] try{n} failed {type(e).__name__}: {e}")
            else:
                bad += 1; log(f"[{s['id']}] FAILED"); continue
        plan.append(dict(id=s["id"], line=s.get("line"), file=w, words=len(s["text"].split()), seconds=round(wav_seconds(w), 3),
                         pause_after_ms=int(s.get("pause_after_ms", 0)), delivery=s.get("delivery"), **meta))
    # concatenate with planned pauses
    lst = []
    for i, p in enumerate(plan):
        lst.append(p["file"])
        if p["pause_after_ms"] > 0 and i < len(plan) - 1:
            sp = f"{sd}/sil_{p['pause_after_ms']}.wav"
            if not os.path.exists(sp): silence(p["pause_after_ms"], sp)
            lst.append(sp)
    with open(f"{a.outdir}/concat.txt", "w") as f:
        f.writelines(f"file '{x}'\n" for x in lst)
    raw_wav = f"{a.outdir}/{a.name}.raw.wav"
    ff("-f", "concat", "-safe", "0", "-i", f"{a.outdir}/concat.txt", "-c:a", "pcm_s16le", raw_wav)
    final = f"{a.outdir}/{a.name}.wav"
    if a.no_post:
        os.replace(raw_wav, final)
    else:  # light post: high-pass 70 Hz, gentle 2:1 compression, -16 LUFS, true peak under -1 dBTP. No denoise, no pitch shift.
        ff("-i", raw_wav, "-af", "highpass=f=70,acompressor=threshold=-24dB:ratio=2:attack=20:release=250:makeup=2,"
           "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", final)
    ff("-i", final, "-c:a", "libmp3lame", "-b:a", "128k", f"{a.outdir}/{a.name}.mp3")
    json.dump(dict(engine=a.engine, voice=a.voice if a.engine.startswith("kokoro") else None, base_speed=a.base_speed, segments=plan), open(f"{a.outdir}/plan.json", "w"), indent=1)
    open(f"{a.outdir}/DONE", "w").write(f"bad={bad}\n"); log(f"DONE bad={bad}")

main()
