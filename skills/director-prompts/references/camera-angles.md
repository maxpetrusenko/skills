# Camera angles, height, lens and framing — the Camera Control vocabulary and its auto-written prompt

**Purpose:** the complete, verbatim angle / camera-height / lens / framing vocabulary of
[aicameracontrol.com](https://aicameracontrol.com/) — *"Camera Control"*, a 3D shot-blocking tool for
AI filmmaking — plus the exact prompt the tool auto-writes around a blocked shot, and what its
exported reference frame implies for anyone writing those prompts by hand.

Provenance markers used throughout:

- **[U]** — wording observed verbatim in the running app (rendered UI, live read-outs, exported
  prompts). Captured 2026-09-18.
- **[B]** — wording shipped in the app's JavaScript bundle, quoted verbatim, at the character offset
  given. All bundle quotations are from the byte-identical live build (sha256 in §5).
- **~** — general film craft, added by this document, **not stated by the tool**. The tool explains
  nothing: there is no documentation page, no tutorial, no tooltip beyond two toggle titles, and no
  text anywhere on the site about what any label does to a viewer.
- **not stated** — the source is silent.

Raw captures, the app-logic slice of the bundle, the derived tables and every live-exported prompt
live in `research/refs/direction/camera-angles/` (sizes in §5). Nothing in §1 or §2 is paraphrased:
the labels are the tool's labels, the prompt sentences are the tool's sentences, including its
em dashes, its `do NOT` and its inconsistent comma before `16:9`.

---

## 0. What the source actually is

A single-screen React/Vite single-page app on Vercel (`server: Vercel`, `x-vercel-cache: HIT`).

| Piece | Size | Notes |
|---|---|---|
| `/` HTML shell | 1,632 bytes | `<div id="root">` only; no copy beyond `<head>` |
| `/assets/index-DN-fk3zO.js` | 1,102,627 bytes | React + three.js (r3f/drei) + the whole app; **this is the payload** |
| `/assets/index-DxCPBBMy.css` | 28,878 bytes | one stylesheet; self-hosted Inter, no Google Fonts |

Its own one-line description **[B, in `<head>`]**:

> Camera Control — 3D shot blocking for AI filmmaking

> "Block your shot in 3D, export the reference frame, and send the auto-written prompt straight to
> Higgsfield. Camera control for AI filmmaking."

That is the tool's whole thesis: **block → export frame → auto-write prompt → hand to a generator.**
Every label, every read-out and every sentence of the prompt serves that chain, and the chain is why
the vocabulary is worth copying even if you never open the tool.

Three structural facts that shape everything below:

1. **The vocabulary is a closed, auto-derived set, not a picker.** The user chooses one of seven shot
   chips, drags a camera and two sliders; the tool then *measures* the shot and picks the words. Shot
   size, camera-height angle and subject-facing view are all computed from geometry every 0.2 s
   (`RG`, offset 1,072,047 **[B]**) and printed into the frame caption. Nothing is a dropdown of
   named angles — "Low Angle" is a *camera position*, and the label that comes out the other end can
   surprise you (§1.2, §1.4).
2. **`Generate` makes no network call.** It assembles the string, copies it to the clipboard, opens a
   "Your shot is ready" modal and offers `Download frame` and `Create in Higgsfield →` **[B]**.
   The prompt is the product; the renderer is external. The bundle's own constant is
   `NG="https://higgsfield.ai/?fpr=dankieft&fp_sid=fable"` **[B, char 1,082,974]**, an affiliate link.
3. **The exported frame is a geometry asset.** The prompt tells the downstream model, twice and in
   bold language, that the grey box around the subject is scaffolding to be deleted and replaced
   (§2). What survives the hand-off is framing, angle, lens, subject size/position/pose — nothing
   else.

---

## 1. The angle and framing vocabulary, complete and verbatim

### 1.1 Shot type — the seven chips

Panel heading `Shot type` **[U]**. The chips, left to right, verbatim **[B, `FG` at char 1,083,684 /
U identical]**:

```
Medium · Wide · Close-Up · Low Angle · High Angle · Over Shoulder · Two Shot
```

Each chip is a stored camera pose, not a label. The shipped numbers **[B, `Nx` at char 1,083,028]**:

```javascript
const Nx={
 medium:  {distance:2.6, azimuth:22,  elevation:6,   fov:45, targetY:1.35, showB:false, label:"medium shot"},
 wide:    {distance:7,   azimuth:25,  elevation:4,   fov:38, targetY:1.2,  showB:false, label:"wide shot"},
 closeup: {distance:1.3, azimuth:16,  elevation:2,   fov:45, targetY:1.55, showB:false, label:"close-up"},
 low:     {distance:3.5, azimuth:20,  elevation:-14, fov:50, targetY:1.1,  showB:false, label:"low-angle shot"},
 high:    {distance:4.5, azimuth:20,  elevation:16,  fov:45, targetY:1.1,  showB:false, label:"high-angle shot"},
 ots:     {distance:2.8, azimuth:200, elevation:8,   fov:40, targetY:1.5,  showB:true,  label:"over-the-shoulder shot"},
 two:     {distance:6,   azimuth:18,  elevation:5,   fov:42, targetY:1.2,  showB:true,  label:"two shot"}
}
```

`showB:true` adds the second subject. `label` is the tool's own lowercase name for the pose, but it
is **not** what reaches the prompt — the prompt gets the measured shot size instead (§1.2), which is
why the seven presets resolve to only six different opening phrases (see the resolved table in
`refs/…/derived_tables.md` §5). Measured live, one click each **[U]**:

| Chip tapped | Frame read-out that appeared |
|---|---|
| `Medium` | `MEDIUM SHOT · FRONT · EYE LEVEL · 28MM` |
| `Wide` | `WIDE SHOT · FRONT · EYE LEVEL · 35MM` |
| `Close-Up` | `CLOSE-UP · FRONT · EYE LEVEL · 28MM` |
| `Low Angle` | `MEDIUM-WIDE SHOT · FRONT · GROUND LEVEL · 24MM` |
| `High Angle` | `WIDE SHOT · FRONT · HIGH ANGLE · 28MM` |
| `Over Shoulder` | `MEDIUM SHOT · BACK · HIGH ANGLE · 35MM` |
| `Two Shot` | `WIDE SHOT · FRONT · EYE LEVEL · 28MM` |

**The chip name is not the shot size it delivers.** `Low Angle` is a `medium-wide shot`; `High
Angle` is a `wide shot`. Anyone treating these as "just an angle" gets a framing change too. **~**

### 1.2 Shot size — seven auto-derived labels (there is no shot-size control)

There is no size picker anywhere. Shot size is measured from the frustum height at the subject and
printed as one of seven labels **[B, `vG`, offset 1,065,457]**:

| label (verbatim) | second half of the same function — the texture / DoF clause it attaches to the prompt |
|---|---|
| `extreme close-up` | `ultra-realistic skin texture with visible pores and micro-detail, tack-sharp eyes, shallow depth of field` |
| `close-up` | `ultra-realistic skin texture and fine facial detail, soft background blur, shallow depth of field` |
| `medium close-up` | `natural skin and fabric texture, clear facial detail, shallow depth of field` |
| `medium shot` | `balanced detail on the subject and the surrounding space, moderate depth of field` |
| `medium-wide shot` | `the full figure with the environment clearly visible, deep focus` |
| `wide shot` | `full body in a richly detailed environment, deep focus` |
| `extreme wide shot` | `a small figure within a vast, highly detailed environment, epic sense of scale, deep focus` |

The metric **[B]**: `S = 1.8 / (2 · d · tan(fov/2))`, where `d` is the distance from the shot camera
to the point **1.3 m above the ground at the subject's position**, and `1.8` is the tool's assumed
subject height. So `S` is the subject's height expressed as a fraction of the frame height at the
subject. Bands (derived, `refs/…/derived_tables.md` §3): ≥2.8 extreme close-up, 1.6 close-up, 1.15
medium close-up, 0.8 medium shot, 0.52 medium-wide, 0.3 wide, else extreme wide.

Note the paired design: **the shot-size word appears twice in every image prompt** — once in the
opening phrase ("medium shot at eye level") and once at the end as a texture/DoF clause. That second
copy is the one that actually steers detail and blur, and it is why an "extreme close-up" prompt
carries "visible pores and micro-detail" while a "wide shot" carries "deep focus". When you write
these by hand, keep both halves. **~**

### 1.3 Camera height → seven angle labels (metres, absolute camera height)

Lens is a slider; height is not. Height is whatever the camera orbit, the `Q/E` keys or the dolly
leave it at, and the tool names the result from the camera's **world Y in metres** **[B, `mG`, offset
1,064,471]**:

