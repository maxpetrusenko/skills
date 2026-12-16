---
name: ascii-media
description: "Use when creating ASCII/text-art outputs: FIGlet banners, cowsay/boxes decorations, image-to-ASCII conversions, or cinematic ASCII video/GIF/MP4 pipelines with audio-reactive or generative effects."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ASCII, text-art, banners, video, animation, ffmpeg, creative-coding]
    related_skills: [excalidraw, p5js, manim-video]
---

# ASCII Media

## Overview

This umbrella absorbs `ascii-art` and `ascii-video`. Use it for the full text-art range: quick terminal banners, decorative message art, image-to-ASCII conversions, QR/weather ASCII utilities, and production-grade ASCII video/animation.

The original `ascii-video` package had a large reference library for scenes, shaders, composition, effects, inputs, optimization, and troubleshooting. It was archived unchanged rather than flattened.

## When to Use

- The user asks for ASCII art, text art, terminal art, FIGlet banners, cowsay, boxes, or decorative monospace output.
- The user asks to convert an image/video/audio file into ASCII.
- The user asks for animated ASCII, colored ASCII MP4/GIF, lyrics visualizers, audio-reactive terminal-style visuals, or retro character-grid effects.
- The user wants a QR code, weather/moon display, or fun terminal graphic in ASCII.

## Quick ASCII Art Decision Flow

1. **Text banner** → `pyfiglet` locally, or asciified API via curl.
2. **Message with character** → `cowsay` / `cowthink`.
3. **Decorative frame** → `boxes`, optionally wrapping a FIGlet banner.
4. **Specific subject** → fetch curated art from `ascii.co.uk/art/<subject>` and preserve signatures.
5. **Image to ASCII** → `ascii-image-converter` or `jp2a`.
6. **QR code** → `curl -s "qrenco.de/<text>"`.
7. **Weather/moon** → `curl -s "wttr.in/<place>"` or `wttr.in/Moon`.
8. **Custom scene** → generate directly with box/block/Unicode palette and keep it monospace-safe.

## Banner and Decorative Commands

```bash
python3 -m pyfiglet "HERMES" -f slant
python3 -m pyfiglet --list_fonts
curl -s "https://asciified.thelicato.io/api/v2/ascii?text=Hello&font=Slant"
cowsay -f tux "Linux rules"
echo "Hello World" | boxes -d stone
python3 -m pyfiglet "HERMES" -f slant | boxes -d stone
toilet -F border --gay "Fancy"
```

Recommended FIGlet fonts: `slant`, `doom`, `big`, `banner3`, `small`, `cyberlarge`, `3-d`, `gothic`.

## Image-to-ASCII

```bash
ascii-image-converter image.png -C -d 80,40
ascii-image-converter image.png -b --save-txt out
jp2a --width=80 image.jpg
jp2a --colors image.jpg
```

Use color only when the delivery surface supports ANSI or HTML rendering. For chat/plain text, prefer monochrome and width ≤ 60–80 chars.

## ASCII Video / Animation

Production video follows a creative-coding pipeline:

```text
INPUT → ANALYZE → SCENE_FN → TONEMAP → SHADE → ENCODE
```

Modes:

- Video-to-ASCII source recreation.
- Audio-reactive music visualizer.
- Generative/procedural ASCII animation.
- Hybrid video + audio-reactive overlays.
- Lyrics/text/TTS narration overlays.

Use a single self-contained Python script per project with NumPy/Pillow/SciPy/ffmpeg. Render test frames at key timestamps before the full video. Never pipe long ffmpeg stderr to an unconsumed pipe; redirect to a file to avoid deadlock.

Creative standard: articulate the mood, visual story, color world, character texture, and one unique moment before coding. Do not ship flat black, generic one-effect videos; use per-section variation, adaptive tonemapping, and cohesive palettes.

## Implementation Notes for ASCII Video

- Use adaptive `tonemap()` rather than linear brightness multipliers.
- On macOS/Pillow, derive cell height from `font.getmetrics()` rather than trusting `textbbox()` height.
- Validate Unicode character palettes against the chosen font; many glyphs render blank.
- Use segmented clips for selective rerendering and parallel rendering.
- For audio-reactive work, extract FFT bands/beats and drive intensity, hue, particles, and transitions.

## Custom Monospace Art Rules

- Max width: 60 chars for chat-safe art; 80–120 only when the user wants terminal/file output.
- Max height: ~15 lines for banners, ~25 for scenes unless asked otherwise.
- Use fixed-width assumptions only; avoid tabs.
- Preserve leading spaces and wrap in code fences.
- Useful palette: `╔╗╚╝║═╠╣╦╩╬ ┌┐└┘│─├┤┬┴┼ ╭╮╰╯ ░▒▓█▄▀▌▐ ◆◇◈●○◉■□▲△▼▽★☆✦✧`.

## Common Pitfalls

1. Installing a heavy tool when a curl API or pyfiglet one-liner is enough.
2. Forgetting to preserve whitespace/code fences in final output.
3. Using ANSI color in a channel that strips escape codes.
4. For ASCII video, rendering a full clip before testing frames.
5. Using ffmpeg pipes that deadlock on stderr.
6. Producing generic single-effect ASCII video without a creative concept or scene variation.

## Verification Checklist

- [ ] Output format chosen: plain text, ANSI terminal, image, GIF, or MP4.
- [ ] Width/height match delivery surface.
- [ ] Required tools installed or fallback chosen.
- [ ] For video: test frames rendered, brightness checked, ffmpeg output verified.
- [ ] Final answer includes the actual artifact or exact generated text, not just a plan.
