# Gemini image generation — direct generateContent fallback (VERIFIED 2026-08-21)

Produced all four 1024x576 article images for the chinese-ai package after BOTH other routes failed:
the openrouter image plugin 401'd (no OPENROUTER_API_KEY in the live env) and the OpenAI-compat
`/v1beta/openai/images/generations` surface 404'd (`Requested entity was not found`). The native
endpoint below worked on the first try, every time.

## The working call

```bash
POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key=<GOOGLE_API_KEY>
{
  "contents": [{"parts": [{"text": "<prompt>"}]}],
  "generationConfig": {"responseModalities": ["IMAGE"]}
}
```

- Response: `candidates[0].content.parts[]` carries `inlineData.data` = base64 PNG. Decode and write to file.
- Key source: `~/.hermes/.env` line `GOOGLE_API_KEY=...` — regex-extract it
  (`^GOOGLE_API_KEY[= ]+"?([^"\n]+)"?`), do NOT `source` the file (values are not exportable that way).

## Traps (all hit this session)

- Output is always **1024x1024 square**. `aspectRatio` and `imageSize` in generationConfig are REJECTED
  (400 unknown field) on this endpoint. Crop to 16:9 with PIL center crop → 1024x576, save JPEG quality 92.
- `:predict` and `:generateImages` endpoints 404 for this model — use `:generateContent` only.
- The OpenAI-compat surface 404s with `{"code":404,"message":"Requested entity was not found."}` when
  called as `/v1beta/openai/images/generations` — do not burn retries there; jump straight to generateContent.

## Reusable script shape

Keep it in the package dir as `gen_image.py` (stdlib urllib + base64; PIL only for the crop step):

```python
import re, json, base64, sys, os, urllib.request, urllib.error
env = open(os.path.expanduser('~/.hermes/.env')).read()
m = re.search(r'^GOOGLE_API_KEY[= ]+"?([^"\n]+)"?', env, re.M)
KEY = m.group(1).strip().strip('"').strip("'")
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key=" + KEY

def gen(prompt, out_path):
    payload = {"contents": [{"parts": [{"text": prompt}]}],
               "generationConfig": {"responseModalities": ["IMAGE"]}}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.load(r)
    for p in d["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            img = base64.b64decode(p["inlineData"]["data"])
            open(out_path, "wb").write(img)
            return out_path, len(img)
    raise RuntimeError("no inline image in response")

if __name__ == "__main__":
    print(gen(sys.argv[1], sys.argv[2]))
```

Then per image: `python3 gen_image.py "<prompt>" assets/youtube-frames/selected/<name>-hq.jpg`, then the
16:9 PIL center crop (1024x1024 → 1024x576, JPEG quality 92). All four images this session passed the
Luna vision check clean (no text, no watermarks, no artifacts).

## Image-quality rule context (Max, same session)

Source YouTube frames at 256x144 are NOT publishable — Max: "make sure images high quality." When the
source frames are below ~1080p, regenerate every in-article image via Gemini at 1024x576 (hq suffix) and
Luna-verify each one, instead of upscaling the tiny frames.

## Overlay-after-generation rule (Max, 2026-08-21 — MANDATORY)

A generated image is NOT finished until it carries exactly ONE centered text overlay (the article's core
line for that image). Max: "images are good but no overlays... must have a rule update the skill/
generation... for that flow also overlay please next time." This applies to the Gemini flow AND the FLUX
flow. Steps:

1. Generate + 16:9 crop (above).
2. Composite ONE centered text overlay with PIL: core line, bold white text, subtle dark scrim behind
   for legibility, no em dashes, no title duplication.
3. Luna-verify the overlay (vision_analyze): legible, centered, single-layer, no ghosting/cut-off.