| camera Y | label (verbatim) | prompt phrase that replaces it |
|---|---|---|
| < 0.45 m | `ground level` | `a dramatic ground-level angle looking up at the subject` |
| 0.45–0.95 m | `knee level` | `a low knee-level angle looking up at the subject` |
| 0.95–1.25 m | `hip level` | `a low hip-level angle` |
| 1.25–1.50 m | `chest level` | `chest level` |
| 1.50–1.80 m | `eye level` | `eye level` |
| 1.80–2.50 m | `high angle` | `a high angle looking down at the subject` |
| ≥ 2.50 m | `overhead` | `a directly overhead bird's-eye view looking down at the subject` |

Two things to carry over to hand-written prompts:

- **The label and the phrase are not the same words.** For `eye level` and `chest level` the phrase is
  the bare label; for everything else the phrase is a sentence fragment with an implied camera-to-
  subject relationship ("looking up at", "looking down at"). Only the phrase is what the model reads.
- **`overhead` starts at 2.5 m** **[B]**, which is a standing height plus one step, not a real
  bird's-eye. A camera at 2.5–3 m on a 1.8 m subject produces a mild high angle, but the prompt will
  assert `a directly overhead bird's-eye view`. **~** If you block a true overhead, fine; if you
  merely raise the camera, check that the read-out did not flip to `overhead` and overstate it — this
  is the single most likely way to get a top-down shot you did not block.

### 1.4 View / facing → the subject-orientation labels

Computed from the subject's own facing vector, not from the camera's label **[B, `gG`, offset
1,064,993]**:

| subject-to-camera relationship | caption label | prompt phrase |
|---|---|---|
| facing the camera | `front` | `seen from the front, the face toward the camera` |
| back to the camera | `back` | `seen from directly behind, the back of the head toward the camera` |
| three-quarter toward camera | `front ¾ R` / `front ¾ L` | `a three-quarter front view from the right` / `… from the left` |
| three-quarter away | `rear ¾ R` / `rear ¾ L` | `a three-quarter rear view from the right` / `… from the left` |
| side-on | `right profile` / `left profile` | `a right-side profile view` / `a left-side profile view` |

Verified live: rotating the subject from 0° to −40° flipped the read-out from `FRONT` to
`FRONT ¾ R`, and 170° gave `BACK`; 40° stayed `FRONT` **[U]**. The thresholds are `|dot| > 0.85`
front/back, `|dot| > 0.34` three-quarter, otherwise profile **[B]**.

