#!/usr/bin/env python3
"""Vision-verify images on disk WITHOUT vision_analyze.

Stack: probe API keys -> Gemini 2.5 Flash full-image analysis (structured JSON) ->
macOS Vision OCR cross-check -> optional zoomed crops for ambiguity.

Edit IMGDIR / EXPECTED / ENV / OUTPUT below, then run (background it; takes minutes).
Stdlib only (python3 here has no pip/requests). Never prints secret values.
"""
import base64, json, os, re, subprocess, sys, urllib.request, urllib.error

IMGDIR = "/path/to/images"                     # dir with the images
ENV = "/path/to/.env"                          # file with GOOGLE_AI_API_KEY=...
OUTPUT = "/tmp/vision_results.json"            # results sink
EXPECTED = {                                   # file -> expected scene
    "image.jpg": "one-sentence expected scene, no text",
}
# Optional zoomed-crop probes for ambiguous regions:
#   (filename, tag, w_frac, h_frac, x_frac, y_frac, question)
CROPS = [
    # ("image.jpg", "laptop_screen", 0.55, 0.45, 0.225, 0.12,
    #  "How many browser tabs are open? Any readable text on screen? Answer concisely."),
]

# --- key loading (no printing of values) ---
def load_keys(path):
    keys = {}
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    keys[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return keys

KEYS = load_keys(ENV)

# --- provider probes: 401 = invalid key, 400 'credit balance' = no credit ---
def probe_openai(key):
    body = {"model": "gpt-4o-mini", "max_tokens": 10, "messages": [{"role": "user", "content": "hi"}]}
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    return _probe(req)

def probe_anthropic(key):
    body = {"model": "claude-3-5-haiku-latest", "max_tokens": 10,
            "messages": [{"role": "user", "content": "hi"}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
    return _probe(req)

def _probe(req):
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return "ok"
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:120]
        if e.code == 401:
            return "invalid_key"
        if "credit balance" in msg:
            return "no_credit"
        return f"http_{e.code}"

# --- Gemini 2.5 Flash ---
PROMPT = (
    "You are verifying an AI-generated illustration. Respond ONLY with valid JSON, no fences, "
    "with exactly these keys: description (2-3 sentences, objective), has_text (bool), "
    "text_samples (list; empty if none), has_watermark (bool), "
    "deformities (list of specific AI artifacts: extra/missing fingers, wrong limb counts, "
    "floating/detached objects, melting/duplicated parts, broken anatomy; empty if none), "
    "scene_match (yes/partial/no), scene_notes. "
    'EXPECTED SCENE: "{expected}". '
    "Be strict about text and pseudo-text. Be strict about hands/fingers and object physics. "
    "Do NOT truncate your JSON; close all braces."
)

def gemini_vision(key, path, expected, max_tokens=4096):
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = {"contents": [{"parts": [
        {"text": PROMPT.format(expected=expected)},
        {"inline_data": {"mime_type": "image/jpeg", "data": b64}},
    ]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": max_tokens,
                             "responseMimeType": "application/json"}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        data = json.loads(r.read().decode())
    cand = data["candidates"][0]
    text = cand["content"]["parts"][0]["text"].strip()
    text = re.sub(r"^```(json)?\s*|\s*```$", "", text, flags=re.S)
    return text, cand.get("finishReason", "?")

# --- macOS Vision OCR (deterministic text arbiter) ---
SWIFT = r'''
import Vision
import AppKit
let path = CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : ""
guard !path.isEmpty, let img = NSImage(contentsOfFile: path),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("ERR: cannot load image"); exit(1)
}
let request = VNRecognizeTextRequest { req, _ in
    guard let obs = req.results as? [VNRecognizedTextObservation] else { return }
    for o in obs { if let t = o.topCandidates(1).first { print(t.string) } }
}
request.recognitionLevel = .accurate
try VNImageRequestHandler(cgImage: cg, options: [:]).perform([request])
'''
with open("/tmp/ocr_check.swift", "w") as f:
    f.write(SWIFT)

def ocr(path):
    res = subprocess.run(["swift", "/tmp/ocr_check.swift", path], capture_output=True, text=True, timeout=300)
    return [l.strip() for l in res.stdout.splitlines() if l.strip()]

def crop(src, out, wf, hf, xf, yf):
    """sips fractional crop: sips -c <ch> <cw> --cropOffset <oy> <ox> src --out dst"""
    iw = int(subprocess.run(["sips", "-g", "pixelWidth", src], capture_output=True, text=True).stdout.split(":")[1])
    ih = int(subprocess.run(["sips", "-g", "pixelHeight", src], capture_output=True, text=True).stdout.split(":")[1])
    cw, ch = int(iw * wf), int(ih * hf)
    ox, oy = int(iw * xf), int(ih * yf)
    subprocess.run(["sips", "-c", str(ch), str(cw), "--cropOffset", str(oy), str(ox), src, "--out", out],
                   capture_output=True, check=True)

# --- main ---
def main():
    gkey = KEYS.get("GOOGLE_AI_API_KEY") or os.environ.get("GEMINI_API_KEY_BACKUP", "")
    if gkey:
        print(f"GOOGLE_AI_API_KEY present (len {len(gkey)}); skipping probes of other providers")
    for name, fn in (("openai", probe_openai), ("anthropic", probe_anthropic)):
        key = KEYS.get({"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}[name], "")
        if key:
            print(f"{name} probe: {fn(key)}")
    if not gkey:
        print("NO working vision key found; check .env"); sys.exit(1)

    results = {}
    for fname, expected in EXPECTED.items():
        path = os.path.join(IMGDIR, fname)
        print(f"=== {fname} ===", flush=True)
        entry = {}
        for attempt in range(3):                      # retry MAX_TOKENS truncation
            raw, fr = gemini_vision(gkey, path, expected)
            entry["finish"] = fr
            if fr == "MAX_TOKENS" and attempt < 2:
                print("truncated, retrying", flush=True); continue
            entry["vision"] = raw
            print("GEMINI:", raw, flush=True)
            break
        try:
            o = ocr(path)
            entry["ocr"] = o
            print("OCR:", o if o else "(none)", flush=True)
        except Exception as e:
            entry["ocr_error"] = str(e)
        results[fname] = entry

    for fname, tag, wf, hf, xf, yf, q in CROPS:       # zoomed-crop probes
        out = f"/tmp/crop_{tag}.jpg"
        try:
            crop(os.path.join(IMGDIR, fname), out, wf, hf, xf, yf)
            o = ocr(out)
            g, _ = gemini_vision(gkey, out, q, max_tokens=800)
            results.setdefault(fname, {})[f"crop_{tag}"] = {"ocr": o, "gemini": g}
            print(f"crop {tag}: OCR={o or '(none)'} GEMINI={g}", flush=True)
        except Exception as e:
            print(f"crop {tag} error: {e}", flush=True)

    with open(OUTPUT, "w") as f:
        json.dump(results, f, indent=2)
    print(f"SAVED {OUTPUT}")

if __name__ == "__main__":
    main()
