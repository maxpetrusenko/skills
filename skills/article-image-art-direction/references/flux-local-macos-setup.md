# Local FLUX.1 Schnell on Apple Silicon (validated 2026-08-19, M2 Pro 16GB)

Working setup that produced 12 usable 1024x576 editorial images from the iodine article. Install lives at `/Users/maxpetrusenko/Desktop/Projects/oss/ComfyUI` on the main Mac (mini was 99% full — check disk first).

## Install steps (in order, all validated)

```bash
# 1. Clone + venv (Python 3.13, torch 2.13)
mkdir -p ~/Desktop/Projects/oss/ComfyUI && cd ~/Desktop/Projects/oss/ComfyUI
git clone --depth 1 https://github.com/Comfy-Org/ComfyUI.git .
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -q --upgrade pip
python -m pip install -q torch torchvision torchaudio   # DEFAULT index (MPS-enabled). NOT the cpu index.
python -m pip install -q -r requirements.txt

# 2. GGUF node (required — fp8 safetensors will NOT run on MPS)
cd custom_nodes && git clone --depth 1 https://github.com/city96/ComfyUI-GGUF
cd .. && source .venv/bin/activate
python -m pip install -q -r custom_nodes/ComfyUI-GGUF/requirements.txt

# 3. Models (~13GB total)
mkdir -p models/diffusion_models models/clip models/vae models/unet
# FLUX model — use GGUF quant, NOT the fp8 safetensors (MPS crash):
curl -sL -o models/unet/flux1-schnell-Q5_K_S.gguf \
  "https://huggingface.co/city96/FLUX.1-schnell-gguf/resolve/main/flux1-schnell-Q5_K_S.gguf"
# Text encoders (Comfy-Org mirrors, non-gated):
curl -sL -o models/clip/clip_l.safetensors \
  "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors"
curl -sL -o models/clip/t5xxl_fp8_e4m3fn.safetensors \
  "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors"
# VAE — BFL repo is gated; use a non-gated mirror:
curl -sL -o models/vae/ae.safetensors \
  "https://huggingface.co/Rejekts/flux-vae/resolve/main/schnell_vae.safetensors"

# 4. Start server (headless, API only)
source .venv/bin/activate && python main.py --listen 127.0.0.1 --port 8188
# confirm: "To see the GUI go to: http://127.0.0.1:8188", Device: mps, SHARED vram
```

## Model/disk facts

- FLUX.1-schnell HF repo (`black-forest-labs/FLUX.1-schnell`) is GATED — curl returns a 140-byte auth error. Use Comfy-Org / city96 mirrors.
- fp8 safetensors is ~17GB and CRASHES on MPS: `RuntimeError: Undefined type Float8_e4m3fn` (torch has no Float8 dtype on Apple Silicon; the file is fp8 so weight_dtype=default doesn't help).
- Q5_K_S GGUF is ~8.2GB, loads as bf16 — the working path.
- Total disk needed: ~13GB models + ~4GB venv/torch. Verify `df -h /System/Volumes/Data` first.

## Frozen workflow (templates/flux-schnell-t2i.api.json)

Uses the NEW ComfyUI API shape (validated against 2025-2026 Comfy-Org build):
- `UnetLoaderGGUF` (unet_name=flux1-schnell-Q5_K_S.gguf) — NOT UNETLoader
- `DualCLIPLoader` (clip_name1=clip_l, clip_name2=t5xxl_fp8, type="flux") — NOT CLIPLoader
- `CLIPTextEncodeFlux` (clip_l + t5xxl inputs) — NOT CLIPTextEncode text
- `EmptySD3LatentImage`, `KSampler` (steps=4, cfg=1.0, euler/simple), `VAEDecode`, `SaveImage`

Always confirm node schemas live: `curl http://127.0.0.1:8188/object_info/<NodeName>` — the API changes between versions.

## Queue client (scripts/queue_flux.py)

Agent contract: patch prompt/negative/seed/width/height/prefix into the frozen workflow, POST to `/prompt`, poll `/history/<prompt_id>` for output files. Works headless; no GUI needed.

## Speed reality (M2 Pro 16GB)

- 1024x576, Q5 GGUF: ~20-22 min per image (steps at 81s → 229s → 309s → 382s, memory thrashing).
- Batch 6 concepts × 2 seeds in ONE background process (scripts/batch pattern in queue script); expect ~3.5h for 10 images.
- Lower resolution (768x432) cuts time ~40% but softens detail.
- Hosted FLUX (Replicate/BFL API) does the same image in ~15s — offer it when the user wants speed; needs a paid API key.

## First-generation smoke test that validated the whole stack

A-documentary-kitchen.png (seed 1001): dark editorial kitchen, salt jar on wooden counter, hand in shadow, chiascuro lighting, no text, no artifacts — vision-verified as a strong usable editorial image.