This is the tool's **eyeline** vocabulary, and it is the only eyeline handling there is: the prompt
states where the face is pointing *relative to the camera* and never asks the model to turn a head.
There are no `eyeline`, `headroom`, `looking room` or `lead room` labels anywhere in the bundle (0
hits each, case-insensitive) — **not stated**.

### 1.5 Lens — one slider, nine quotable focal lengths

The `Camera` card holds exactly two controls **[U]**:

```
Lens (FOV)                  45°
Recenter on subject
```

- `Lens (FOV)` is a range input, `min 14`, `max 90`, `step 1`, unit `°` **[B, char 1,094,078]**,
  default 45°.
- `Recenter on subject` re-derives the camera pose from the subject's bounding box **[B, `GG`]**.

It is a **horizontal field of view**, not a focal length and not a zoom: the bundle converts it to a
35 mm-equivalent focal length for a 24 mm-wide sensor and snaps to a nine-value ladder
**[B, `CB`, offset 1,064,326]**:

```javascript
function CB(n){const t=12/Math.tan(n*Math.PI/180/2);return [14,18,24,28,35,50,85,100,135].reduce((r,s)=>Math.abs(s-t)<Math.abs(r-t)?s:r)}
```

The prompt prints the snapped value followed by `lens` — `28mm lens` — and there is no other lens
language in the app. Because the snapping is coarse, the slider's 77 positions map onto 9 quoted
values (42°–49° all print `28mm lens`); the full band table is in
`refs/…/derived_tables.md` §1. **If you want a specific quoted focal length, pick the band, not the
number.** **~**

Only one shipped image model adds an aperture: `Flux 2` is flagged `numericLens:true` **[B]** and
turns `28mm lens` into `28mm lens at f/2.2` (§2.3). Every other model prints `mm lens` with no
aperture, and there is no aperture control — **not stated**.

### 1.6 Subject controls (position, facing, second subject, camera lock)

Heading `Subject` (or `Subjects` with two) **[U]**. Per subject **[B, `Lw`]**:

| control (verbatim) | range | meaning |
|---|---|---|
| `Left / right` | −4 … 4, step 0.1 | metres of X (lateral) placement |
| `Depth` | −4 … 4, step 0.1 | metres of Z (toward/away from the camera) placement |
| `Rotate` | −180 … 180°, step 1 | the subject's own facing — this is what drives §1.4 |

Plus:
- `＋ Add second subject` / per-subject `✕` (`Remove subject`) **[U]**. Subject 2 defaults to
  `a man in a dark coat`; Subject 1 defaults to `a young woman in a tan coat` **[B, chars 1,087,488 /
  1,087,438]**.
- A camera-icon toggle per subject, tooltip `Lock camera onto Subject 1` / `Subject 2` **[B]** — it
  swaps which subject the shot camera and the read-out target.
- Character models (dropdown `Mannequin (Mixamo)` is the default) **[B, `bw`]**:
  `Mannequin (Mixamo)` · `X Bot (three.js)` · `Stylized (rigged)` · `Figure (rigged)` · `Robot (rigged)`.
  These are proxies for scale and pose only; they never enter the prompt.
- Pose library, behind the `✥ Pose` button on a selected character (`Pose Studio · Subject 1`),
  with `Apply pose`, `Reset pose`, `Save pose` and tiles whose **prompt phrases** are shipped
  verbatim **[B, `rc`]**: `Default` (empty phrase) · `Alert` → `standing alert and tense, weight
  forward, watchful and ready` · `Crouching` → `crouched low to the ground in a three-point stance
  with one hand touching the floor` · `Fallen` → `collapsed and lying on the ground, having fallen` ·
  `Fight` → `in a combat stance with fists raised, braced to fight` · `Kneeling` → `kneeling down on
  one knee` · `Pistol kneeling` → `kneeling on one knee while aiming a handgun forward with both
  hands` · `Sad` → `slumped and dejected with the head lowered and shoulders dropped, sorrowful body
  language` · `Sleeping` → `lying down on the ground, asleep`. Custom poses are saved in
  `localStorage["shotstage_poses"]` and always have an empty prompt phrase **[B]** — a saved pose
  contributes a body, never a sentence.

### 1.7 Viewport read-outs and overlays

| element | verbatim | what it does |
|---|---|---|
| Caption | `MEDIUM SHOT · FRONT · EYE LEVEL · 28MM` | the read-out, live, under the frame **[U]** |
| Caption formula | `` `${yt.sizeLabel.toUpperCase()} · ${yt.viewShort.toUpperCase()} · ${yt.levelLabel.toUpperCase()} · ${Y}MM` `` | **[B, char 1,089,024]** — shot size · facing · height · lens |
| Overlay toggle `▦` | title `Rule of thirds` | draws a **2×2 third-line grid only** — a display aid, no snapping, and it never enters the exported frame: the export re-renders the 3D canvas at 1920×1080 rather than screenshotting the DOM **[B, CSS + export path]** |
| Overlay toggle `Aa` | title `Burn view label into exported frame` | default **on**; burns the caption into the PNG **[B]** |
| View switch | `Shot view` / `Bird's-eye` | `Bird's-eye` is the top-down blocking/plan view; `Shot view` is the camera **[U]** |
| Navigation hint | `WASD move · drag look · scroll dolly · Q/E down·up` | **[U]** |
| Plan-mode hint | `Drag the pucks to move the camera & characters` | **[U]** |
| Pose-mode hint | `Pose mode · drag the joint handles · click Done when finished` | **[U]** |
| Failure state | `The 3D scene failed to load.` + `Retry` | **[B]** |
| Loading | `Loading scene… 0%` | **[B]** |

