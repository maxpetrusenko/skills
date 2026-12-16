---
name: multimodal-model-workflows
description: "Use when choosing or implementing multimodal model workflows for images, audio, and vision-language tasks. Umbrella for CLIP image-text retrieval/classification, Stable Diffusion image generation/inpainting, and Whisper speech transcription/translation."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [mlops, multimodal, clip, stable-diffusion, whisper, vision, audio]
    related_skills: [huggingface-hub]
---

# Multimodal Model Workflows

## Overview

Use this umbrella to choose and implement common multimodal model workflows. The absorbed references preserve the exact quick-start commands for CLIP, Stable Diffusion, and Whisper.

## When to Use

- Image-text matching, zero-shot image classification, semantic image search, or cross-modal retrieval.
- Text-to-image generation, image-to-image, inpainting, outpainting, or custom diffusion pipelines.
- Speech-to-text transcription, audio/video/podcast transcription, translation to English, or language identification.
- You need to choose between local/open-source model workflows before writing code.

## Model Lanes

### CLIP: image-text understanding

Use CLIP for zero-shot classification, image-text similarity, semantic image search, and cross-modal retrieval. Prefer alternatives for captioning/chat/segmentation when appropriate.

Legacy details: `references/clip.md`.

### Stable Diffusion: image generation and editing

Use Stable Diffusion via HuggingFace Diffusers for text-to-image, image-to-image, inpainting, outpainting, variations, and custom diffusion pipelines. Check memory optimizations and model family before coding.

Legacy details: `references/stable-diffusion-image-generation.md`.

### Whisper: speech recognition and translation

Use Whisper for robust multilingual ASR, podcast/video transcription, language identification, and translation to English. Verify ffmpeg and Python compatibility before running.

Legacy details: `references/whisper.md`.

## Common Workflow

1. Identify modality: vision-language, image generation/editing, or audio transcription.
2. Check hardware constraints and whether local inference is acceptable.
3. Install only the required dependencies.
4. Run a tiny smoke test before scaling to batch jobs.
5. Save outputs and metadata deterministically.

## Common Pitfalls

1. **Using CLIP for generation.** CLIP scores/embeds; it does not generate images.
2. **Ignoring VRAM for diffusion.** Use SDXL/memory optimizations only when hardware permits.
3. **Missing ffmpeg for Whisper.** Install and verify it first.
4. **Skipping sample tests.** Run one small image/audio file before a large batch.

## Verification Checklist

- [ ] Correct model lane selected.
- [ ] Dependencies and hardware constraints checked.
- [ ] Minimal smoke test succeeded.
- [ ] Output files/paths reported clearly.
