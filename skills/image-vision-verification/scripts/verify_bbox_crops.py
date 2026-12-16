#!/usr/bin/env python3
"""Bbox-guided verifier for REGENERATED images (composition shifts between attempts).

Stack (all proven 2026-08-16 on the section-skipped-tools attempt-3 PASS):
  1. Full-image Gemini structured pass (scene, icon enumeration, literal-tools bool,
     greyed icon, cursor, text/watermark/deformities, scene_match).
  2. Gemini normalized-bbox request for the screen + the object row of interest
     (max_tokens 2048+ — 512/1024 truncate the bbox JSON mid-array; a generic ask can
     return `toolbar_bbox: null`, so NAME the exact objects in ROW_NAMER).
  3. Two zoomed crops derived from the bbox (sips fractional crop, upscaled ~1800px):
     row-wide (inflated) and row-tight. Tolerant bbox parse: strict JSON, else regex
     for the first [x0,y0,x1,y1] array.
  4. Targeted icon-enumeration probe per crop + desk/foreground probe (relocated
     forbidden content can hide outside the screen).
  5. macOS Vision OCR (accurate) on full image + crops — text arbiter.
  6. Skeptical text re-prompt on the tight crop — inconsistent reads across zooms
     ("92%" vs "10%") + OCR zero = hallucination; skeptical pass must return exact
     transcription with OCR hit to count as text.

Edit IMG / ENV / EXPECTED / ROW_NAMER / OUTPUT, then run (background it; takes minutes).
Stdlib only — python3 here has no pip.
"""
import base64, json, os, re, subprocess, sys, urllib.request, urllib.error

IMG = "/path/to/regenerated.jpg"           # image under verification
ENV = "/path/to/.env"                      # GOOGLE_AI_API_KEY=...
EXPECTED = "one-sentence expected scene, no text"
ROW_NAMER = "the row of four colored geometric icons"   # name the exact objects to bound
OUTPUT = "/tmp/verify_regenerated.json"
DESK_FRAC = (0.50, 0.28, 0.25, 0.70)       # desk/foreground crop: wf, hf, xf, yf (below screen)

# --- key loading (never print values) ---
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