**There is no roll.** The camera's rotation is written as yaw/pitch with `rotation.z` forced to
zero and pitch clamped to ±(90°−0.05°) **[B, `wG` at char 1,069,779 / drag handler at char
1,069,953]**, so a Dutch angle cannot be blocked, cannot be read out and is absent from the
vocabulary — 0 hits for
`Dutch` in the bundle. Drag sensitivity is 0.0026 rad/px, dolly 0.0015 units/px of wheel, and
drag-look is free (not orbit-locked) **[B]**. **not stated**: the height band `high angle` also
covers a *tilted* camera and a *lowered one*, i.e. the label depends on camera height only, never on
tilt.

### 1.8 The four prompt-panel fields that are free text (the whole extent of the override surface)

Panel heading `Prompt` **[U]**, in this order **[B, `Prompt` h3 at char 1,094,900]**:

```
Image | Video            (segmented control)
Model                    (dropdown)
☐ I have a character sheet
☐ I have an environment sheet
Subject                  (text; "Subject 1" when two are blocked)
Subject 2                (text, second subject only)
Environment              (text)
Camera move              (dropdown, VIDEO MODE ONLY)
Custom camera move       (text, only when the move = Custom…; placeholder "describe the camera move")
Look / style             (text)
Generate
```

- Image models **[B, `Bw`]**: `Nano Banana Pro` · `Nano Banana 2` · `GPT Image 2` (default) ·
  `Seedream 5.0` · `Flux 2` (the only `numericLens` model, `flavor:"fine film grain, high
  micro-detail"`).
- Video models **[B, `Pw`]**: `Seedance 2.0` (default, `flavor:"one continuous shot"`) · `Kling 3.0`
  (`flavor:"one continuous shot"`) · `Veo 3.1` (`audio:true`) · `Wan 2.7` · `Minimax Hailuo`
  (`flavor:"natural physics and subtle facial emotion"`) · `Grok Imagine 1.5`.
- `Camera move` — the 17 options, verbatim and in this order **[U, bundle `UG` at char 1,084,429]**:
  `Static / locked-off` · `Push-in (dolly in)` (the shipped default) · `Pull-out (dolly out)` ·
  `Pan left` · `Pan right` · `Tilt up` · `Tilt down` · `Tracking / follow` · `Orbit / arc` ·
  `Crane up` · `Crane down` · `Handheld` · `Crash zoom in` · `Dolly-zoom (vertigo)` · `Whip pan` ·
  `Aerial / drone` · `Custom…`
