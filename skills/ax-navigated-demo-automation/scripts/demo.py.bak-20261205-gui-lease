#!/usr/bin/env python3
"""Narrated native-app demo runner.

Plan-first: plan.json lists one entry per beat (say + target + click). Each
target is named by its accessibility role/name, never by pixel coordinates, so
a re-take needs no screenshots and no model in the loop.

usage:
  demo.py plan.json --app "FileMaker Pro" --backend cua --dry
  demo.py plan.json --app "FileMaker Pro" --backend cua --record
  demo.py plan.json --app FileMaker --backend osascript --record   # needs Automation grant

backends
  cua        cua-driver AX tree (works where System Events is not authorized)
  osascript  System Events AX (needs the Automation/Accessibility grant)

plan entry
  {"say": "line to speak", "target": {"role": "AXButton", "name": "OK"},
   "click": true, "after": 0.6}
  target may also be {"xy": [x, y]} for things with no AX element, and
  {"window": "Manage Database"} to select the window to search.

steps that are not in plan.json
  --list-devices   print avfoundation devices and the screen index chosen
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVER = "/Applications/CuaDriver.app/Contents/MacOS/cua-driver"
MOVERS = ["/Users/Shared/odin/smooth_move", os.path.expanduser("~/Movies/work-demo/glide")]
KOKORO_HOST = os.environ.get("KOKORO_HOST", "mini")
KOKORO_PORT = os.environ.get("KOKORO_PORT", "8880")   # legacy, not used by default
MAX_PORT = os.environ.get("MAX_VOICE_PORT", "8881")       # Max's own cloned voice (F5) on the mini


def arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


# ---------------------------------------------------------------- screen device
def screen_device():
    """avfoundation device string for the main display.

    Device 0 is often the FaceTime camera; -i 0:none then records the camera and
    shows a camera-permission prompt. Always pick a 'Capture screen' entry.
    """
    out = run(["ffmpeg", "-hide_banner", "-f", "avfoundation",
               "-list_devices", "true", "-i", ""]).stderr
    for line in out.splitlines():
        m = re.search(r"\[(\d+)\]\s+Capture screen (\d+)", line)
        if m:
            return f"{m.group(1)}:none"
    return "1:none"


# ---------------------------------------------------------------------- speech
def tts_max(text, path, voice=None):
    """Max's cloned voice (the ONLY narration voice allowed; never Kokoro/Michael)."""
    body = json.dumps({"input": text, "ref": "C1_script1_s1", "natural": True, "fillers": 0, "speed": 0.9})
    with open(path, "wb") as fh:
        p = subprocess.run(["ssh", "-o", "ConnectTimeout=8", KOKORO_HOST,
            f"curl -s -m 600 http://127.0.0.1:{MAX_PORT}/v1/audio/speech -H 'Content-Type: application/json' --data-binary @-"],
            input=body.encode(), stdout=fh, stderr=subprocess.PIPE, timeout=660)
    if p.returncode or os.path.getsize(path) < 1000:
        sys.exit(f"max voice tts failed: {p.stderr[-300:]!r}")


def tts_kokoro(text, path, voice):
    body = json.dumps({"model": "kokoro", "voice": voice, "input": text,
                       "response_format": "wav"})
    p = subprocess.run(
        ["ssh", "-o", "ConnectTimeout=8", KOKORO_HOST,
         f"curl -s -m 120 http://127.0.0.1:{KOKORO_PORT}/v1/audio/speech "
         f"-H 'Content-Type: application/json' --data-binary @- -o /tmp/k.wav "
         f"&& base64 /tmp/k.wav | tr -d '\\n'"],
        input=body, capture_output=True, text=True, timeout=180)
    blob = (p.stdout or "").strip()
    if not blob:
        sys.exit(f"kokoro tts failed: {p.stderr[-300:]}")
    import base64
    with open(path, "wb") as fh:
        fh.write(base64.b64decode(blob))


def tts_local(text, path, voice):
    subprocess.run(["say", "-v", voice, "-o", path,
                    "--data-format=LEI16@48000", text], check=True)


def speak(text, path, engine, voice):
    if engine == "max":
        tts_max(text, path)
    elif engine == "kokoro":
        sys.exit("Kokoro/Michael voice is disabled by Max (2026-11-01). Use --tts max.")
    else:
        tts_local(text, path, voice)
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", path]).stdout.strip() or 0)


# ------------------------------------------------------------------- AX lookup
def windows_of(app):
    p = run([DRIVER, "call", "list_windows", "{}"])
    try:
        data = json.loads(p.stdout).get("windows") or []
    except Exception:
        return []
    return [w for w in data if app.lower() in (w.get("app_name") or "").lower()]


