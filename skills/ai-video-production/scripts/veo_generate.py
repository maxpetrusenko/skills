#!/usr/bin/env python3
"""Generate a clip with a Veo model via the Google Generative Language REST API.

Why a script instead of a shell one-liner: the flow is submit -> poll a long-running operation ->
download from the returned URI (with the API key appended). Hand-typing that in a shell loop loses the
operation name when the poll times out, which means paying for the same generation twice. This keeps the
operation name on stdout immediately, so a restart can resume rather than re-bill.

Usage:
  export GOOGLE_AI_API_KEY=...        # or fetch it at runtime from the host secret store, never echo it
  python3 veo_generate.py "prompt text" out.mp4 --model veo-3.1-fast-generate-preview \
      --aspect 9:16 --resolution 1080p --seconds 8
  python3 veo_generate.py --resume projects/.../operations/abc123 out.mp4

Notes:
  - Model ids and the resolution enum change; fetch the live list rather than trusting this default:
      curl -s "https://generativelanguage.googleapis.com/v1beta/models?key=$GOOGLE_AI_API_KEY"
  - The download URI needs the API key appended, which the script does for you.
  - Cost is per second of output. Log every call so a batch can be capped (see the spend rule in the
    subagent skill).
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = "https://generativelanguage.googleapis.com/v1beta"


def request(url, payload=None, method=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method or ("POST" if data else "GET"))
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise SystemExit(f"HTTP {exc.code} from {url}\n{body}") from exc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", nargs="?", help="generation prompt")
    ap.add_argument("out", help="output .mp4 path")
    ap.add_argument("--model", default="veo-3.1-fast-generate-preview")
    ap.add_argument("--aspect", default="9:16", help="16:9 or 9:16")
    ap.add_argument("--resolution", default="1080p", help="720p, 1080p; 4k only on some models")
    ap.add_argument("--seconds", type=int, default=8)
    ap.add_argument("--negative", default=None)
    ap.add_argument("--resume", default=None, help="operation name from a previous run")
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    key = os.environ.get("GOOGLE_AI_API_KEY")
    if not key:
        raise SystemExit("GOOGLE_AI_API_KEY is not set")

    started = time.time()
    if args.resume:
        op = args.resume
        print(f"resuming operation {op}", flush=True)
    else:
        if not args.prompt:
            raise SystemExit("a prompt is required unless --resume is used")
        payload = {
            "instances": [{"prompt": args.prompt}],
            "parameters": {
                "aspectRatio": args.aspect,
                "resolution": args.resolution,
                "durationSeconds": args.seconds,
            },
        }
        if args.negative:
            payload["parameters"]["negativePrompt"] = args.negative

        submit = f"{BASE}/models/{args.model}:predictLongRunning?key={key}"
        print(f"submitting {args.model} {args.aspect} {args.resolution} {args.seconds}s", flush=True)
        resp = request(submit, payload)
        op = resp.get("name")
        if not op:
            raise SystemExit(f"no operation name in response: {json.dumps(resp)[:600]}")
        # print immediately: this is the only thing that makes a timeout recoverable
        print(f"operation {op}\nresume with: --resume {op}", flush=True)

    poll = f"{BASE}/{op}?key={key}"
    result = None
    while time.time() - started < args.timeout:
        result = request(poll)
        if result.get("done"):
            break
        time.sleep(10)
    else:
        raise SystemExit(f"not finished after {args.timeout}s - resume with --resume {op}")

    if "error" in result:
        raise SystemExit(f"generation error: {json.dumps(result['error'])[:800]}")

    try:
        uri = result["response"]["generateVideoResponse"]["generatedSamples"][0]["video"]["uri"]
    except (KeyError, IndexError) as exc:
        raise SystemExit(f"no video uri in response: {json.dumps(result)[:1200]}") from exc

    sep = "&" if "?" in uri else "?"
    with urllib.request.urlopen(f"{uri}{sep}key={key}", timeout=600) as src, open(args.out, "wb") as dst:
        dst.write(src.read())

    size = os.path.getsize(args.out)
    print(f"wrote {args.out} ({size} bytes) in {time.time() - started:.0f}s", flush=True)
    print("now verify it: ffprobe + contact sheet, then read the sheet before saying anything about it")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