- Defaults shipped: Subject 1 `a young woman in a tan coat`, Environment `a sunlit modern living
  room`, Look / style `moody cinematic lighting` **[B]**. There is no lighting control: the "look" is
  whatever you type, and it arrives in the prompt as a bare adjective clause ("Moody cinematic
  lighting"). **~** For a shot you intend to cut against another, type the same string twice rather
  than typing a synonym.

### 1.9 The exported frame

`Download frame` saves **`shotstage-frame.png`**: `renderColor(1920,1080)`, 4× MSAA, color space set,
aspect forced to 16:9 for the render **[B, `bG` at char 1,072,577 / export `oe` at char 1,089,137]**.
With the
`Aa` toggle on (its default) a bar is composited across the bottom **6 %** of the frame
(`rgba(0,0,0,0.62)`) with the caption centred in white, 600-weight Inter at ~42 % of the bar height
**[B]**. The frame recovered for this document is 1920 × 1080 RGBA, 293,783 bytes, and its bar reads
`CLOSE-UP · FRONT · EYE LEVEL · 28MM` **[U]** — see
`refs/…/exported_reference_frame_1920x1080.png`.

The look of that frame is itself part of the vocabulary's meaning: a featureless white proxy mannequin
inside a plain grey open box (two walls meeting at a visible corner edge, a dark floor, no props, no
set dressing), shadowed onto the backdrop. It reads as scale and staging and nothing else, which is
exactly how the prompt describes it (§2).

---

## 2. The auto-written prompt

Both templates are single template literals in one function, `yG` **[B, char 1,066,376]**. There is
no LLM involved: every clause is either a control's value, a lookup from §1, or a fixed sentence.

### 2.1 The image template, verbatim

```
Photorealistic cinematic film still, ${t} at ${A}, ${s}, ${S}. Use the attached blocking frame ONLY as a camera and staging guide — it fixes the exact framing, this camera angle, the lens, and the subject's position, size and body pose. The plain grey box around the subject (its walls, floor, ceiling and seams) is a depth-and-blocking scaffold only: do NOT reproduce it or any of its surfaces. ${b} ${B}${D} Replace the entire setting with that environment and place the subject fully within it, naturally grounded, with perspective and scale that match the blocking frame. ${ww(c)}${w}${h?", "+h:""}, natural light, 16:9.
```

### 2.2 The video template, verbatim

```
Cinematic ${t} at ${A}, ${s}, ${S}. Use the blocking frame ONLY as a camera and staging guide for the first frame — it fixes the framing, this camera angle, and the subject's position, size and body pose. The plain grey box around the subject (its walls, floor, ceiling and seams) is a depth-and-blocking scaffold only: do NOT reproduce it or any of its surfaces. ${b} ${B}${D} Replace the entire setting with that environment and place the subject fully within it, naturally grounded, with perspective and scale matching the blocking frame. Camera move: ${f||"static, locked-off shot"}. ${ww(c)}${I}${w}${h?", "+h:""}, 16:9.
```

### 2.3 The fields, in the order the template emits them

| slot | source | emits |
|---|---|---|
| `Photorealistic cinematic film still, ` / `Cinematic ` | mode | fixed opener; the word changes with the mode |
| `${t}` | measured shot size (§1.2) | `medium shot` |
| ` at ` `${A}` | measured camera height (§1.3) | `eye level` — sometimes as long as `a dramatic ground-level angle looking up at the subject` |
| `, ` `${s}` | measured facing (§1.4) | `seen from the front, the face toward the camera` |
| `, ` `${S}` | lens, snapped (§1.5) | `28mm lens`; `28mm lens at f/2.2` for `Flux 2` only |
| the frame sentence | fixed | *image:* `Use the attached blocking frame ONLY as a camera and staging guide — it fixes the exact framing, this camera angle, the lens, …` — *video:* `Use the blocking frame ONLY as a camera and staging guide for the first frame — it fixes the framing, …` |
| the scaffold sentence | fixed | `The plain grey box around the subject (its walls, floor, ceiling and seams) is a depth-and-blocking scaffold only: do NOT reproduce it or any of its surfaces.` |
| `${b}` | subject(s) | `Subject: …` / `Two subjects. Subject 1: … Subject 2: …` / `Use the character sheet as the reference for the character and overall style.` |
| `${B}` | pose (if set) / two-subject | `The subject is <pose phrase>, exactly matching the body pose in the blocking frame.` / `Each subject exactly matches their own body pose and placement shown in the blocking frame.` |
| `${D}` | environment | `Environment: <your text>.` or `Use the environment sheet as the reference for the location.` |
| `Replace the entire setting …` | fixed | the environment swap instruction; **image** ends `…that match the blocking frame.`, **video** `…matching the blocking frame.` — the two templates genuinely differ in these words |
| `Camera move: ${f}` | the 17-option dropdown, **video only** | the option string verbatim (`Orbit / arc`), or your typed text, or `static, locked-off shot` if the field is empty |
| `${ww(c)}` | Look / style, first letter capitalised | `Moody cinematic lighting` |
| `${I}` | video models flagged `audio:true` | `, with natural ambient sound` — emitted by the wrapper `` e.audio?`, with natural ambient sound`:"" `` (present in both `Veo 3.1` captures) |
| `${w}` | model `flavor` | emitted as `, ` + flavor: `, fine film grain, high micro-detail` (`Flux 2`), `, one continuous shot` (Seedance 2.0 / Kling 3.0), `, natural physics and subtle facial emotion` (Hailuo) |
| `${h}` | the measured shot-size texture / DoF clause (§1.2) | `, balanced detail on the subject and the surrounding space, moderate depth of field` — the template's own `, ` prefix supplies the comma |
| `, natural light, 16:9.` | fixed tail | image mode: `…, moderate depth of field, natural light, 16:9.` Video mode drops `natural light` and closes the flavour clause straight into the aspect: `…, moderate depth of field, 16:9.` |

Score the whole thing as **five blocks in a fixed order**: (1) what kind of image + shot size +
camera height + facing + lens; (2) how to use and what to discard from the reference frame;
(3) who is in it and in what pose; (4) replace the environment, keep the perspective; (5) style,
model flavour, texture/DoF, aspect.

### 2.4 The branches (what changes when a control changes)

| control | effect on the string |
|---|---|
| mode `Image` → `Video` | opener `Photorealistic cinematic film still` → `Cinematic`; frame sentence → "for the first frame" wording; tail loses `natural light`; a `Camera move:` slot appears; the setting sentence switches `that match` → `matching` |
| model `Flux 2` (image) | `mm lens` → `mm lens at f/2.2`; appends `, fine film grain, high micro-detail` |
| model `Veo 3.1` (video) | appends `, with natural ambient sound` |
| model `Seedance 2.0` / `Kling 3.0` | appends `, one continuous shot` |
| `☑ I have a character sheet` | `Subject: …` is **deleted**, replaced by `Use the character sheet as the reference for the character and overall style.` |
| `☑ I have an environment sheet` | `Environment: …` is deleted, replaced by `Use the environment sheet as the reference for the location.` |
| `＋ Add second subject` | `Subject: …` → `Two subjects. Subject 1: … Subject 2: …` plus `Each subject exactly matches their own body pose and placement shown in the blocking frame.` |
| a pose is applied | inserts `The subject is <pose phrase>, exactly matching the body pose in the blocking frame.` right after the subject clause |
| `Camera move = Static / locked-off` | prints that literal string — the fallback `static, locked-off shot` is only used when the field is empty **[B]** |
| `Camera move = Custom…` | your typed text replaces the option string wholesale |

### 2.5 The prompt as captured from the live app

Six full prompts (image and video mode, `GPT Image 2`, `Flux 2`, `Veo 3.1`, character-sheet on/off,
two subjects, a custom camera move) are saved verbatim, with their input state, in
`refs/…/live_exported_prompts.md`. The default single-subject image prompt is **889 characters**, and
that is representative: this is a long, highly specified prompt whose first third is entirely about
how to treat the reference frame.

---

## 3. What the 3D blocking approach implies for prompt writers

### 3.1 What the exported frame is for

It is a **staging and perspective document**, not a look reference. The prompt is explicit, and it is
worth internalising the exact division it draws:

- **What the frame carries** (the prompt says the frame "fixes" it): *the exact framing, this camera
  angle, the lens, and the subject's position, size and body pose* (image wording); *the framing, this
  camera angle, and the subject's position, size and body pose* (video wording). Concretely: how much
  of the subject is in frame and where, which way it faces relative to the camera, the perspective and
  apparent scale relationships, and the silhouette of the pose.
- **What the frame does not carry** (the prompt instructs the model to delete it): the entire grey
  box — "its walls, floor, ceiling and seams" — and by extension its materials, its lighting, its
  colour. The environment is re-declared in words, and the instruction to re-place the subject is
  repeated: *"Replace the entire setting with that environment and place the subject fully within it,
  naturally grounded, with perspective and scale that match the blocking frame."*
- **How the frame is delivered**: it is *attached* in image mode ("the attached blocking frame") and
  it is *the first frame* in video mode. The video wording scopes the frame's authority to the first
  frame only, which is the correct scope for first-frame-conditioned video models: everything after
  frame one is the model's motion, which is why the motion lives in the separate `Camera move:` clause.
- **What is deliberately not in the frame** (and so must always be in the words): the character's
  identity and wardrobe (optional character sheet, or the `Subject:` sentence), the environment
  (optional environment sheet, or the `Environment:` sentence), and the look (`Look / style`).

That is the whole trick of the tool: the frame removes the need to describe *geometry*, so the prompt
spends its words on *content and treatment* — and the words that would otherwise be spent on staging
("a woman stands three-quarter to camera in a wide shot") are replaced by a picture.

### 3.2 How to reuse the frame

- **One frame per shot, always attached with the prompt it came from.** The prompt's frame sentence
  and the frame are a matched pair: the sentence names the things the frame is allowed to decide. A
  frame pasted under a hand-written prompt that also describes framing is a conflict, not an
  instruction. **~**
- **Two refs are better than one.** A blocked frame plus a character sheet is the tool's own intended
  stack (the `☑ I have a character sheet` branch exists for exactly that), and the prompt's two "use X
  as the reference for Y" sentences keep them from being blended. Do not attach the blocking frame to
  a model that treats extra images as *style* refs and then complain that the grey box survived — the
  scaffold sentence is fighting that model, and it can lose. **~**
- **Keep the read-out in the file.** Burning the label (`Aa`) makes the frame self-documenting for a
  later sequence, and it is the only record of which of the seven measured labels was in force when
  the prompt was written — the numbers drift as soon as anyone nudges the camera. **~**
- **Re-block rather than re-word to change framing.** Because the shot size, height and facing are
  measured, the reliable way to get "make it a tighter low angle" is to move the camera chip, not to
  edit the sentence. **~**

### 3.3 Practical order of operations

1. **Block.** Pick a shot chip (§1.1; remember the chip ≠ the size), set `Lens (FOV)`, then place the
   subject(s) with `Left / right` + `Depth` + `Rotate`, apply a pose if the body matters, and turn on
   `▦` while composing. Check the caption — it is the ground truth for what the prompt will say.
2. **Export the frame.** `Aa` on, `Download frame` → `shotstage-frame.png`, 1920 × 1080, caption
   burned in. This is the asset that survives into every downstream tool.
3. **Prompt.** Choose `Image` or `Video`, choose the model (this is what decides aperture, flavour
   strings and the ambient-sound clause), fill `Subject` / `Environment` / `Look / style`, tick the
   sheet boxes **only** if you really are attaching those sheets, set a `Camera move` in video mode,
   then `Generate` — the prompt lands on the clipboard automatically.
4. **Generate.** In the tool's own flow, `Create in Higgsfield →`; in practice, attach the frame and
   paste the prompt into any model that accepts a reference image or a first frame.
5. **Keep the pair together.** Store `shotstage-frame.png` next to its prompt text and the caption
   line. The caption (`MEDIUM SHOT · FRONT · EYE LEVEL · 28MM`) is the one-line summary of the whole
   setup and the fastest way to see, weeks later, which shots in a sequence can cut together.

**~** For a multi-shot sequence, block all the frames in one session with the *same* `Environment` and
`Look / style` strings so the shots share a world, and vary only the chip, the subject placement and
the lens — that is the axis the blocking tool actually controls.

---

## 4. Shootable table

In every table below, the **label** and **phrase** columns are the tool's own words (`[B]`, verified
`[U]` where marked); the three right-hand columns are **general film craft added by this document
(~)**. The tool states nothing about any of them — no page on the site describes what a "low-angle
shot" does to a viewer.