def ax_center_cua(target, app):
    """Center of the matching AX element, via the driver's AX tree."""
    wins = windows_of(app)
    pick = None
    for w in wins:
        if target.get("window") and target["window"].lower() in (w.get("title") or "").lower():
            pick = w
            break
    if pick is None:
        pool = [w for w in wins if w.get("is_on_screen")] or wins
        pick = pool[0] if pool else None
    if pick is None:
        raise RuntimeError(f"no window for {app}")
    # A minimized window has no AX tree. bring_to_front does not un-minimize it;
    # the Window menu item with the window's own title does.
    if not pick.get("is_on_screen"):
        run([DRIVER, "call", "bring_to_front",
             json.dumps({"pid": pick["pid"], "window_id": pick["window_id"]})])
        run([DRIVER, "call", "invoke_menu",
             json.dumps({"pid": pick["pid"], "window_id": pick["window_id"],
                         "path": ["Window", pick.get("title") or app]})])
        time.sleep(0.9)
        again = [w for w in windows_of(app) if w.get("is_on_screen")]
        pick = (again or [pick])[0]
    raw = run([DRIVER, "call", "get_window_state",
               json.dumps({"pid": pick["pid"], "window_id": pick["window_id"],
                           "max_elements": 400})]).stdout
    try:
        state = json.loads(raw)
    except Exception:
        state = json.loads(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", raw), strict=False)
    want_name = (target.get("name") or "").lower()
    want_role = (target.get("role") or "").upper()
    for el in state.get("elements") or []:
        name = (el.get("label") or el.get("title") or el.get("value") or "")
        if want_name and want_name not in str(name).lower():
            continue
        if want_role and (el.get("role") or "").upper() != want_role:
            continue
        # the driver reports element geometry as "frame": {x, y, w, h};
        # windows use "bounds": {x, y, width, height}. Accept both.
        b = el.get("frame") or el.get("bounds") or {}
        w, h = b.get("w", b.get("width")), b.get("h", b.get("height"))
        if None not in (b.get("x"), b.get("y"), w, h):
            return b["x"] + w / 2, b["y"] + h / 2
    raise RuntimeError(
        f"AX element not found: {target} "
        f"(window {pick.get('window_id')} on_screen={pick.get('is_on_screen')} "
        f"elements={len(state.get('elements') or [])})")


def ax_center_osascript(target, app):
    expr = target.get("expr") or (
        f'first button whose name is "{target["name"]}" of window 1')
    script = (f'tell application "System Events" to tell process "{app}"\n'
              f' set e to {expr}\n set p to position of e\n set z to size of e\n'
              f' return ((item 1 of p) + (item 1 of z) / 2) & "," & ((item 2 of p) + (item 2 of z) / 2)\n'
              f'end tell')
    for _ in range(20):
        r = run(["osascript", "-e", script])
        if r.returncode == 0:
            n = re.findall(r"-?\d+(?:\.\d+)?", r.stdout)
            return float(n[0]), float(n[1])
        time.sleep(0.15)
    raise RuntimeError(f"AX lookup failed: {target} :: {r.stderr.strip()[:160]}")


# ----------------------------------------------------------------------- glide
def glide_to(x, y, click, mover):
    """Two movers, two contracts: smooth_move streams points on stdin, glide
    takes a target as positional args and clicks itself."""
    if mover and mover.endswith("smooth_move"):
        subprocess.run([mover, "0.012"], input=f"{int(x)} {int(y)}\n",
                       text=True, capture_output=True, timeout=20)
        if click:
            run([DRIVER, "call", "click", json.dumps({"x": int(x), "y": int(y)})])
        return
    if mover:
        subprocess.run([mover, str(int(x)), str(int(y)), "700", "700",
                        "1" if click else "0"], capture_output=True)
        return
    run([DRIVER, "call", "move_cursor", json.dumps({"scope": "desktop",
                                                   "x": int(x), "y": int(y)})])
    if click:
        run([DRIVER, "call", "click", json.dumps({"x": int(x), "y": int(y)})])


def find_mover():
    for m in MOVERS:
        if os.path.exists(m):
            return m
    return None


# ---------------------------------------------------------------------- record
def record_crop(app):
    """Window bounds, so the take is cropped to the app and nothing else."""
    wins = [w for w in windows_of(app) if w.get("is_on_screen")]
    if not wins:
        return None
    b = wins[0].get("bounds") or {}
    if not all(k in b for k in ("width", "height")):
        return None
    w, h = int(b["width"]) - int(b["width"]) % 2, int(b["height"]) - int(b["height"]) % 2
    return f"crop={w}:{h}:0:0"


# ------------------------------------------------------------------------- main
def main():
    plan_path = sys.argv[1]
    app = arg("--app", "FileMaker Pro")
    backend = arg("--backend", "cua")
    engine = arg("--tts", "max")
    voice = arg("--voice", "max")
    out_dir = arg("--outdir", os.path.join(HERE, "out"))
    dry = "--dry" in sys.argv
    rec_flag = "--record" in sys.argv
    plan = json.load(open(plan_path))
    os.makedirs(out_dir, exist_ok=True)

    if "--list-devices" in sys.argv:
        print("screen device:", screen_device())
        return

    lip = {"cua": ax_center_cua, "osascript": ax_center_osascript}[backend]

    # 1. speech first: durations drive the pacing.
    # Kokoro listens on the mini's loopback only, so a remote demo box gets
    # clips generated here and shipped, rather than reaching for the TTS host.
    clips_dir = arg("--clips")
    clips = []
    for i, st in enumerate(plan):
        path = os.path.join(clips_dir or out_dir, f"line{i}.wav")
        if clips_dir:
            dur = float(run(["ffprobe", "-v", "error", "-show_entries",
                             "format=duration", "-of", "csv=p=0", path]).stdout.strip() or 0)
            if not dur:
                sys.exit(f"missing prebuilt clip: {path}")
        else:
            dur = speak(st["say"], path, engine, voice)
        clips.append((path, dur))
        print(f"tts {i}: {dur:5.2f}s  {st['say'][:56]}")

    # 2. act
    subprocess.run(["osascript", "-e", f'tell application "{app}" to activate'],
                   capture_output=True)
    time.sleep(1.0)
    rec = None
    if rec_flag and not dry:
        crop = record_crop(app)
        raw = os.path.join(out_dir, "raw.mov")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "avfoundation",
               "-capture_cursor", "1", "-framerate", "30", "-pix_fmt", "nv12",
               "-i", screen_device(), "-c:v", "h264_videotoolbox", "-b:v", "16M", raw]
        rec = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        time.sleep(1.5)
    lead = 1.5

    mover = find_mover()
    t0 = time.time()
    log = []
    for i, st in enumerate(plan):
        start = time.time() - t0
        log.append({"i": i, "t": round(start, 3), "say": st["say"]})
        tgt = st.get("target")
        if tgt:
            if "xy" in tgt:
                x, y = tgt["xy"]
            else:
                x, y = lip(tgt, app)
            glide_to(x, y, bool(st.get("click")), mover)
            print(f"  -> {st['say'][:28]!r} at ({x:.0f},{y:.0f})")
        spent = time.time() - t0 - start
        time.sleep(max(0.0, clips[i][1] - spent) + st.get("after", 0.6))
        print(f"{start:6.2f}s  step {i}: {st['say'][:50]}")

    time.sleep(1.0)
    json.dump(log, open(os.path.join(out_dir, "actions.json"), "w"), indent=1)

    if rec:
        rec.send_signal(2)
        rec.wait(timeout=20)
        ins, flt = [], []
        for k, e in enumerate(log):
            ins += ["-i", clips[k][0]]
            ms = int((e["t"] + lead) * 1000)
            flt.append(f"[{k+1}:a]loudnorm=I=-16:TP=-1.5:LRA=11,"
                       f"aresample=48000,adelay={ms}|{ms}[a{k}]")
        crop = record_crop(app)
        if crop:
            flt.append(f"[0:v]{crop}[vout]")
        mix = "".join(f"[a{k}]" for k in range(len(log))) + (
            f"amix=inputs={len(log)}:normalize=0,aformat=channel_layouts=stereo[aout]")
        demo = os.path.join(out_dir, "demo.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i",
                        os.path.join(out_dir, "raw.mov"), *ins,
                        "-filter_complex", ";".join(flt + [mix]),
                        "-map", "[vout]" if crop else "0:v", "-map", "[aout]",
                        "-c:v", "libx264", "-crf", "18", "-preset", "fast",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-ar", "48000", "-shortest", demo], check=True)
        # postflight: a demo with silent or missing audio is a failed take
        vol = run(["ffmpeg", "-nostats", "-i", demo, "-map", "0:a",
                   "-af", "volumedetect", "-f", "null", "-"]).stderr
        mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", vol)
        print("mean volume:", mean.group(1) if mean else "MISSING")
        if not mean or float(mean.group(1)) < -30:
            print("WARNING: narration is silent or near-silent")
        print("wrote", demo)
    print(f"total {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
