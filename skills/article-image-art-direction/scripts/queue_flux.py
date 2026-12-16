#!/usr/bin/env python3
"""Queue a FLUX.1 Schnell text-to-image job to local ComfyUI.
Usage: queue_flux.py WORKFLOW.json PROMPT [--negative NEG] [--seed N] [--width W] [--height H] [--prefix PREFIX] [--base URL]
Waits for completion via /history polling, prints output file paths.
Copy alongside the frozen workflow (templates/flux-schnell-t2i.api.json).
"""
import argparse, json, os, sys, time, urllib.request, uuid, random

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('workflow')
    ap.add_argument('prompt')
    ap.add_argument('--negative', default='')
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--width', type=int, default=1024)
    ap.add_argument('--height', type=int, default=576)
    ap.add_argument('--prefix', default='iodine')
    ap.add_argument('--base', default=os.environ.get('COMFY_BASE', 'http://127.0.0.1:8188'))
    args = ap.parse_args()

    wf = json.load(open(args.workflow))
    # CLIPTextEncodeFlux takes both clip_l and t5xxl text inputs (new API shape)
    wf['10']['inputs']['t5xxl'] = args.prompt
    wf['10']['inputs']['clip_l'] = args.prompt
    wf['11']['inputs']['t5xxl'] = args.negative
    wf['11']['inputs']['clip_l'] = args.negative
    wf['12']['inputs']['width'] = args.width
    wf['12']['inputs']['height'] = args.height
    wf['13']['inputs']['seed'] = args.seed if args.seed is not None else random.randint(0, 2**31)
    wf['15']['inputs']['filename_prefix'] = args.prefix

    # Poll until server ready (retry 30x 2s)
    for i in range(30):
        try:
            urllib.request.urlopen(args.base + '/system_stats', timeout=3)
            break
        except Exception:
            time.sleep(2)
    else:
        print('ERROR: ComfyUI not reachable at', args.base); sys.exit(1)

    body = json.dumps({'prompt': wf}).encode()
    req = urllib.request.Request(args.base + '/prompt', data=body, headers={'Content-Type': 'application/json'})
    resp = json.loads(urllib.request.urlopen(req, timeout=30).read())
    pid = resp['prompt_id']
    print('queued', pid, 'seed', wf['13']['inputs']['seed'])

    # Simple poll: /history/<pid> until outputs appear. NOTE: on 16GB MPS,
    # generation can take 20+ min — set the batch wrapper timeout accordingly.
    for i in range(1500):
        time.sleep(2)
        try:
            h = json.loads(urllib.request.urlopen(args.base + f'/history/{pid}', timeout=10).read())
        except Exception:
            continue
        if pid in h:
            outputs = h[pid].get('outputs', {})
            files = []
            for node in outputs.values():
                for img in node.get('images', []):
                    files.append(img.get('filename'))
            if files:
                print('OUTPUT_FILES:', json.dumps(files))
                sys.exit(0)
    print('ERROR: timeout waiting for', pid); sys.exit(1)

if __name__ == '__main__':
    main()