### 4.1 Shot size (no control: measured from distance and lens)

| size (label) | phrase the prompt prints | what it does to the viewer ~ | when it is right ~ | the classic misuse ~ |
|---|---|---|---|---|
| `extreme close-up` | `extreme close-up` | collapses the world to a detail; intimacy or pressure; the body becomes texture | a decision, a lie, a wound, a thought turning | used as a beauty shot, or held long enough that the lack of place becomes confusing |
| `close-up` | `close-up` | face as landscape; the viewer reads thought, not action | emotion is the event of the shot | no eyeline or headroom discipline, so the face floats; cutting straight from a wide with no transition beat |
| `medium close-up` | `medium close-up` | conversation register; face plus gesture, some place | dialogue, interviews, reaction inside a scene | carrying it as the default, which flattens a sequence and wastes the wide |
| `medium shot` | `medium shot` | the standard "person doing something" view; readable hands and face | the workhorse: blocks and reframes a scene while keeping body language | used for everything, so the cut points stop meaning anything |
| `medium-wide shot` | `medium-wide shot` | full figure with context; proximity plus place | introducing a person in an environment; staging actions with space | crowding the subject so the environment reads as clutter |
| `wide shot` | `wide shot` | body placed in a detailed world; the viewer sees relationships, not feelings | establishing, geography, isolation, scale | used to establish a *place the scene never uses again*; subject so small the shot has no subject |
| `extreme wide shot` | `extreme wide shot` | scale overwhelms the person; epic or nihilistic | loneliness, awe, a punchline of helplessness | used as an opener without a second shot to land the geography |