def gemini_vision(key, path, prompt, max_tokens=4096):
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = {"contents": [{"parts": [
        {"text": prompt},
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
request.usesLanguageCorrection = true
try VNImageRequestHandler(cgImage: cg, options: [:]).perform([request])
'''
with open("/tmp/ocr_check.swift", "w") as f:
    f.write(SWIFT)

def ocr(path):
    res = subprocess.run(["swift", "/tmp/ocr_check.swift", path], capture_output=True, text=True, timeout=300)
    if res.returncode != 0:
        return ["ERR: " + res.stderr.strip()[:200]]
    return [l.strip() for l in res.stdout.splitlines() if l.strip()]

def crop_up(src, out, wf, hf, xf, yf, min_w=1800):
    """sips fractional crop + upscale to ~min_w wide."""
    iw = int(subprocess.run(["sips", "-g", "pixelWidth", src], capture_output=True, text=True).stdout.split(":")[1])
    ih = int(subprocess.run(["sips", "-g", "pixelHeight", src], capture_output=True, text=True).stdout.split(":")[1])
    cw, ch = int(iw * wf), int(ih * hf)
    ox, oy = int(iw * xf), int(ih * yf)
    subprocess.run(["sips", "-c", str(ch), str(cw), "--cropOffset", str(oy), str(ox), src, "--out", out],
                   capture_output=True, check=True)
    iw2 = int(subprocess.run(["sips", "-g", "pixelWidth", out], capture_output=True, text=True).stdout.split(":")[1])
    if iw2 < min_w:
        newh = int(min_w * ch / cw)
        subprocess.run(["sips", "-z", str(newh), str(min_w), out], capture_output=True, check=True)
    return out

def parse_bbox(raw):
    """Tolerant bbox parse: strict JSON first, else regex first [x0,y0,x1,y1] array."""
    try:
        return json.loads(raw)
    except Exception:
        m = re.search(r"\[\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*\]", raw)
        if m:
            return {"screen_bbox": [float(m.group(i)) for i in range(1, 5)]}
        return None

# --- prompts ---
FULL_PROMPT = (
    "You are verifying an AI-generated editorial illustration. Respond ONLY with valid JSON, no fences, "
    "exactly these keys: scene_description (2-3 sentences, objective), laptop_screen_visible (bool), "
    "toolbar_visible (bool), toolbar_icon_count (int), "
    "icons_left_to_right (list of strings; for EACH icon on the screen toolbar describe its shape and what it "
    "depicts, with colors; if any depicts an OBJECT say so explicitly), "
    "any_icon_depicts_physical_hand_tool (bool; TRUE if ANY icon literally depicts a wrench, hammer, screwdriver "
    "or other physical workshop/hand tool), hand_tool_details (string or ''), "
    "greyed_out_icon_position (string), cursor_arrow_over_greyed_icon (bool), "
    "has_text (bool), text_samples (list; empty if none), has_watermark (bool), deformities (list; empty if none), "
    "scene_match (yes/partial/no), scene_notes. "
    'EXPECTED SCENE: "{expected}". It MUST NOT show any literal hand tools, wrenches, hammers, screwdrivers, '
    "or physical workshop equipment ANYWHERE — inside icons or outside. "
    "Be strict: enumerate every icon on the screen toolbar individually. "
    "Do NOT truncate your JSON; close all braces."
).format(expected=EXPECTED)

BBOX_PROMPT = (
    "Respond ONLY with valid JSON: {\"screen_bbox\": [x0,y0,x1,y1], \"row_bbox\": [x0,y0,x1,y1]} "
    "where each bbox is normalized to image width/height (0..1, origin top-left). "
    "screen_bbox = bounding box of the laptop SCREEN (the illuminated display area only). "
    "row_bbox = bounding box of {row} (the exact objects, together). "
    "Do NOT truncate your JSON; close all braces."
).format(row=ROW_NAMER)

TARGETED_PROMPT = (
    "This is a zoomed crop of an icon row on a laptop screen in an editorial illustration. "
    "Respond ONLY with valid JSON, exactly these keys: "
    "icons_left_to_right (list of strings; enumerate EVERY icon tile left to right: tile background + glyph "
    "shape + color; if any glyph depicts an OBJECT — wrench, hammer, gear, screwdriver, cloud, paintbrush, "
    "letter, folder, document — say it explicitly with color), "
    "icon_count (int), any_icon_is_literal_hand_tool (bool), hand_tool_icon_details (string or ''), "
    "greyed_out_icon_position (string), cursor_arrow_visible (bool), cursor_position (string), "
    "readable_text (string: transcribe EXACTLY any letters/digits ANYWHERE, or 'NONE'; ignore reflections, "
    "highlights, shadows, grain; only report text you can actually read), "
    "has_watermark (bool), deformities (list; empty if none). "
    "Be strict and specific. Do NOT truncate your JSON; close all braces."
)

DESK_PROBE = (
    "This is a zoomed crop of the DESK/workspace area below and around a laptop in an editorial illustration. "
    "Respond ONLY with valid JSON, exactly these keys: "
    "objects_on_desk (list of strings; enumerate every distinct object), "
    "any_physical_hand_tool (bool; TRUE if ANY object is literally a wrench, hammer, screwdriver, pliers, saw, "
    "drill or other physical workshop/hand tool), hand_tool_details (string or ''), "
    "readable_text (string: transcribe EXACTLY any letters/digits, or 'NONE'; ignore reflections/shadows/grain), "
    "has_watermark (bool). Be strict. Do NOT truncate your JSON; close all braces."
)

SKEPTICAL = (
    "Vision models often hallucinate text on textured surfaces. You are looking at a zoomed crop of an "
    "AI-generated illustration. Only report text if you are HIGHLY confident you can read it — transcribe it "
    "exactly. Ignore reflections, highlights, shadows, dust, film grain, and button shapes. Any letters/digits "
    "ANYWHERE, including faint/partial? Respond ONLY with valid JSON: {\"text_found\": bool, "
    "\"exact_transcription\": \"... or NONE\", \"location\": \"...\", \"confidence\": 0-1}. "
    "If you cannot transcribe it exactly, text_found must be false. Do NOT truncate your JSON; close all braces."
)

def main():
    gkey = load_keys(ENV).get("GOOGLE_AI_API_KEY") or os.environ.get("GEMINI_API_KEY_BACKUP", "")
    if not gkey:
        print("NO working vision key found; check .env"); sys.exit(1)
    print(f"key present (len {len(gkey)})", flush=True)

    results = {}

    print("=== 1. FULL IMAGE ===", flush=True)
    raw, fr = gemini_vision(gkey, IMG, FULL_PROMPT)
    results["full"] = {"finish": fr, "gemini": raw}
    print(raw, flush=True)
    print("OCR full:", ocr(IMG), flush=True)
    results["full"]["ocr"] = ocr(IMG)

    print("=== 2. BBOX ===", flush=True)
    raw, fr = gemini_vision(gkey, IMG, BBOX_PROMPT, max_tokens=2048)  # 512/1024 truncate!
    print(raw, flush=True)
    b = parse_bbox(raw)
    results["bbox"] = {"finish": fr, "raw": raw, "parsed": b}
    if not b or "row_bbox" not in b or not b["row_bbox"]:
        print("WARN: no row_bbox parsed — retry with a more specific ROW_NAMER, or fall back to fixed fracs")

    if b and b.get("row_bbox"):
        x0, y0, x1, y1 = b["row_bbox"]
        w, h = x1 - x0, y1 - y0
        # wide (inflated 40%) and tight crops around the row
        wf1, hf1, xf1, yf1 = min(1.0, w * 1.4), min(1.0, h * 2.2), max(0.0, x0 - w * 0.2), max(0.0, y0 - h * 0.6)
        wf2, hf2, xf2, yf2 = w, h * 1.4, x0, max(0.0, y0 - h * 0.2)
        for tag, (wf, hf, xf, yf) in (("row_wide", (wf1, hf1, xf1, yf1)), ("row_tight", (wf2, hf2, xf2, yf2))):
            out = f"/tmp/crop_{tag}.jpg"
            crop_up(IMG, out, wf, hf, xf, yf)
            g, fr = gemini_vision(gkey, out, TARGETED_PROMPT, max_tokens=1500)
            o = ocr(out)
            results[f"crop_{tag}"] = {"finish": fr, "gemini": g, "ocr": o}
            print(f"=== 3. CROP {tag} ===\n{g}\nOCR: {o}", flush=True)
        # desk/foreground probe (relocated forbidden content can sit outside the screen)
        dout = "/tmp/crop_desk.jpg"
        crop_up(IMG, dout, *DESK_FRAC)
        g, fr = gemini_vision(gkey, dout, DESK_PROBE, max_tokens=1500)
        results["crop_desk"] = {"finish": fr, "gemini": g}
        print(f"=== 4. DESK ===\n{g}", flush=True)
        # skeptical text pass on tight crop (settles hallucinated reads)
        g, fr = gemini_vision(gkey, "/tmp/crop_row_tight.jpg", SKEPTICAL, max_tokens=800)
        results["skeptical_tight"] = {"finish": fr, "gemini": g}
        print(f"=== 5. SKEPTICAL ===\n{g}", flush=True)

    with open(OUTPUT, "w") as f:
        json.dump(results, f, indent=2)
    print(f"SAVED {OUTPUT}", flush=True)

if __name__ == "__main__":
    main()
