# Post visuals — motion card, never a flat PNG

A static text card gets rejected as low quality ("image is terrible low quality") even when its numbers are correct; the same facts as a short motion card passed. The renderer ships with the repo:

- `scripts/motion-card.html` — one page, every animation driven by a `--t` (0..1) custom property.
- `scripts/motion-card.mjs` — puppeteer-core + `chrome-headless-shell` shoots 24 fps at 1080x1920 (deviceScaleFactor 2), ffmpeg encodes h264 with `faststart`.

```bash
node scripts/motion-card.mjs scripts/motion-card.html /tmp/motion.mp4 7
/opt/homebrew/bin/ffmpeg -y -ss 6.4 -i /tmp/motion.mp4 -frames:v 1 /tmp/frame.png   # inspect a final frame
```

## Rules that produced an accepted card

- Judge the render with `vision_analyze` on an extracted frame, asking for concrete defects with positions. Self-review approves its own layout. The critic catches orphan headline lines, an accent-colored line reading as disabled text, right-hand stat columns floating off the grid, unlabeled bars that look like a loading state, and text inside story safe zones.
- Check every label's arithmetic against the copy's own numbers. A `−51%` printed beside `$1.36 → $0.70` is a −48.5% claim; round once and keep the derivation honest.
- One comparison per line: tokens against the rival model, price against the model's own preview. Never stack two baselines in one headline — that is the same defect a reviewer flags in the text.
- Keep content out of story safe zones (~160 px top, ~240 px bottom) and put the claim's numbers in the middle band.
- Re-render only after listing the defects; three passes is normal, and each pass should fix named defects, not restyle by taste.

## When Max names a generation tool you cannot find

He approximates tool names ("hypercalse", "hyperscale" for HeyGen HyperFrames). Resolve the fragment to a vendor before reporting it missing:

```bash
grep -ril "<fragment>" ~/.hermes/cache/web/ | head
GBRAIN_PATH=~/.bun/bin gbrain search "<fragment>"
```

The cached web docs are the fastest tell — the fragment showed up in a HeyGen API doc as "HyperFrames: HTML/CSS/JS → motion-graphics video". If that vendor has no credential on the machine, say which key is missing and render the equivalent locally; do not ship a weaker asset and describe it as the tool's output, and do not keep guessing spellings across turns.