### 4.2 Camera height / angle (no control: read from the camera's height in metres)

| camera Y | label | phrase the prompt prints | what it does to the viewer ~ | when it is right ~ | the classic misuse ~ |
|---|---|---|---|---|---|
| < 0.45 m | `ground level` | `a dramatic ground-level angle looking up at the subject` | subject looms; the viewer is on the floor, small and exposed | threat, worship, a child's eye view, insects-and-shoes detail | used for menace when the scene wants sympathy — the same shot asserts dominance regardless |
| 0.45–0.95 m | `knee level` | `a low knee-level angle looking up at the subject` | mild heroic lift; legs and hips dominate | a walk, a stride, an entr'acte beat; a "rising" moment | as a default because the camera was left on a low tripod, then reading as unintentional heroism |
| 0.95–1.25 m | `hip level` | `a low hip-level angle` | slightly below the face; the body reads as a mass | action, dance, physical comedy, most dance-floor and corridor work | carried through dialogue, where the missing eye contact reads as evasion |
| 1.25–1.50 m | `chest level` | `chest level` | near-neutral; slightly formal, slightly powerful | portraiture with authority; a figure at a desk or a lectern | confused with eye level, so a scene reverses its power balance without meaning to |
| 1.50–1.80 m | `eye level` | `eye level` | the neutral contract: no power implied either way | dialogue, interviews, anything that must feel even-handed | treated as "no choice" — it *is* a choice, and it is the one that makes the viewer a peer |
| 1.80–2.50 m | `high angle` | `a high angle looking down at the subject` | subject is reduced, contained, watched, judged | vulnerability, surveillance, comedy of incompetence, a character under pressure | used for sympathy scenes and accidentally reading as judgement |
| ≥ 2.50 m | `overhead` | `a directly overhead bird's-eye view looking down at the subject` | the subject becomes a diagram — geometry, pattern, plan | tacticians, choreography, a fate the character cannot see | **the tool's own trap**: at 2.5–3 m this label fires but the shot is *not* overhead, and the model is told it is **~** |

### 4.3 View / facing (no control: read from the subject's rotation relative to the camera)

| label | phrase the prompt prints | what it does to the viewer ~ | when it is right ~ | the classic misuse ~ |
|---|---|---|---|---|
| `front` | `seen from the front, the face toward the camera` | direct address; the viewer is spoken to | confrontation, confession, direct narration | over-used in dialogue so nobody ever looks away, and the sequence loses interiority |
| `front ¾ R` / `front ¾ L` | `a three-quarter front view from the right` / `… from the left` | the classic angle: face plus depth plus near shoulder; the viewer is beside and in front | almost all narrative dialogue and portraits | picked arbitrarily per shot inside one scene, so eyelines and screen direction flip between cuts |
| `right profile` / `left profile` | `a right-side profile view` / `a left-side profile view` | the person becomes a shape; thought is interior, address is absent | a character looking past the frame, arriving/departing, refusal | used for dialogue, where the missing eye makes the listener feel ignored |
| `rear ¾ R` / `rear ¾ L` | `a three-quarter rear view from the right` / `… from the left` | the viewer follows; the subject leads and cannot see us | walking away in a decision, journey, pursuit, dread closing in | used where the subject's face was the point, so the performance is thrown away |
| `back` | `seen from directly behind, the back of the head toward the camera` | the viewer is with the subject going in; blind, committed | entering, thresholds, an OTS over the shoulder, "into the unknown" | as an establishing view of a character we have not met — the viewer cannot identify anyone |

The tool's `Over Shoulder` chip resolves to `BACK · HIGH ANGLE` at 35 mm (§1.1), which is the
industrial version of this row: near head in frame, target facing away, camera just above head height.

### 4.4 Lens (one slider; these are the nine values it can quote)

| quoted after snapping | FOV band | what it does to the viewer ~ | when it is right ~ | the classic misuse ~ |
|---|---|---|---|---|
| `100mm`, `85mm` | 14–20° | compression; the background crowds the subject; face flattened and abstracted from its space | portraits, isolating a subject from a crowd, heat and claustrophobia | used on a face that needed context, so the person appears pasted onto a smeared backdrop |
| `50mm`, `35mm` | 21–41° | 35–50 mm: near-human perspective; the "neutral" pair | the safe, honest coverage of almost any scene | assumed to be a 50 mm when the slider is at 32–41° and the geometry is 35 mm |
| `28mm`, `24mm` | 42–59° | mild wide; you are in the room with the subject; perspective starts to talk | interiors, ensembles, movement through space, the tool's default 45°→28 mm | used *because* it is the default, so a whole sequence carries one unconsidered perspective |
| `18mm`, `14mm` | 60–90° | strong wide; distortion, speed, vertigo, the room swallowing the person | action, panic, subjective rush, huge spaces, close-quarters fight work | used for faces at close range, where the nose-and-chin stretch is read as a mistake, not a decision |

---

## 5. Sources

### 5.1 Network

| URL | Bytes | sha256 / note |
|---|---|---|
| `https://aicameracontrol.com/` | 1,632 | HTML shell; title `Camera Control`, meta/og/twitter descriptions quoted in §0 |
| `https://aicameracontrol.com/assets/index-DN-fk3zO.js` | 1,102,627 | `e4cce2c4edc8abd989b3be88f62ccfa2dc6a1cc899402eb0757fcd679bbee99b` — **byte-identical** to the pre-saved copy, so every `[B]` offset below refers to the live build. `last-modified: Thu, 10 Sep 2026 05:21:44 GMT`, `etag "efbeda67641b6047378d2ce04ccf90a9"`, served by Vercel |
| `https://aicameracontrol.com/assets/index-DxCPBBMy.css` | 28,878 | confirms `.thirds`, `.film-frame`, `.caption`, `.viewmode` behaviour (grid is a display overlay, 16:9 stage) |
| `https://higgsfield.ai/?fpr=dankieft&fp_sid=fable` | — | the app's only outbound link (`Create in Higgsfield →`); **not** fetched |

