---
name: article-image-art-direction
description: Use when art-directing or generating article images.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [article, hero, og-card, image-generation, flux, comfyui, satori, art-direction, medium, maxpetrusenko]
    related_skills: [maxpetrusenko-site, temporary-subdomain-hosting, medium-article-pipeline-ops, medium-article-generator]
---

# Article Image Art Direction

Use when Max asks to create/improve the hero, OG card, social image, or thumbnail for an article (Medium pipeline, maxpetrusenko.com), or asks "make an image for this article". This is the class-level workflow for turning an article into generated imagery.

## The one rule that beats everything

**Semantic diversity > treatment diversity.** 5 source concepts × 1 treatment each beats 1 source image × 10 treatments. "Different crops/colors/angles of the same underlying image" count as ONE concept and are NOT a deliverable.

## Hard lessons from Max's corrections (2026-08, iodine article)

1. **Extraction + treatment is NOT image creation.** Pulling video frames and adding filters scored 2/10 ("better than none, but not usable"). The only fix for "nothing new generated" is actual generation (FLUX).
2. **Do not start from the existing asset.** Do not crop/grade/overlay the current hero before solving image SELECTION. Local optimization on the wrong base was the biggest failure.
3. **Do not recommend deployment right after generating.** Review gate first: present a contact sheet of top 3-5, explain why each works, then wait. "Jumping from 'I made something' → 'want me to swap the live hero?'" is a repeated failure.
4. **Do not force typography onto a hero** just because the template supports it. Article heroes often work image-only or with a tiny eyebrow (the H1 is on the page). OG/social cards get the full title.
5. **Separate winners per format** — hero, OG landscape, portrait social, thumbnail. One universal winner is too rigid; the Earth-projection concept won OG but the kitchen scene would win Instagram.
6. **Never send the article title to the image model as visible text** — let it influence the concept, render text later with Satori (else malformed typography in the image).
7. **Lane separation**: never mix brands/projects (Tantra branding on a public-health article was an error — the article lane is editorial/tech, somatic lane is separate).
8. **Hard separation of tools**: AI/generation model owns photography/illustration; Satori/Sharp owns typography, gradients, logo, labels, layout.

## The 10-step pipeline (Max's spec, adopted verbatim)

1. **UNDERSTAND** — read full title + article. Extract: central argument, emotional tone, tension/contrast, concrete subjects, possible visual metaphors, historical/documentary angles, clichés to avoid.
2. **DIVERGE** — produce exactly six semantically distinct concept families:
   - literal/documentary
   - human consequence
   - environment/place
   - historical/archive
   - metaphorical
   - abstract/editorial
   At least two concepts must communicate the article's meaning WITHOUT directly depicting its primary keyword. Different crops/colors/angles/treatments of the same subject = ONE concept.
3. **SOURCE STRATEGY per concept** — choose best acquisition path: generate (FLUX), extract from source video, public-domain archive, licensed/open stock, existing owned photography, composite/illustrative. Explain why. Source video is ONE pool, never the default pool.
4. **ACQUIRE** — 2 genuinely different candidates per concept (12 images). No text/overlays yet.
5. **RANK RAW IMAGES** (score actual candidates, not concept descriptions):
   - semantic fit 30%, editorial strength 25%, originality 20%, composition 15%, authenticity 10%
   - penalties: AI artifacts -30%, misleading imagery -40%, generic stock feel -20%, concept duplication -25%
   - hard rejects: could plausibly accompany ten unrelated articles; no usable crop for target aspect; no overlay region when text required; obvious AI artifacts.
   - negative space is a feasibility constraint, NOT a dominant weight (the renderer can create readability with gradients/masks/blur).
6. **CHOOSE PER FORMAT** — separate winners: article hero / OG-social landscape / portrait social / thumbnail.
7. **APPLY DESIGN SYSTEM** — approved treatments only (e.g. dark-documentary, soft-analog, warm-editorial, archive-monochrome, minimal-clean). Never invent styles. Deterministic typography/layout via Satori/Sharp.
8. **RANK FINISHED ASSETS** — visual hierarchy 25%, title integration 20%, crop quality 20%, thumbnail impact 15%, brand consistency 10%, legibility 10%.
9. **REVIEW GATE** — contact sheet of top 3 per important format. Do NOT modify production or deploy automatically. Present winners with: source method, concept, score, why it works, known limitations. Wait for explicit approval.
10. **APPROVAL → DEPLOY.**

## Tool stack

- **Generation**: local ComfyUI + FLUX.1 Schnell (Q5 GGUF, Apple Silicon) — see `references/flux-local-macos-setup.md` for the exact working setup, workflow JSON, and queue script. The fp8 safetensors path FAILS on MPS (see Pitfalls).
- **Overlay**: Satori + resvg (deterministic, edge-compatible). Bundle fonts (Georgia + Arial from /System/Library/Fonts/Supplemental/).
- **Review links**: commit gallery to a throwaway public GitHub repo and serve via raw.githack — AI-fetchable and reliable. Quick tunnels (trycloudflare/lhr.life) are flaky from AI-reviewer environments. See `temporary-subdomain-hosting` skill for the hosting matrix.
- **Queue client**: `scripts/queue_flux.py` — patch prompt/seed/dims into the frozen workflow, submit to /prompt, poll /history.

## Pitfalls

- **fp8 FLUX crashes on Apple Silicon MPS**: `RuntimeError: Undefined type Float8_e4m3fn` — torch has no Float8 dtype on MPS; the model file itself is fp8 so no weight_dtype fixes it. Fix: use a GGUF quant (Q5_K_S, city96/FLUX.1-schnell-gguf) + ComfyUI-GGUF custom node (UnetLoaderGGUF), which loads as bf16.
- **New ComfyUI API shape** (2025-2026 versions): CLIPLoader is DualCLIPLoader with type="flux", and text goes through CLIPTextEncodeFlux (clip_l + t5xxl inputs), not CLIPTextEncode text. Check `/object_info` before assuming node schemas.
- **16GB unified RAM is a hard ceiling**: Q5 GGUF ~20 min per 1024x576 image (thrashing). Batch in background (queue all concepts × seeds, notify on complete). Offer hosted FLUX (Replicate/BFL) when speed matters — needs a paid key.
- **Disk space**: FLUX needs ~20GB (fp8 ~17GB, GGUF ~8GB + text encoders ~5GB + VAE ~160MB). Check `df -h /System/Volumes/Data` before installing; the mini was 99% full, install went to the main Mac.
- **FLUX.1-schnell HF repo is gated** (curl gets a 140-byte auth error). Use Comfy-Org mirrors for the model/text encoders and a non-gated VAE mirror (e.g. Rejekts/flux-vae schnell_vae.safetensors).
- **Wikimedia Commons blocks curl** without proper UA (rate-limit HTML). Retry with a descriptive User-Agent or via the API; paste hosts (catbox/0x0.st) are dead (bot-spam lockdown).
- yt-dlp default client 403s on some videos; `--extractor-args "youtube:player_client=android"` works.
