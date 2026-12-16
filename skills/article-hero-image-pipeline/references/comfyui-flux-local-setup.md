# ComfyUI + FLUX.1 Schnell local setup (Apple Silicon, proven 2026-08-19)

Proven on macOS M2 Pro 16GB (MPS). Note: the Mac mini (maxsmacmini) was 99%
full (3GB free) — FLUX needs ~20GB, so install on a machine with room. Check
`df -h /System/Volumes/Data` BEFORE starting; if <25GB free, pick another host.

## Install

```bash
cd ~/Desktop/Projects/oss
git clone --depth 1 https://github.com/Comfy-Org/ComfyUI.git
cd ComfyUI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install torch torchvision torchaudio   # DEFAULT PyPI wheel
python -m pip install -r requirements.txt
python -c "import torch; print(torch.__version__, torch.backends.mps.is_available())"  # must print True
```

**CRITICAL MPS PITFALL**: do NOT use
`--index-url https://download.pytorch.org/whl/cpu` — that wheel has NO MPS
support and silently disables GPU acceleration. Use the default PyPI wheel;
macOS builds include MPS.

## Model files (~18GB total)

```bash
mkdir -p models/diffusion_models models/clip models/vae
# FLUX fp8 checkpoint (~12GB) — Comfy-Org mirror, not gated:
curl -sL -o models/diffusion_models/flux1-schnell-fp8.safetensors \
  "https://huggingface.co/Comfy-Org/flux1-schnell/resolve/main/flux1-schnell-fp8.safetensors"
# Text encoders (comfyanonymous mirror):
curl -sL -o models/clip/clip_l.safetensors \
  "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors"
curl -sL -o models/clip/t5xxl_fp8_e4m3fn.safetensors \
  "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors"
# VAE:
curl -sL -o models/vae/ae.safetensors \
  "https://huggingface.co/black-forest-labs/FLUX.1-schnell/resolve/main/ae.safetensors"
```

Download speed observed ~3GB/4min from HF; ~15 min for the fp8 checkpoint.
Use `notify_on_complete=true` background terminal for the download.

## Run

```bash
source .venv/bin/activate
python main.py --listen 127.0.0.1 --port 8188   # headless API server
# then from anywhere:
python queue_flux.py workflows/flux-schnell-t2i.api.json "PROMPT" \
  --negative "NEG" --seed 123 --width 1536 --height 864 --prefix concept-a
```

## Frozen workflow (what the template encodes)

UNETLoader(flux1-schnell-fp8) → CLIPLoader(clip_l + t5xxl_fp8, type=flux) +
EmptySD3LatentImage → KSampler(steps=4, cfg=1.0, euler/simple, denoise=1.0) →
VAEDecode(ae) → SaveImage.

FLUX Schnell parameters: 4 steps, cfg 1.0, euler + simple scheduler. Do NOT
use SDXL defaults (20+ steps, cfg 7) — they waste time and change the look.

API contract: POST /prompt {"prompt": <api workflow json>} → prompt_id;
poll GET /history/<prompt_id> until outputs appear. Export the UI graph via
File → Export (API) if a custom workflow is built in the UI — the API JSON,
not the UI graph, is what agents queue.

## Licensing

- FLUX.1 Schnell: Apache-2.0 — personal, scientific, AND commercial OK. Default generator.
- FLUX.1 Dev / Fill / Kontext Dev: non-commercial license — experimentation only; commercial use needs BFL license. ICEdit requires Flux Fill dev → same blocker.
- SD 3.5: Stability Community License, free self-host below $1M revenue.
- If quality on 16GB unified RAM underwhelms, hosted FLUX via Replicate/BFL is the fast path (needs API key; nothing found in Doppler).