### 5.2 Local files (`research/refs/direction/camera-angles/`)

| File | Bytes | What it is |
|---|---|---|
| `source_bundle.js` | 1,102,627 | the shipped app bundle as downloaded (also the pre-existing capture; hash above) |
| `source_index_shell.html` | 1,632 | the HTML shell, including the meta/og copy |
| `source_bundle_app_logic_slice.js` | 38,325 | contiguous slice of the bundle from char 1,064,300 to end: the lens/height/facing/size functions, presets, prompt builder, caption, export, and the whole UI |
| `source_bundle_extracted_labels.md` | 14,305 | every vocabulary array, all four lookup functions, both prompt templates, the caption and export code, the field list and the outbound link — quoted verbatim in code blocks |
| `derived_tables.md` | 6,898 | computed tables: FOV→focal-length bands, height bands, size bands, facing thresholds, and the seven presets resolved and **checked against the live captions** |
| `live_exported_prompts.md` | 9,267 | six full prompts as printed by the live app, with the input state for each |
| `ui_render_live.md` | 527 | text of the rendered app (JS-executing fetch), used to confirm the labels byte-for-byte against the bundle |
| `exported_reference_frame_1920x1080.png` | 293,783 | the app's own exported reference frame (1920×1080 RGBA, caption burned in) |
| `probe_commands.sh` | 4,170 | the exact commands used to re-capture bundle, render, frame and prompts |

Total ≈ 1.47 MB.

**Methods, honestly:** the bundle was read with Python regex over the raw text (the saved copy and
the live download hash-match, so the offsets are reproducible); the UI was driven with the
`browser-use` CLI in a real browser (dropdowns needed a full
`pointerdown/mousedown/pointerup/mouseup/click` sequence, they ignore a bare `.click()`); the exported
prompts and the exported PNG were read out of the live DOM and decoded from the modal's data URL;
the vocabulary was cross-checked between bundle and rendered UI, with no disagreements found.

**Not obtained:** the pose branch of the prompt was **not** triggered live. The `✥ Pose` button only
renders once a character is selected by clicking it in the 3D viewport, and repeated synthetic clicks
never landed on the character's hit box. That branch (the `The subject is <pose phrase>…` sentence and
the nine pose phrases) is quoted from the shipped template and shipped pose array, and is marked as
such in §1.6 and §2.4.

### 5.3 What the site does NOT state

The tool publishes **no craft guidance at all**: no docs page, no tutorial, no example gallery, no
explanation of what any chip, label or lens does, no description of the four measurement functions,
and no text about how the exported frame should be used beyond the prompt sentences themselves. The
following gaps are the ones that will bite anyone adopting this vocabulary by hand:

1. **No effect language.** Nothing on the site says a low angle implies power, or that `overhead`
   fires from 2.5 m. §4's effect/right/misuse columns are this document's additions and are general
   film craft, not the tool's.
2. **No tables.** The preset numbers, the height bands, the size bands, the facing thresholds and the
   FOV→focal-length snapping are all shipped code, never published. They are derived in
   `refs/…/derived_tables.md`.
3. **No aspect-ratio control.** `16:9` is hard-coded in both prompt templates and in the frame render;
   there is no square or vertical option anywhere.
4. **No roll / Dutch angle.** `rotation.z` is forced to 0 and pitch is clamped **[B]**; `Dutch` has 0
   hits in the bundle. The tool cannot express it, so the vocabulary cannot either.
5. **No aperture except one model.** Only `Flux 2` prints `at f/2.2`; no shutter, ISO, ND, frame rate
   or sensor language exists. Depth of field is only ever implied by the shot-size clause (§1.2).
6. **No eyeline or headroom handling.** Zero hits for `eyeline`, `headroom`, `looking room`,
   `lead room`. The `▦` grid is a display aid with no snapping and no data behind it.
7. **No subject-distance control.** Distance is implied by the dolly (scroll) and by where you drag
   the camera; the seven presets are the only stored distances. The distance that drives the shot-size
   label is measured to a fixed 1.3 m height at the target subject, never to the subject's actual
   eyeline **[B]**.
8. **No camera-move field in image mode**, and the 17 moves are a flat list with no speed, duration,
   easing, distance or end-state — how far a push-in goes is not expressed anywhere, and the string
   reaches the video model as-is.
9. **No lighting, grading or negative-prompt control.** `Look / style` is one free-text box; its string
   is inserted with only its first letter capitalised.
10. **No seed, no repeatability, no scene export.** The block itself (camera pose, subject placement,
    poses) is never written to a file: the only outputs are the PNG, the caption burned into it, and
    the prompt string on the clipboard.
11. **No statement of what happens on a model's side.** Which external models honour a first frame,
    how they reconcile it with the "discard the grey box" sentence, and whether the character sheet
    competes with the blocking frame — **not stated**, and out of the tool's hands.
12. **The tool's own inconsistency, left as shipped:** the seven chips are named for *angles and
    framings* but the read-outs they produce do not match those names (§1.1), and the video template
    really does say `matching the blocking frame` where the image template says `that match the
    blocking frame`. Both are quoted here as shipped rather than normalised.
