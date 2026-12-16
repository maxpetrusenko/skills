#!/usr/bin/env python3
"""Frame funnel: dense sample a video -> YuNet face gate -> sharpen/dedupe ->
timestamped contact sheet -> shortlist.json. Finds NO-PERSON / no-author frames
(in diagrams, charts, screenshots, B-roll) inside a talking-head source video.

Self-contained. If opencv/numpy are missing it prints the install command.
Downloads the YuNet ONNX model once if not found at --model.

Usage:
  uv venv /tmp/ff-venv && uv pip install --python /tmp/ff-venv/bin/python opencv-python-headless numpy
  /tmp/ff-venv/bin/python frame_funnel.py --video /path/v.mp4 --out /tmp/ff-out

Outputs (--out):
  index.json       every no-face survivor: {t,file,sharp}
  shortlist.json   one sharpest representative per distinct graphic segment
  <out>/t-*.jpg    the survivor frames
  contact.jpg      montage of the shortlist with MM:SS labels
"""
import argparse, os, sys, json, urllib.request, tempfile

def parse():
    a = argparse.ArgumentParser()
    a.add_argument("--video", required=True)
    a.add_argument("--out", default="/tmp/ff-out")
    a.add_argument("--interval", type=float, default=2.0)   # seconds between samples
    a.add_argument("--score", type=float, default=0.55)     # YuNet face score threshold
    a.add_argument("--model", default=None)                 # path to yunet onnx
    a.add_argument("--gap", type=float, default=12.0)       # dedupe temporal gap (s)
    a.add_argument("--ham", type=int, default=40)           # dedupe perceptual-hash diff (of 256)
    a.add_argument("--cols", type=int, default=6)
    return a.parse_args()

def ensure_deps():
    try:
        import cv2, numpy
    except ImportError:
        print("missing deps. run:\n  uv venv /tmp/ff-venv && uv pip install --python /tmp/ff-venv/bin/python opencv-python-headless numpy")
        sys.exit(2)
    return cv2, numpy

MODEL_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"

def ensure_model(cv2, path):
    if path and os.path.exists(path):
        return path
    if not path:
        cache = os.path.join(tempfile.gettempdir(), "yunet_2023mar.onnx")
        if os.path.exists(cache):
            return cache
        path = cache
    print("downloading YuNet model ...", file=sys.stderr)
    urllib.request.urlretrieve(MODEL_URL, path)
    return path

def stage1(cv2, np, args, model):
    os.makedirs(args.out, exist_ok=True)
    cap = cv2.VideoCapture(args.video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"fps={fps:.2f} frames={n} dur={n/fps:.1f}s", file=sys.stderr)
    det = cv2.FaceDetectorYN_create(model, "", (320, 320), args.score, 0.3, 5000)
    step = max(1, int(round(fps * args.interval)))
    results, seen, faced = [], 0, 0
    for idx in range(0, n, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            continue
        t = idx / fps
        h, w = frame.shape[:2]
        det.setInputSize((w, h))
        _, faces = det.detect(frame)
        seen += 1
        if faces is not None and len(faces) > 0:
            faced += 1
            continue
        name = os.path.join(args.out, f"t-{int(t):05d}s.jpg")
        cv2.imwrite(name, frame)
        g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        results.append({"t": round(t, 2), "file": name, "sharp": round(float(cv2.Laplacian(g, cv2.CV_64F).var()), 2)})
    cap.release()
    json.dump(results, open(os.path.join(args.out, "index.json"), "w"))
    print(f"sampled={seen} faced_dropped={faced} no_face_survivors={len(results)}", file=sys.stderr)
    return results

def phash(cv2, np, img, size=16):
    g = cv2.cvtColor(cv2.resize(img, (size, size)), cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (3, 3), 0)
    return (g > g.mean()).flatten().astype(np.uint8)

def stage2(cv2, np, args, data):
    data = sorted(data, key=lambda r: r["t"])
    runs, cur = [], None
    for r in data:
        img = cv2.imread(r["file"])
        r["_img"], r["_hash"] = img, phash(cv2, np, img)
        if cur is None:
            cur = {"ref": r, "members": [r]}; runs.append(cur); continue
        last = r["t"] - cur["members"][-1]["t"]
        same = last <= args.gap and int(np.count_nonzero(cur["ref"]["_hash"] != r["_hash"])) <= args.ham
        if same:
            cur["members"].append(r)
        else:
            cur = {"ref": r, "members": [r]}; runs.append(cur)
    cands = []
    for run in runs:
        m = run["members"]
        best = max(m, key=lambda x: x["sharp"])
        cands.append({"t": best["t"], "t_start": m[0]["t"], "t_end": m[-1]["t"],
                      "file": best["file"], "sharp": best["sharp"], "n": len(m)})
    cands.sort(key=lambda c: c["t"])
    json.dump(cands, open(os.path.join(args.out, "shortlist.json"), "w"))

    # contact sheet
    THUMB_W, THUMB_H = 320, 200
    imgs = []
    for c in cands:
        img = cv2.imread(c["file"]); h, w = img.shape[:2]
        thumb = cv2.resize(img, (THUMB_W, int(h * THUMB_W / w)))
        th = thumb.shape[0]
        if th < THUMB_H:
            thumb = np.vstack([thumb, np.full((THUMB_H - th, THUMB_W, 3), 20, np.uint8)])
        else:
            thumb = cv2.resize(thumb, (THUMB_W, THUMB_H))
        cv2.rectangle(thumb, (0, 0), (THUMB_W, 26), (0, 0, 0), -1)
        mm, ss = divmod(int(c["t"]), 60)
        cv2.putText(thumb, f"{mm:02d}:{ss:02d}", (8, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        imgs.append(thumb)
    rows = []
    for i in range(0, len(imgs), args.cols):
        row = imgs[i:i + args.cols]
        while len(row) < args.cols:
            row.append(np.full((THUMB_H, THUMB_W, 3), 20, np.uint8))
        rows.append(cv2.hconcat(row))
    contact = os.path.join(args.out, "contact.jpg")
    cv2.imwrite(contact, cv2.vconcat(rows))
    print(f"distinct segments={len(cands)} contact sheet={contact}", file=sys.stderr)
    return cands

def main():
    args = parse()
    cv2, np = ensure_deps()
    model = ensure_model(cv2, args.model)
    data = stage1(cv2, np, args, model)
    cands = stage2(cv2, np, args, data)
    for c in cands:
        print(f"{c['t']:7.1f}s  ~{int(c['t']//60):02d}:{int(c['t']%60):02d}  sharp={c['sharp']:8.1f}  n={c['n']}  {c['file']}")

if __name__ == "__main__":
    main()
