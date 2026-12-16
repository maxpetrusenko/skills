# YouTube frame layout: author bubble, centre-frame swap

The long-form format for this user's channel is two states that swap, and the swap is the edit:

- **State A - scene first.** The generated scene is full bleed; the author rides over it top-right as a
  small circular bubble.
- **State B - author first.** The author is the main subject, framed centre against a real room; the
  scene shrinks to a small bordered inset (bottom-left).

Cut on the swap, never mid-state: a state change is a directorial beat, and a half-moved bubble reads as
a rendering glitch.

## Geometry that reads correctly (on a 1080x1920 vertical)

| Element | Value | Why |
|---|---|---|
| Author bubble | ~340px diameter, x = W-340-56, y = 56 | clears platform UI overlays, still reads as "present" |
| Bubble ring | 8px, white, ~92% opacity | separates the bubble from busy scenes |
| Bubble mask | supersample the mask 4x before downscaling | a 1x ellipse mask shows jagged edges on skin |
| Centre author | ~900x1200 rounded rect, radius 30, cropped to head-and-chest | see the pitfall below |
| Scene inset | ~320px wide, 8px white border, bottom-left, 48px margin | keeps the scene legible at thumbnail size |
| Room plate | slow zoom (zoompan, ~1.15x over the shot) | a dead-still background reads as a frozen frame |

## Build the layout proof before generating anything

Composite the layout from media the user already owns (his portrait still, the room still, an existing
clip) and read the result frame-wise. This costs nothing, settles the frame format, and is what makes a
later generation decision concrete. Label it honestly in the reply: a composite mock is not a
generation, and saying "layout mock" is what keeps the two from being confused.

```bash
# state A: scene full bleed, bubble top-right
ffmpeg -v error -y -t 6 -i scene.mp4 -i author_bubble.png -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg];\
   [bg][1:v]overlay=x=W-w-56:y=56:format=auto[out]" -map "[out]" -c:v libx264 -pix_fmt yuv420p state_a.mp4

# state B: room plate (slow zoom) + centred author + scene inset bottom-left
ffmpeg -v error -y -loop 1 -i room.jpg -i author_framed.png -t 6 -i scene.mp4 -filter_complex \
  "[0:v]scale=1404:2496,zoompan=z='min(zoom+0.0007,1.15)':d=150:s=1080x1920:fps=25[bg];\
   [1:v]format=rgba[au];[2:v]scale=320:-2,pad=336:ih+16:8:8:white,format=rgba[ins];\
   [bg][au]overlay=x=(W-w)/2:y=(H-h)/2-120:format=auto[a1];\
   [a1][ins]overlay=x=48:y=H-h-48:format=auto[out]" -map "[out]" -c:v libx264 -pix_fmt yuv420p state_b.mp4

printf "file 'state_a.mp4'\nfile 'state_b.mp4'\n" > concat.txt
ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy layout_proof.mp4
```

## Pitfalls

1. **A circle in the centre is not a centred author.** Overlaying the circular avatar in the middle of
   the frame reads as the bubble having drifted and stuck; the centre state needs the author as a
   framed subject (rounded rectangle, head-and-chest crop), with the circle reserved for the corner.
2. **Cropping the author's still from the middle of the photo.** Portrait stills are framed for the
   whole body; bias the crop band toward the top of the image (roughly the upper third) or the head
   ends up small and off-centre.
3. **Leaving the source clip's baked-in bars in the composite.** Strip them first (see
   `references/scene-handoff-chaining.md`, plate prep), otherwise the inset carries its own bars inside
   a framed inset.
4. **Judging the layout from the numbers in your own script.** Extract 3-4 frames spanning both states,
   sheet them, and read them: what actually breaks is a clipped bubble, a missing ring, an off-centre
   subject, or a subject cropped at the frame edge.
5. **Prompting the scene without reserving the bubble's quadrant.** State A puts the author top-right, so
   the scene prompt must keep the upper-right quadrant empty (subject biased lower-left, head out of that
   corner). A prompt that centres the face there produces a take the overlay destroys: the anatomy can be
   perfect and the scene is still unusable, and it is a re-roll (real money) rather than a crop.
