# Multi-scene handoff chaining

For pieces with more than one setup (width, angle, venue, genre) where the person, room, wardrobe and
light must survive the cuts. Independent generations joined in an editor read as separate worlds; a
chained sequence reads as one shoot cut by someone with taste.

## The mechanic

1. Generate scene 1 (text-to-video, or image-to-video from a supplied plate/still).
2. Extract its LAST frame. That frame becomes the FIRST-frame image of scene 2.
3. Repeat down the scene list. Every scene inherits the previous scene's end state.
4. Put a continuity contract line in every prompt after the first: same person, same clothes, same room,
   same light source and direction, continuous with the previous shot, plus one physical carry-over
   ("still holding the wave with his right hand"). The carry-over is what sells the cut.

## Extracting the handoff frame (provider-agnostic)

```bash
ffmpeg -v error -y -sseof -0.12 -i scene_01.mp4 -frames:v 1 -update 1 scene_01_last.png
```

`-sseof -0.12` skips the trailing duplicated or black frame that lands at the very end; `-update 1`
guarantees a single file is written when the fallback path also matches a pattern. Fail loudly if the
PNG is zero bytes - a silent empty frame becomes a silently wrong first frame of the next scene.

Prefer a native last-frame output when the provider has one (poll responses that include a
`last_frame_url`, or a documented last-frame input field), and fall back to the ffmpeg path so the
pipeline stays portable across doors.

## Passing a local frame to the API

- Providers that accept inline data URIs: base64 the PNG straight into the request body. Cheap and
  private, but never print that body in previews (see the base64 pitfall in SKILL.md).
- Providers that only accept a public URL: serve the working directory and expose it with a tunnel
  (`cloudflared tunnel --url http://127.0.0.1:8765`, parse the `https://<random>.trycloudflare.com`
  line, pass that URL), then tear the tunnel down with the process. Never leave it running: it exposes
  every file in the directory it serves.
- Download each finished clip immediately. Retention on these routes is days.

## Shot design that makes the chain look intentional

- Alternate width and camera height between consecutive scenes. Two same-width shots back to back read
  as an editing mistake, not a cut.
- Cut on motion: end scene N mid-gesture and start scene N+1 on the same gesture - the handoff frame
  enforces this for free.
- Budget a second take for any scene where a hand does something meaningful.
- Keep the beats that fail worst (two bodies overlapping, faces in contact) in framings where the face
  does not have to survive: silhouette/backlit, overhead of the floor, hands-only insert.
- Give each setup a name and a one-line camera contract (lens feel, height, movement) and reuse that
  exact sentence in the prompt, so consecutive scenes differ as chosen setups rather than as drift.

## Dry-run before spending

Print every request body for the whole scene list with the chain visible: scene 1 has no start image,
scenes 2+ point at the previous scene's extracted frame. Read the chain before submitting anything -
it is the one artifact that catches a broken handoff for free.

A dry run reports what EXISTS on disk, not what the run will do. On a cold start (nothing generated yet)
there is no previous last-frame to point at, so a preview showing no start image for scene 2 is correct
and merely unrendered, not a broken chain - reading that null as a defect costs a debugging round on a
working pipeline. Read the planned fields instead (the scene each scene WILL chain from, and that it is
its immediate predecessor, not scene 1) and say which field you read; when a preview has no planned
field at all, add one rather than inferring the chain from a null.

## Verification after each scene

Extract ~5 frames evenly across the clip, build a per-take contact sheet, READ it, and only then submit
the next scene. A weak scene 2 poisons every scene chained behind it, and the seam quality is only
visible in frames.

## Prove the seam numerically, not by eye

A vision read of a seam is unreliable: the same frame pair gets called a match cut or a jump depending
on how the question is phrased. Measure it. Grab the last frame of scene N and the first frame of scene
N+1, downscale both to the same width, and diff them:

```python
from PIL import Image, ImageChops, ImageStat
d = ImageChops.difference(a_last, b_first); s = ImageStat.Stat(d)
print(s.mean, s.rms)      # ~1-2 of 255 per channel == codec noise only; tens of 255 == different shots
```

Report the numbers next to the verdict ("mean abs diff 1.1/255 across the join, 29.1/255 against a
frame 2.5s later"), so the seam claim survives someone else re-checking it. Do the same numeric check on
a deliberately different pair as the control - a single number proves nothing without a baseline.

## Plate prep: strip baked-in bars from supplied footage

Before a supplied clip becomes scene 1 (or an inset in a composite), find the rows that actually carry
picture and crop to them, or the bars inherit into every generated scene and every joined edit:

```bash
ffmpeg -v error -y -ss 2 -i clip.mp4 -frames:v 1 probe.jpg
python3 - <<'PY'
from PIL import Image
im = Image.open('probe.jpg').convert('L'); w, h = im.size
rows = [sum(im.crop((0, y, w, y + 1)).getdata()) / w for y in range(h)]
top = next(y for y, v in enumerate(rows) if v > 24)
bot = next(h - 1 - y for y, v in enumerate(reversed(rows)) if v > 24)
print(f'active picture band y={top}..{bot} ({bot-top+1} of {h})')
PY
```

Then crop that band and rescale to the target frame in the same filter chain. A "vertical" phone clip is
routinely a padded landscape image - measure before quoting any framing or aspect claim about it.
