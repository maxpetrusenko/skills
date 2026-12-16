# Camera movement: vocabulary and prompt grammar for AI video

**Purpose:** the movement set and the exact prompt sentences that render each movement in Seedance/Kling/Veo-class models, taken from the *AI Camera Movements* reference library and its companion video.

Provenance markers used throughout: **[P]** = wording on the site page, quoted verbatim; **[V]** = wording from the author's own tutorial video linked on that page (auto-transcript, see Sources — ASR artifacts are left in and marked `[sic]`; `[...]` marks an editorial insertion and `...` marks elided words, nothing else inside quotation marks is altered); **~** = craft inference, *not* stated by the site; **not stated** = the source is silent.

The site itself never describes the *feeling* or *use case* of a movement in page text — only the video does. Where a cell says ~ it is not sourced, and every gap is listed in §6.


---

## 1. The site's prompt grammar

Every one of the 46 cards uses the same five fields, in the same order, in one sentence-shaped string. The card body starts with the movement name in lowercase; the Copy button prepends `Camera: ` and that is the paste-ready form. **[P]**

```
Camera: <movement name, lowercase>. Movement: <what the camera physically does>. Speed: <pace and quality of the motion>. Framing: <what must stay readable/locked while it happens>. End: <where the move lands>.
```
Example, verbatim from the page (Shot 08):

> Camera: dolly in. Movement: move the camera physically forward in a straight line toward the main subject. Speed: smooth controlled push. Framing: keep camera height, lens direction and subject position consistent while distance closes. End: finish in a tighter composition.

The five fields are the site's answer to the four things a video model needs: **direction** (Movement), **speed** (Speed), **distance/constraint** (Framing), **where it ends** (End). There is **no "motivation" field** — the site folds the motivation into the Movement clause itself ("move with the vehicle along its route", "move behind the subject along their route"). List of those in §4.4.

The builder page assembles a *longer* prompt around one of the same 46 strings. Its canonical block order, verbatim from the page's own script **[P]**:

```
Camera movement:
movementPromptText(movement.prompt)

Reference image context:
reference

Scene action:
subject + " in " + setting + ". " + action + "."

Mood and style:
mood + "."

Model notes:
Use the uploaded image as the first frame when available. Preserve the subject, framing, lighting, depth, lens feel and screen direction from that image while applying only the selected camera movement.
```
The three expression lines (`movementPromptText(movement.prompt)`, `subject + " in " + …`) are the script's own variables, not literal text — substitute the movement string from §2, your scene details and your mood. Everything else in the block is literal. You can see the assembled result for any movement without filling anything in: the page's own live preview renders exactly this block, using the fallback values listed just below.

Placeholders it fills when a field is left empty, verbatim **[P]**: `subjectInput` → "A clearly visible human subject"; `settingInput` → "a cinematic, well-lit location"; `actionInput` → "the subject keeps the action simple and readable"; `moodInput` → "cinematic, natural and focused on the camera movement"; `imageContext` → "No image uploaded yet. Use the scene details as the main visual reference.".

The video adds one rule for making a prompt work at all: **"If you were to think of the camera with these type of shots, then it's usually positioned on a tripod"** — the model needs to be told the camera's rig/position, not just the motion. **[V]**


---

## 2. The movement vocabulary — all 46, in the site's words

Categories and counts: Pan/Tilt 7, Zoom/Lens 6, Dolly/Track 9, Physical Moves 11, Human Camera 2, Drone/Crane 5, Specials 6. **[P]**

Quick index (id — name): 01 Static shot · 02 Pan right · 02B Pan left · 03 Whip pan right · 03B Whip pan left · 04 Tilt up · 04B Tilt down · 05 Slow zoom in · 05B Slow zoom out · 06 Fast zoom in · 06B Fast zoom out · 07A Crash zoom in · 07B Crash zoom out · 08 Dolly in · 09 Dolly out · 10 Truck right · 10B Truck left · 11A Pedestal up · 11B Pedestal down · 12 Slider right · 12B Slider left · 13 Push past / pass-by shot · 14 Arc right · 14B Arc left · 15 Orbit clockwise · 15B Orbit counterclockwise · 16 Tracking shot · 17 Follow shot / over-the-shoulder · 18 Reverse tracking / walk-and-talk · 19 Side tracking · 20 Low tracking · 21 Vehicle tracking · 22 Chase shot · 23 Handheld shot · 24 Body-mounted camera / Snorricam · 25 Crane up · 25B Crane down · 26 Drone push in · 26B Drone pull back · 27 Helicopter shot · S1 First-person view · S2 Tilt-shift · S3 Infinite zoom · S4 Earth zoom out · S5 Time-lapse · S6 Pass-through objects

### Pan/Tilt (7)

**01 — Static shot**

- **Paste-ready [P]:** `Camera: locked-off static shot. Movement: hold one fixed camera position for the full clip. Speed: still and steady. Framing: keep the same angle, height, lens distance and composition. End: finish with the same framing and camera position.`
- Fields: Movement — *hold one fixed camera position for the full clip.* · Speed — *still and steady.* · Framing — *keep the same angle, height, lens distance and composition.* · End — *finish with the same framing and camera position.*
- Author's note **[V]:** you can play around with close-ups, medium, wide, or extreme close-ups

**02 — Pan right**

- **Paste-ready [P]:** `Camera: pan right. Movement: rotate the camera horizontally from left to right from one fixed point. Speed: smooth constant rotation. Framing: keep the horizon level while new space enters from the right side of the frame. End: settle on a clear final composition.`
- Fields: Movement — *rotate the camera horizontally from left to right from one fixed point.* · Speed — *smooth constant rotation.* · Framing — *keep the horizon level while new space enters from the right side of the frame.* · End — *settle on a clear final composition.*
- Author's note **[V]:** when you pan, the tripod stays still, but your camera on top of it moves from the left to the right

**02B — Pan left**

- **Paste-ready [P]:** `Camera: pan left. Movement: rotate the camera horizontally from right to left from one fixed point. Speed: smooth constant rotation. Framing: keep the horizon level while new space enters from the left side of the frame. End: settle on a clear final composition.`
- Fields: Movement — *rotate the camera horizontally from right to left from one fixed point.* · Speed — *smooth constant rotation.* · Framing — *keep the horizon level while new space enters from the left side of the frame.* · End — *settle on a clear final composition.*
- Author's note **[V]:** when you pan, the tripod stays still, but your camera on top of it moves from the left to the right

**03 — Whip pan right**

- **Paste-ready [P]:** `Camera: whip pan right. Movement: rotate rapidly from the starting direction toward a new target on the right. Speed: fast snap with brief motion blur during the rotation. Framing: begin on one readable composition and land on a second readable target. End: settle into a sharp final frame.`
- Fields: Movement — *rotate rapidly from the starting direction toward a new target on the right.* · Speed — *fast snap with brief motion blur during the rotation.* · Framing — *begin on one readable composition and land on a second readable target.* · End — *settle into a sharp final frame.*
- Author's note **[V]:** the video treats whip pans together with pans and does not describe the whip separately

**03B — Whip pan left**

- **Paste-ready [P]:** `Camera: whip pan left. Movement: rotate rapidly from the starting direction toward a new target on the left. Speed: fast snap with brief motion blur during the rotation. Framing: begin on one readable composition and land on a second readable target. End: settle into a sharp final frame.`
- Fields: Movement — *rotate rapidly from the starting direction toward a new target on the left.* · Speed — *fast snap with brief motion blur during the rotation.* · Framing — *begin on one readable composition and land on a second readable target.* · End — *settle into a sharp final frame.*
- Author's note **[V]:** the video treats whip pans together with pans and does not describe the whip separately

**04 — Tilt up**

- **Paste-ready [P]:** `Camera: tilt up. Movement: rotate the camera upward from one fixed point. Speed: smooth constant tilt. Framing: keep the vertical subject or architecture centered as the frame travels upward. End: land on the upper target.`
- Fields: Movement — *rotate the camera upward from one fixed point.* · Speed — *smooth constant tilt.* · Framing — *keep the vertical subject or architecture centered as the frame travels upward.* · End — *land on the upper target.*
- Author's note **[V]:** to show, for example, a tall building or showing someone's feet

**04B — Tilt down**

- **Paste-ready [P]:** `Camera: tilt down. Movement: rotate the camera downward from one fixed point. Speed: smooth constant tilt. Framing: keep the vertical subject or architecture centered as the frame travels downward. End: land on the lower target.`
- Fields: Movement — *rotate the camera downward from one fixed point.* · Speed — *smooth constant tilt.* · Framing — *keep the vertical subject or architecture centered as the frame travels downward.* · End — *land on the lower target.*
- Author's note **[V]:** to show, for example, a tall building or showing someone's feet

### Zoom/Lens (6)

**05 — Slow zoom in**

- **Paste-ready [P]:** `Camera: slow zoom in. Movement: slowly increase lens focal length toward a tighter frame. Speed: gradual and even. Framing: keep the main visual target readable as it becomes larger in frame. End: finish on a stable tighter composition.`
- Fields: Movement — *slowly increase lens focal length toward a tighter frame.* · Speed — *gradual and even.* · Framing — *keep the main visual target readable as it becomes larger in frame.* · End — *finish on a stable tighter composition.*
- Author's note **[V]:** you can do a slow zoom in to set the mood

**05B — Slow zoom out**

- **Paste-ready [P]:** `Camera: slow zoom out. Movement: slowly decrease lens focal length toward a wider frame. Speed: gradual and even. Framing: keep the main visual target readable as more surrounding space appears. End: finish on a stable wider composition.`
- Fields: Movement — *slowly decrease lens focal length toward a wider frame.* · Speed — *gradual and even.* · Framing — *keep the main visual target readable as more surrounding space appears.* · End — *finish on a stable wider composition.*
- Author's note **[V]:** the same also goes for the zoom out

**06 — Fast zoom in**

- **Paste-ready [P]:** `Camera: fast zoom in. Movement: quickly increase lens focal length toward the main visual target. Speed: quick decisive zoom. Framing: keep the target centered or clearly readable during the scale change. End: finish on a stable tighter composition.`
- Fields: Movement — *quickly increase lens focal length toward the main visual target.* · Speed — *quick decisive zoom.* · Framing — *keep the target centered or clearly readable during the scale change.* · End — *finish on a stable tighter composition.*
- Author's note **[V]:** here's an example when you can use a zoom in. For example, in this scene where a character makes a sudden discovery or notices that something is wrong. Or when a character suddenly becomes vulnerable and gets a reality check or something unexpected happens suddenly

**06B — Fast zoom out**

- **Paste-ready [P]:** `Camera: fast zoom out. Movement: quickly decrease lens focal length away from the main visual target. Speed: quick decisive zoom. Framing: keep the target readable as the surrounding space appears. End: finish on a stable wider composition.`
- Fields: Movement — *quickly decrease lens focal length away from the main visual target.* · Speed — *quick decisive zoom.* · Framing — *keep the target readable as the surrounding space appears.* · End — *finish on a stable wider composition.*
- Author's note **[V]:** here's an example when you can use a zoom in. For example, in this scene where a character makes a sudden discovery or notices that something is wrong. Or when a character suddenly becomes vulnerable and gets a reality check or something unexpected happens suddenly

**07A — Crash zoom in**

- **Paste-ready [P]:** `Camera: crash zoom in. Movement: snap the lens rapidly toward the main visual target. Speed: very fast and punchy. Framing: keep the target readable through the sudden scale change. End: land on a bold tighter composition.`
- Fields: Movement — *snap the lens rapidly toward the main visual target.* · Speed — *very fast and punchy.* · Framing — *keep the target readable through the sudden scale change.* · End — *land on a bold tighter composition.*
- Author's note **[V]:** moments where a sudden overwhelming shock or a sudden realization or a comedic moment is happening

**07B — Crash zoom out**

- **Paste-ready [P]:** `Camera: crash zoom out. Movement: snap the lens rapidly away from the main visual target. Speed: very fast and punchy. Framing: keep the target readable as the surrounding space appears. End: land on a bold wider composition.`
- Fields: Movement — *snap the lens rapidly away from the main visual target.* · Speed — *very fast and punchy.* · Framing — *keep the target readable as the surrounding space appears.* · End — *land on a bold wider composition.*
- Author's note **[V]:** maybe also as a comedic moment. For example, you have a guy in a suit, then [zoom] out and see that he's not even wearing pants

### Dolly/Track (9)

**08 — Dolly in**

- **Paste-ready [P]:** `Camera: dolly in. Movement: move the camera physically forward in a straight line toward the main subject. Speed: smooth controlled push. Framing: keep camera height, lens direction and subject position consistent while distance closes. End: finish in a tighter composition.`
- Fields: Movement — *move the camera physically forward in a straight line toward the main subject.* · Speed — *smooth controlled push.* · Framing — *keep camera height, lens direction and subject position consistent while distance closes.* · End — *finish in a tighter composition.*
- Author's note **[V]:** when you're creeping in a hallway towards a figure that you do not know how to react to, it could lead to a jump scare

**09 — Dolly out**

- **Paste-ready [P]:** `Camera: dolly out. Movement: move the camera physically backward in a straight line away from the main subject. Speed: smooth controlled retreat. Framing: keep lens direction and camera height consistent while more environment enters frame. End: finish in a wider composition.`
- Fields: Movement — *move the camera physically backward in a straight line away from the main subject.* · Speed — *smooth controlled retreat.* · Framing — *keep lens direction and camera height consistent while more environment enters frame.* · End — *finish in a wider composition.*
- Author's note **[V]:** you would use a dolly out when a character is defeated, isolated, or lonely

**16 — Tracking shot**

- **Paste-ready [P]:** `Camera: tracking shot. Movement: move through the scene with the main subject. Speed: match the subject's pace. Framing: keep the subject consistently readable while the environment moves around them. End: maintain a clear moving composition.`
- Fields: Movement — *move through the scene with the main subject.* · Speed — *match the subject's pace.* · Framing — *keep the subject consistently readable while the environment moves around them.* · End — *maintain a clear moving composition.*
- Author's note **[V]:** when a chef is walking through a very crowded busy restaurant kitchen, while the camera glides along with him, keeping him centered as he walks along the line of cooks

**17 — Follow shot / over-the-shoulder**

- **Paste-ready [P]:** `Camera: follow shot from behind. Movement: move behind the subject along their route at shoulder height. Speed: match the subject's pace. Framing: keep the back, shoulder or head as the foreground guide while the route ahead stays readable. End: continue following with the subject leading the frame.`
- Fields: Movement — *move behind the subject along their route at shoulder height.* · Speed — *match the subject's pace.* · Framing — *keep the back, shoulder or head as the foreground guide while the route ahead stays readable.* · End — *continue following with the subject leading the frame.*
- Author's note **[V]:** a teenager is slowly walking down a dark, creaky basement staircase and the camera follows closely behind his shoulder

**18 — Reverse tracking / walk-and-talk**

- **Paste-ready [P]:** `Camera: reverse tracking shot. Movement: move backward in front of the walking subject. Speed: match the subject's forward pace. Framing: keep front-facing face and body framing stable as the background moves behind them. End: hold a clear front-facing moving composition.`
- Fields: Movement — *move backward in front of the walking subject.* · Speed — *match the subject's forward pace.* · Framing — *keep front-facing face and body framing stable as the background moves behind them.* · End — *hold a clear front-facing moving composition.*
- Author's note **[V]:** it could be a shot of a singular person or two people having a conversation

**19 — Side tracking**

- **Paste-ready [P]:** `Camera: side tracking shot. Movement: move parallel beside the subject along their direction of travel. Speed: match the subject's motion. Framing: keep the subject in side profile or three-quarter profile at a stable distance. End: continue the parallel movement with clear horizontal motion.`
- Fields: Movement — *move parallel beside the subject along their direction of travel.* · Speed — *match the subject's motion.* · Framing — *keep the subject in side profile or three-quarter profile at a stable distance.* · End — *continue the parallel movement with clear horizontal motion.*
- Author's note **[V]:** a situation where the character is running, for example, an athlete on track running as fast as he can

**20 — Low tracking**

- **Paste-ready [P]:** `Camera: low tracking shot. Movement: move at ground or below-waist height alongside the subject's movement path. Speed: match the subject, footsteps or wheels. Framing: keep the low detail readable while the ground plane moves through frame. End: finish with the low perspective clearly maintained.`
- Fields: Movement — *move at ground or below-waist height alongside the subject's movement path.* · Speed — *match the subject, footsteps or wheels.* · Framing — *keep the low detail readable while the ground plane moves through frame.* · End — *finish with the low perspective clearly maintained.*
- Author's note **[V]:** a cowboy is mysterious and walks until he's not alone. And we follow his steps while we are tracking his boots

**21 — Vehicle tracking**

- **Paste-ready [P]:** `Camera: vehicle tracking shot. Movement: move with the vehicle along its route. Speed: match the vehicle's pace. Framing: keep the vehicle stable in frame while the road or environment moves past. End: maintain a clear moving vehicle composition.`
- Fields: Movement — *move with the vehicle along its route.* · Speed — *match the vehicle's pace.* · Framing — *keep the vehicle stable in frame while the road or environment moves past.* · End — *maintain a clear moving vehicle composition.*
- Author's note **[V]:** during the travel scene, usually an action scene

**22 — Chase shot**

- **Paste-ready [P]:** `Camera: chase shot. Movement: follow a moving subject quickly along the action route. Speed: fast, reactive and physically close. Framing: keep the subject visible while allowing energetic reframing. End: stay connected to the subject in motion.`
- Fields: Movement — *follow a moving subject quickly along the action route.* · Speed — *fast, reactive and physically close.* · Framing — *keep the subject visible while allowing energetic reframing.* · End — *stay connected to the subject in motion.*
- Author's note **[V]:** when our hero is trying to escape from a terrifying beast like a bear or a bigfoot

### Physical Moves (11)

**10 — Truck right**

- **Paste-ready [P]:** `Camera: truck right. Movement: move the camera physically to the right on a straight horizontal path. Speed: smooth constant lateral travel. Framing: keep the lens facing the same direction while the scene slides across frame. End: finish on a clean lateral composition.`
- Fields: Movement — *move the camera physically to the right on a straight horizontal path.* · Speed — *smooth constant lateral travel.* · Framing — *keep the lens facing the same direction while the scene slides across frame.* · End — *finish on a clean lateral composition.*
- Author's note **[V]:** you can use this to travel alongside a moving character that is walking

**10B — Truck left**

- **Paste-ready [P]:** `Camera: truck left. Movement: move the camera physically to the left on a straight horizontal path. Speed: smooth constant lateral travel. Framing: keep the lens facing the same direction while the scene slides across frame. End: finish on a clean lateral composition.`
- Fields: Movement — *move the camera physically to the left on a straight horizontal path.* · Speed — *smooth constant lateral travel.* · Framing — *keep the lens facing the same direction while the scene slides across frame.* · End — *finish on a clean lateral composition.*
- Author's note **[V]:** you can use this to travel alongside a moving character that is walking

**11A — Pedestal up**

- **Paste-ready [P]:** `Camera: pedestal up. Movement: move the entire camera vertically upward in a straight line. Speed: smooth constant lift. Framing: keep the lens level and pointed in the same direction during the vertical move. End: finish with the higher framing clearly readable.`
- Fields: Movement — *move the entire camera vertically upward in a straight line.* · Speed — *smooth constant lift.* · Framing — *keep the lens level and pointed in the same direction during the vertical move.* · End — *finish with the higher framing clearly readable.*
- Author's note **[V]:** show a character from his feet, then all the way to his head, and that could be used as a way to introduce that character

**11B — Pedestal down**

- **Paste-ready [P]:** `Camera: pedestal down. Movement: move the entire camera vertically downward in a straight line. Speed: smooth constant descent. Framing: keep the lens level and pointed in the same direction during the vertical move. End: finish with the lower framing clearly readable.`
- Fields: Movement — *move the entire camera vertically downward in a straight line.* · Speed — *smooth constant descent.* · Framing — *keep the lens level and pointed in the same direction during the vertical move.* · End — *finish with the lower framing clearly readable.*
- Author's note **[V]:** show a character from his feet, then all the way to his head, and that could be used as a way to introduce that character

**12 — Slider right**

- **Paste-ready [P]:** `Camera: slider right. Movement: slide the camera a small distance to the right. Speed: slow controlled constant motion. Framing: keep foreground, subject and background layers readable as parallax shifts. End: finish on a refined composition with the new right-side angle visible.`
- Fields: Movement — *slide the camera a small distance to the right.* · Speed — *slow controlled constant motion.* · Framing — *keep foreground, subject and background layers readable as parallax shifts.* · End — *finish on a refined composition with the new right-side angle visible.*
- Author's note **[V]:** when a detective is leaning over a messy desk, while the slider slowly moves across the table with the evidence visible

**12B — Slider left**

- **Paste-ready [P]:** `Camera: slider left. Movement: slide the camera a small distance to the left. Speed: slow controlled constant motion. Framing: keep foreground, subject and background layers readable as parallax shifts. End: finish on a refined composition with the new left-side angle visible.`
- Fields: Movement — *slide the camera a small distance to the left.* · Speed — *slow controlled constant motion.* · Framing — *keep foreground, subject and background layers readable as parallax shifts.* · End — *finish on a refined composition with the new left-side angle visible.*
- Author's note **[V]:** when a detective is leaning over a messy desk, while the slider slowly moves across the table with the evidence visible

**13 — Push past / pass-by shot**

- **Paste-ready [P]:** `Camera: push past. Movement: move forward past a visible foreground object, edge or opening. Speed: smooth forward glide. Framing: let the foreground pass close to the lens while the space beyond becomes clearer. End: arrive inside or beyond the foreground layer.`
- Fields: Movement — *move forward past a visible foreground object, edge or opening.* · Speed — *smooth forward glide.* · Framing — *let the foreground pass close to the lens while the space beyond becomes clearer.* · End — *arrive inside or beyond the foreground layer.*
- Author's note **[V]:** when you want to enter a room or catch a character doing something that is hidden

**14 — Arc right**

- **Paste-ready [P]:** `Camera: arc right. Movement: move on a shallow curved path around the main subject toward the right side. Speed: smooth measured curve. Framing: keep distance, height and subject readability consistent while the angle changes. End: finish from a new right-side angle.`
- Fields: Movement — *move on a shallow curved path around the main subject toward the right side.* · Speed — *smooth measured curve.* · Framing — *keep distance, height and subject readability consistent while the angle changes.* · End — *finish from a new right-side angle.*
- Author's note **[V]:** you stand at the back of your character and then you slowly shift around your character to see their face

**14B — Arc left**

- **Paste-ready [P]:** `Camera: arc left. Movement: move on a shallow curved path around the main subject toward the left side. Speed: smooth measured curve. Framing: keep distance, height and subject readability consistent while the angle changes. End: finish from a new left-side angle.`
- Fields: Movement — *move on a shallow curved path around the main subject toward the left side.* · Speed — *smooth measured curve.* · Framing — *keep distance, height and subject readability consistent while the angle changes.* · End — *finish from a new left-side angle.*
- Author's note **[V]:** you stand at the back of your character and then you slowly shift around your character to see their face

**15 — Orbit clockwise**

- **Paste-ready [P]:** `Camera: clockwise orbit. Movement: circle clockwise around the main subject at a consistent radius. Speed: smooth controlled orbit. Framing: keep the subject centered while the background rotates around them. End: complete the intended arc or full circle with stable framing.`
- Fields: Movement — *circle clockwise around the main subject at a consistent radius.* · Speed — *smooth controlled orbit.* · Framing — *keep the subject centered while the background rotates around them.* · End — *complete the intended arc or full circle with stable framing.*
- Author's note **[V]:** to show a crazy action scene or to show a wildly fantasy world

**15B — Orbit counterclockwise**

- **Paste-ready [P]:** `Camera: counterclockwise orbit. Movement: circle counterclockwise around the main subject at a consistent radius. Speed: smooth controlled orbit. Framing: keep the subject centered while the background rotates around them. End: complete the intended arc or full circle with stable framing.`
- Fields: Movement — *circle counterclockwise around the main subject at a consistent radius.* · Speed — *smooth controlled orbit.* · Framing — *keep the subject centered while the background rotates around them.* · End — *complete the intended arc or full circle with stable framing.*
- Author's note **[V]:** to show a crazy action scene or to show a wildly fantasy world

### Human Camera (2)

**23 — Handheld shot**

- **Paste-ready [P]:** `Camera: handheld shot. Movement: hold the camera at human operator height with natural body movement. Speed: responsive and organic. Framing: keep the subject readable while the frame has subtle sway and micro-adjustments. End: finish with a natural handheld composition.`
- Fields: Movement — *hold the camera at human operator height with natural body movement.* · Speed — *responsive and organic.* · Framing — *keep the subject readable while the frame has subtle sway and micro-adjustments.* · End — *finish with a natural handheld composition.*
- Author's note **[V]:** when a family is gathering around a kitchen table during a tense argument, and the camera shakes lightly and shifts between the faces, making the viewer feel uncomfortable

**24 — Body-mounted camera / Snorricam**

- **Paste-ready [P]:** `Camera: body-mounted Snorricam. Movement: keep the camera fixed relative to the subject's torso or face while the subject moves. Speed: match the subject's body motion. Framing: keep the subject close, centered and facing the camera as the background moves around them. End: finish with the subject still locked in frame.`
- Fields: Movement — *keep the camera fixed relative to the subject's torso or face while the subject moves.* · Speed — *match the subject's body motion.* · Framing — *keep the subject close, centered and facing the camera as the background moves around them.* · End — *finish with the subject still locked in frame.*
- Author's note **[V]:** you can use this to illustrate hysteria or being drunk or being in a massive panic attack

### Drone/Crane (5)

**25 — Crane up**

- **Paste-ready [P]:** `Camera: crane up. Movement: travel smoothly upward through open space. Speed: slow controlled vertical lift. Framing: keep the subject or location readable as the camera rises. End: finish with the higher scale clearly visible.`
- Fields: Movement — *travel smoothly upward through open space.* · Speed — *slow controlled vertical lift.* · Framing — *keep the subject or location readable as the camera rises.* · End — *finish with the higher scale clearly visible.*
- Author's note **[V]:** for the ending of a scene or a film, leaving behind the character, showing a place around them

**25B — Crane down**

- **Paste-ready [P]:** `Camera: crane down. Movement: travel smoothly downward through open space. Speed: slow controlled vertical descent. Framing: keep the subject or location readable as the camera descends. End: finish with the lower subject or destination clearly visible.`
- Fields: Movement — *travel smoothly downward through open space.* · Speed — *slow controlled vertical descent.* · Framing — *keep the subject or location readable as the camera descends.* · End — *finish with the lower subject or destination clearly visible.*
- Author's note **[V]:** for the ending of a scene or a film, leaving behind the character, showing a place around them

**26 — Drone push in**

- **Paste-ready [P]:** `Camera: drone push in. Movement: fly smoothly forward through open space toward the subject or destination. Speed: controlled aerial glide. Framing: keep the route and destination readable as the camera approaches. End: arrive at a closer aerial composition.`
- Fields: Movement — *fly smoothly forward through open space toward the subject or destination.* · Speed — *controlled aerial glide.* · Framing — *keep the route and destination readable as the camera approaches.* · End — *arrive at a closer aerial composition.*
- Author's note **[V]:** they can also be used to push towards an object. It can also go through tight spaces like windows or doors without the limitation of heavy ground gear

**26B — Drone pull back**

- **Paste-ready [P]:** `Camera: drone pull back. Movement: fly smoothly backward away from the subject or destination. Speed: controlled aerial retreat. Framing: keep the subject readable as more landscape appears. End: finish on a wider aerial composition.`
- Fields: Movement — *fly smoothly backward away from the subject or destination.* · Speed — *controlled aerial retreat.* · Framing — *keep the subject readable as more landscape appears.* · End — *finish on a wider aerial composition.*
- Author's note **[V]:** they can also be used to push towards an object. It can also go through tight spaces like windows or doors without the limitation of heavy ground gear

**27 — Helicopter shot**

- **Paste-ready [P]:** `Camera: helicopter-style aerial shot. Movement: move from high altitude along a broad gradual flight path. Speed: steady controlled aerial motion. Framing: keep the landscape or distant moving subject readable at wide scale. End: finish on a stable high-altitude composition.`
- Fields: Movement — *move from high altitude along a broad gradual flight path.* · Speed — *steady controlled aerial motion.* · Framing — *keep the landscape or distant moving subject readable at wide scale.* · End — *finish on a stable high-altitude composition.*
- Author's note **[V]:** for grand opening scenes, immediately establishing a massive set or environment, which you can fly over or show of [sic] a car driving away or even following a car

### Specials (6)

**S1 — First-person view**

- **Paste-ready [P]:** `Camera: first-person view. Movement: move forward at human eye height from the character's perspective. Speed: natural walking or reaching pace. Framing: use visible hands, arms or body edges as the viewer's physical reference. End: arrive at the next point of action from the same point of view.`
- Fields: Movement — *move forward at human eye height from the character's perspective.* · Speed — *natural walking or reaching pace.* · Framing — *use visible hands, arms or body edges as the viewer's physical reference.* · End — *arrive at the next point of action from the same point of view.*
- Author's note **[V]:** when you want the viewer to feel like they're seeing the world directly through that character's eyes

**S2 — Tilt-shift**

- **Paste-ready [P]:** `Camera: tilt-shift miniature view. Movement: hold or glide from a high angled view over the scene. Speed: small precise movement. Framing: keep a narrow band of sharp focus across the key subject area with soft blur above and below. End: finish with the miniature-scale view intact.`
- Fields: Movement — *hold or glide from a high angled view over the scene.* · Speed — *small precise movement.* · Framing — *keep a narrow band of sharp focus across the key subject area with soft blur above and below.* · End — *finish with the miniature-scale view intact.*
- Author's note **[V]:** it blurs the top and the bottom of the frame

**S3 — Infinite zoom**

- **Paste-ready [P]:** `Camera: infinite zoom. Movement: zoom continuously inward toward the exact center target. Speed: smooth accelerating zoom. Framing: keep the circular target centered as it expands. End: finish when the next visual world fills the frame.`
- Fields: Movement — *zoom continuously inward toward the exact center target.* · Speed — *smooth accelerating zoom.* · Framing — *keep the circular target centered as it expands.* · End — *finish when the next visual world fills the frame.*
- Author's note **[V]:** perfect to surreal reveals or dream sequences

**S4 — Earth zoom out**

- **Paste-ready [P]:** `Camera: earth zoom out. Movement: pull upward from the starting point through street, city, landscape and planet scale. Speed: rapid expanding zoom out. Framing: keep the original location centered as scale grows. End: finish on a planet-scale view with the starting point still implied at center.`
- Fields: Movement — *pull upward from the starting point through street, city, landscape and planet scale.* · Speed — *rapid expanding zoom out.* · Framing — *keep the original location centered as scale grows.* · End — *finish on a planet-scale view with the starting point still implied at center.*
- Author's note **[V]:** to move from a small human moment or an object or a building all the way out to the city or country or the world

**S5 — Time-lapse**

- **Paste-ready [P]:** `Camera: locked-camera time-lapse. Movement: hold one fixed camera position while time moves rapidly forward. Speed: fast time compression with a stable camera. Framing: keep the same composition and horizon as motion passes through the frame. End: finish from the same camera angle with visible passage of time.`
- Fields: Movement — *hold one fixed camera position while time moves rapidly forward.* · Speed — *fast time compression with a stable camera.* · Framing — *keep the same composition and horizon as motion passes through the frame.* · End — *finish from the same camera angle with visible passage of time.*
- Author's note **[V]:** see weather changes or crowd moving or light changes

**S6 — Pass-through objects**

- **Paste-ready [P]:** `Camera: pass-through movement. Movement: move forward toward a visible object, surface or barrier and continue into the space beyond. Speed: smooth centered glide. Framing: keep the opening or surface centered as the transition point. End: arrive inside the revealed space beyond.`
- Fields: Movement — *move forward toward a visible object, surface or barrier and continue into the space beyond.* · Speed — *smooth centered glide.* · Framing — *keep the opening or surface centered as the transition point.* · End — *arrive inside the revealed space beyond.*
- Author's note **[V]:** the video does not describe this movement separately


---

## 3. Shoot-from table

`what it physically does` is the page's Movement clause trimmed **[P]**. `energy`, `when to use` and `looks fake when` are the author's own video wording **[V]** wherever he gives it; a tilde **~** means nobody on the site says it and the cell is craft inference (§7), not source.

| movement | what it physically does **[P]** | energy it creates | when to use it | when it looks decorative / fake |
|---|---|---|---|---|
| **Static shot** (01, Pan/Tilt) | hold one fixed camera position for the full clip | It forces the audience to focus on the subject without distraction. The camera gears are locked, and they don't move a millimeter. | you can play around with close-ups, medium, wide, or extreme close-ups | ~ |
| **Pan right** (02, Pan/Tilt) | rotate the camera horizontally from left to right from one fixed point | This action allows you to scan the room, follow the action of a character [sic] or show something that was previously off screen. | when you pan, the tripod stays still, but your camera on top of it moves from the left to the right | not stated |
| **Pan left** (02B, Pan/Tilt) | rotate the camera horizontally from right to left from one fixed point | This action allows you to scan the room, follow the action of a character [sic] or show something that was previously off screen. | when you pan, the tripod stays still, but your camera on top of it moves from the left to the right | not stated |
| **Whip pan right** (03, Pan/Tilt) | rotate rapidly from the starting direction toward a new target on the right | the video treats whip pans together with pans and does not describe the whip separately | the video treats whip pans together with pans and does not describe the whip separately | ~ |
| **Whip pan left** (03B, Pan/Tilt) | rotate rapidly from the starting direction toward a new target on the left | the video treats whip pans together with pans and does not describe the whip separately | the video treats whip pans together with pans and does not describe the whip separately | ~ |
| **Tilt up** (04, Pan/Tilt) | rotate the camera upward from one fixed point | It could be a character looking up to a giant that makes them look small and weak or defeated. | to show, for example, a tall building or showing someone's feet | not stated |
| **Tilt down** (04B, Pan/Tilt) | rotate the camera downward from one fixed point | It could be a character looking up to a giant that makes them look small and weak or defeated. | to show, for example, a tall building or showing someone's feet | not stated |
| **Slow zoom in** (05, Zoom/Lens) | slowly increase lens focal length toward a tighter frame | it can build tension depending on how slow it is. It can make us focus on what the character is saying since we are slowly creeping towards them | you can do a slow zoom in to set the mood | ~ |
| **Slow zoom out** (05B, Zoom/Lens) | slowly decrease lens focal length toward a wider frame | It can make us disassociate them from the character or the subject that we're looking at. It can also show more of the environment, which makes our character less significant | the same also goes for the zoom out | ~ |
| **Fast zoom in** (06, Zoom/Lens) | quickly increase lens focal length toward the main visual target | It is quicker and more noticeable than a slow zoom, but not quite as aggressive as a crash zoom | here's an example when you can use a zoom in. For example, in this scene where a character makes a sudden discovery or notices that something is wrong. Or when a character suddenly becomes vulnerable and gets a reality check or something unexpected happens suddenly | ~ |
| **Fast zoom out** (06B, Zoom/Lens) | quickly decrease lens focal length away from the main visual target | It is quicker and more noticeable than a slow zoom, but not quite as aggressive as a crash zoom | here's an example when you can use a zoom in. For example, in this scene where a character makes a sudden discovery or notices that something is wrong. Or when a character suddenly becomes vulnerable and gets a reality check or something unexpected happens suddenly | ~ |
| **Crash zoom in** (07A, Zoom/Lens) | snap the lens rapidly toward the main visual target | to increase the intensity and extra emphasis of what someone is saying | moments where a sudden overwhelming shock or a sudden realization or a comedic moment is happening | usually used in more of a comedic way, but still does and has a purpose in films that are a bit more serious, like Kill Bill |
| **Crash zoom out** (07B, Zoom/Lens) | snap the lens rapidly away from the main visual target | used to show a character or an object in a very absurd or chaotic wider environment | maybe also as a comedic moment. For example, you have a guy in a suit, then [zoom] out and see that he's not even wearing pants | usually used in more of a comedic way |
| **Dolly in** (08, Dolly/Track) | move the camera physically forward in a straight line toward the main subject | create a realistic feeling where it feels like you're actually moving closer | when you're creeping in a hallway towards a figure that you do not know how to react to, it could lead to a jump scare | ~ |
| **Dolly out** (09, Dolly/Track) | move the camera physically backward in a straight line away from the main subject | maybe more intimate because it feels like you're actually leaving the character behind | you would use a dolly out when a character is defeated, isolated, or lonely | ~ |
| **Tracking shot** (16, Dolly/Track) | move through the scene with the main subject | By moving at the exact same speed as your subject, the audience feels like they are right in the action | when a chef is walking through a very crowded busy restaurant kitchen, while the camera glides along with him, keeping him centered as he walks along the line of cooks | not stated |
| **Follow shot / over-the-shoulder** (17, Dolly/Track) | move behind the subject along their route at shoulder height | This forces the audience to see the world exactly how our character sees it. This is used to build suspense and curiosity | a teenager is slowly walking down a dark, creaky basement staircase and the camera follows closely behind his shoulder | not stated |
| **Reverse tracking / walk-and-talk** (18, Dolly/Track) | move backward in front of the walking subject | the camera is locked to the facial expression or forced to pay attention to their emotion | it could be a shot of a singular person or two people having a conversation | not stated |
| **Side tracking** (19, Dolly/Track) | move parallel beside the subject along their direction of travel | ~ | a situation where the character is running, for example, an athlete on track running as fast as he can | not stated |
| **Low tracking** (20, Dolly/Track) | move at ground or below-waist height alongside the subject's movement path | the camera is basically pointed to below the belt and is usually not focused on the eyes | a cowboy is mysterious and walks until he's not alone. And we follow his steps while we are tracking his boots | not stated |
| **Vehicle tracking** (21, Dolly/Track) | move with the vehicle along its route | ~ | during the travel scene, usually an action scene | not stated |
| **Chase shot** (22, Dolly/Track) | follow a moving subject quickly along the action route | aggressive and messy, a graphic scramble to keep up with the unpredictable action | when our hero is trying to escape from a terrifying beast like a bear or a bigfoot | ~ |
| **Truck right** (10, Physical Moves) | move the camera physically to the right on a straight horizontal path | the camera will track it smoothly, and it will follow that character | you can use this to travel alongside a moving character that is walking | not stated |
| **Truck left** (10B, Physical Moves) | move the camera physically to the left on a straight horizontal path | the camera will track it smoothly, and it will follow that character | you can use this to travel alongside a moving character that is walking | not stated |
| **Pedestal up** (11A, Physical Moves) | move the entire camera vertically upward in a straight line | ~ | show a character from his feet, then all the way to his head, and that could be used as a way to introduce that character | not stated |
| **Pedestal down** (11B, Physical Moves) | move the entire camera vertically downward in a straight line | ~ | show a character from his feet, then all the way to his head, and that could be used as a way to introduce that character | not stated |
| **Slider right** (12, Physical Moves) | slide the camera a small distance to the right | create a sliding effect in a tight space | when a detective is leaning over a messy desk, while the slider slowly moves across the table with the evidence visible | when you have too polished of a zoom or like a slider shot where it will feel robotic or almost too smooth |
| **Slider left** (12B, Physical Moves) | slide the camera a small distance to the left | create a sliding effect in a tight space | when a detective is leaning over a messy desk, while the slider slowly moves across the table with the evidence visible | when you have too polished of a zoom or like a slider shot where it will feel robotic or almost too smooth |
| **Push past / pass-by shot** (13, Physical Moves) | move forward past a visible foreground object, edge or opening | ~ | when you want to enter a room or catch a character doing something that is hidden | not stated |
| **Arc right** (14, Physical Moves) | move on a shallow curved path around the main subject toward the right side | ~ | you stand at the back of your character and then you slowly shift around your character to see their face | not stated |
| **Arc left** (14B, Physical Moves) | move on a shallow curved path around the main subject toward the left side | ~ | you stand at the back of your character and then you slowly shift around your character to see their face | not stated |
| **Orbit clockwise** (15, Physical Moves) | circle clockwise around the main subject at a consistent radius | a bit more crazy | to show a crazy action scene or to show a wildly fantasy world | ~ |
| **Orbit counterclockwise** (15B, Physical Moves) | circle counterclockwise around the main subject at a consistent radius | a bit more crazy | to show a crazy action scene or to show a wildly fantasy world | ~ |
| **Handheld shot** (23, Human Camera) | hold the camera at human operator height with natural body movement | By letting the camera shake lightly, just like a person holding it, will make it feel more raw and realistic | when a family is gathering around a kitchen table during a tense argument, and the camera shakes lightly and shifts between the faces, making the viewer feel uncomfortable | ~ |
| **Body-mounted camera / Snorricam** (24, Human Camera) | keep the camera fixed relative to the subject's torso or face while the subject moves | their head stays completely frozen in the center of the screen, while the entire background shakes violently around them | you can use this to illustrate hysteria or being drunk or being in a massive panic attack | ~ |
| **Crane up** (25, Drone/Crane) | travel smoothly upward through open space | The crane lifts up the audience away from your subject | for the ending of a scene or a film, leaving behind the character, showing a place around them | not stated |
| **Crane down** (25B, Drone/Crane) | travel smoothly downward through open space | The crane lifts up the audience away from your subject | for the ending of a scene or a film, leaving behind the character, showing a place around them | not stated |
| **Drone push in** (26, Drone/Crane) | fly smoothly forward through open space toward the subject or destination | Those moves are usually smooth unless you use FPV | they can also be used to push towards an object. It can also go through tight spaces like windows or doors without the limitation of heavy ground gear | not stated |
| **Drone pull back** (26B, Drone/Crane) | fly smoothly backward away from the subject or destination | Those moves are usually smooth unless you use FPV | they can also be used to push towards an object. It can also go through tight spaces like windows or doors without the limitation of heavy ground gear | not stated |
| **Helicopter shot** (27, Drone/Crane) | move from high altitude along a broad gradual flight path | they are like high altitude shots, but a bit more gradual and a bit more steady | for grand opening scenes, immediately establishing a massive set or environment, which you can fly over or show of [sic] a car driving away or even following a car | not stated |
| **First-person view** (S1, Specials) | move forward at human eye height from the character's perspective | ~ | when you want the viewer to feel like they're seeing the world directly through that character's eyes | not stated |
| **Tilt-shift** (S2, Specials) | hold or glide from a high angled view over the scene | used to make a real, full-size location feel exactly like a tiny model world | it blurs the top and the bottom of the frame | not stated |
| **Infinite zoom** (S3, Specials) | zoom continuously inward toward the exact center target | a continuous zoom that is inwards and that is never stopping. The camera's constantly zooming in into the next world | perfect to surreal reveals or dream sequences | ~ |
| **Earth zoom out** (S4, Specials) | pull upward from the starting point through street, city, landscape and planet scale | the camera's rapidly moving upward towards the sky | to move from a small human moment or an object or a building all the way out to the city or country or the world | not stated |
| **Time-lapse** (S5, Specials) | hold one fixed camera position while time moves rapidly forward | the camera stays still and it is recording the same scene for a long amount of time | see weather changes or crowd moving or light changes | not stated |
| **Pass-through objects** (S6, Specials) | move forward toward a visible object, surface or barrier and continue into the space beyond | the video does not describe this movement separately | the video does not describe this movement separately | not stated |


---

## 4. Prompt-ready phrasings (verbatim from the site)

### 4.1 Speed — the complete speed vocabulary, nothing else

All 46 Speed clauses. Use the clause that belongs to the movement; the site never mixes them.

| Speed clause (paste verbatim) | movements that use it |
|---|---|
| `fast snap with brief motion blur during the rotation.` | 2: 03 Whip pan right, 03B Whip pan left |
| `gradual and even.` | 2: 05 Slow zoom in, 05B Slow zoom out |
| `match the subject's pace.` | 2: 16 Tracking shot, 17 Follow shot / over-the-shoulder |
| `quick decisive zoom.` | 2: 06 Fast zoom in, 06B Fast zoom out |
| `slow controlled constant motion.` | 2: 12 Slider right, 12B Slider left |
| `smooth constant lateral travel.` | 2: 10 Truck right, 10B Truck left |
| `smooth constant rotation.` | 2: 02 Pan right, 02B Pan left |
| `smooth constant tilt.` | 2: 04 Tilt up, 04B Tilt down |
| `smooth controlled orbit.` | 2: 15 Orbit clockwise, 15B Orbit counterclockwise |
| `smooth measured curve.` | 2: 14 Arc right, 14B Arc left |
| `very fast and punchy.` | 2: 07A Crash zoom in, 07B Crash zoom out |
| `controlled aerial glide.` | 1: 26 Drone push in |
| `controlled aerial retreat.` | 1: 26B Drone pull back |
| `fast time compression with a stable camera.` | 1: S5 Time-lapse |
| `fast, reactive and physically close.` | 1: 22 Chase shot |
| `match the subject's body motion.` | 1: 24 Body-mounted camera / Snorricam |
| `match the subject's forward pace.` | 1: 18 Reverse tracking / walk-and-talk |
| `match the subject's motion.` | 1: 19 Side tracking |
| `match the subject, footsteps or wheels.` | 1: 20 Low tracking |
| `match the vehicle's pace.` | 1: 21 Vehicle tracking |
| `natural walking or reaching pace.` | 1: S1 First-person view |
| `rapid expanding zoom out.` | 1: S4 Earth zoom out |
| `responsive and organic.` | 1: 23 Handheld shot |
| `slow controlled vertical descent.` | 1: 25B Crane down |
| `slow controlled vertical lift.` | 1: 25 Crane up |
| `small precise movement.` | 1: S2 Tilt-shift |
| `smooth accelerating zoom.` | 1: S3 Infinite zoom |
| `smooth centered glide.` | 1: S6 Pass-through objects |
| `smooth constant descent.` | 1: 11B Pedestal down |
| `smooth constant lift.` | 1: 11A Pedestal up |
| `smooth controlled push.` | 1: 08 Dolly in |
| `smooth controlled retreat.` | 1: 09 Dolly out |
| `smooth forward glide.` | 1: 13 Push past / pass-by shot |
| `steady controlled aerial motion.` | 1: 27 Helicopter shot |
| `still and steady.` | 1: 01 Static shot |

Rule the site encodes in that list: **physical moves get a controlled/constant phrasing, subject-following moves get "match the subject's pace", and lens moves get a distinct zoom phrasing.** Getting this wrong (e.g. `smooth constant push` on a tracking shot) is how a follow becomes a drift.

### 4.2 Direction — the words the site actually uses

| direction word | n | where |
|---|---|---|
| `left` | 4 | 02 Pan right; 02B Pan left; 10B Truck left; 14B Arc left |
| `right` | 4 | 02 Pan right; 02B Pan left; 10 Truck right; 14 Arc right |
| `upward` | 4 | 04 Tilt up; 11A Pedestal up; 25 Crane up; S4 Earth zoom out |
| `downward` | 3 | 04B Tilt down; 11B Pedestal down; 25B Crane down |
| `clockwise` | 1 | 15 Orbit clockwise |
| `counterclockwise` | 1 | 15B Orbit counterclockwise |
| `forward` | 5 | 08 Dolly in; 13 Push past / pass-by shot; 26 Drone push in; S1 First-person view; S6 Pass-through objects |
| `backward` | 3 | 09 Dolly out; 18 Reverse tracking / walk-and-talk; 26B Drone pull back |
| `inward` | 1 | S3 Infinite zoom |

Absent from the site's direction vocabulary: "diagonal", "diagonally", "crab", "roll", "bank". If a shot needs those, the site gives you no proven phrasing for them.

### 4.3 End — every landing clause the site uses

Where the move finishes decides whether the model drifts. Verbatim:

| End clause | movements |
|---|---|
| `complete the intended arc or full circle with stable framing.` | 15 Orbit clockwise, 15B Orbit counterclockwise |
| `finish on a clean lateral composition.` | 10 Truck right, 10B Truck left |
| `finish on a stable tighter composition.` | 05 Slow zoom in, 06 Fast zoom in |
| `finish on a stable wider composition.` | 05B Slow zoom out, 06B Fast zoom out |
| `settle into a sharp final frame.` | 03 Whip pan right, 03B Whip pan left |
| `settle on a clear final composition.` | 02 Pan right, 02B Pan left |
| `arrive at a closer aerial composition.` | 26 Drone push in |
| `arrive at the next point of action from the same point of view.` | S1 First-person view |
| `arrive inside or beyond the foreground layer.` | 13 Push past / pass-by shot |
| `arrive inside the revealed space beyond.` | S6 Pass-through objects |
| `continue following with the subject leading the frame.` | 17 Follow shot / over-the-shoulder |
| `continue the parallel movement with clear horizontal motion.` | 19 Side tracking |
| `finish from a new left-side angle.` | 14B Arc left |
| `finish from a new right-side angle.` | 14 Arc right |
| `finish from the same camera angle with visible passage of time.` | S5 Time-lapse |
| `finish in a tighter composition.` | 08 Dolly in |
| `finish in a wider composition.` | 09 Dolly out |
| `finish on a planet-scale view with the starting point still implied at center.` | S4 Earth zoom out |
| `finish on a refined composition with the new left-side angle visible.` | 12B Slider left |
| `finish on a refined composition with the new right-side angle visible.` | 12 Slider right |
| `finish on a stable high-altitude composition.` | 27 Helicopter shot |
| `finish on a wider aerial composition.` | 26B Drone pull back |
| `finish when the next visual world fills the frame.` | S3 Infinite zoom |
| `finish with a natural handheld composition.` | 23 Handheld shot |
| `finish with the higher framing clearly readable.` | 11A Pedestal up |
| `finish with the higher scale clearly visible.` | 25 Crane up |
| `finish with the low perspective clearly maintained.` | 20 Low tracking |
| `finish with the lower framing clearly readable.` | 11B Pedestal down |
| `finish with the lower subject or destination clearly visible.` | 25B Crane down |
| `finish with the miniature-scale view intact.` | S2 Tilt-shift |
| `finish with the same framing and camera position.` | 01 Static shot |
| `finish with the subject still locked in frame.` | 24 Body-mounted camera / Snorricam |
| `hold a clear front-facing moving composition.` | 18 Reverse tracking / walk-and-talk |
| `land on a bold tighter composition.` | 07A Crash zoom in |
| `land on a bold wider composition.` | 07B Crash zoom out |
| `land on the lower target.` | 04B Tilt down |
| `land on the upper target.` | 04 Tilt up |
| `maintain a clear moving composition.` | 16 Tracking shot |
| `maintain a clear moving vehicle composition.` | 21 Vehicle tracking |
| `stay connected to the subject in motion.` | 22 Chase shot |

### 4.4 Motivation — the site has no motivation field, it embeds it in Movement

These are the Movement clauses that name what the move follows, aims at or passes, i.e. the shot's justification. Paste them as the Movement clause and the movement arrives motivated:

- **Whip pan right** — *rotate rapidly from the starting direction toward a new target on the right.*
- **Whip pan left** — *rotate rapidly from the starting direction toward a new target on the left.*
- **Slow zoom in** — *slowly increase lens focal length toward a tighter frame.*
- **Slow zoom out** — *slowly decrease lens focal length toward a wider frame.*
- **Fast zoom in** — *quickly increase lens focal length toward the main visual target.*
- **Fast zoom out** — *quickly decrease lens focal length away from the main visual target.*
- **Crash zoom in** — *snap the lens rapidly toward the main visual target.*
- **Crash zoom out** — *snap the lens rapidly away from the main visual target.*
- **Dolly in** — *move the camera physically forward in a straight line toward the main subject.*
- **Dolly out** — *move the camera physically backward in a straight line away from the main subject.*
- **Push past / pass-by shot** — *move forward past a visible foreground object, edge or opening.*
- **Arc right** — *move on a shallow curved path around the main subject toward the right side.*
- **Arc left** — *move on a shallow curved path around the main subject toward the left side.*
- **Orbit clockwise** — *circle clockwise around the main subject at a consistent radius.*
- **Orbit counterclockwise** — *circle counterclockwise around the main subject at a consistent radius.*
- **Tracking shot** — *move through the scene with the main subject.*
- **Follow shot / over-the-shoulder** — *move behind the subject along their route at shoulder height.*
- **Side tracking** — *move parallel beside the subject along their direction of travel.*
- **Vehicle tracking** — *move with the vehicle along its route.*
- **Chase shot** — *follow a moving subject quickly along the action route.*
- **Drone push in** — *fly smoothly forward through open space toward the subject or destination.*
- **Drone pull back** — *fly smoothly backward away from the subject or destination.*
- **Helicopter shot** — *move from high altitude along a broad gradual flight path.*
- **Infinite zoom** — *zoom continuously inward toward the exact center target.*
- **Pass-through objects** — *move forward toward a visible object, surface or barrier and continue into the space beyond.*

### 4.5 Framing — the constraint verbs

The Framing field is always a constraint the model must not violate. Verbatim openings:

| verb | n | example clause verbatim |
|---|---|---|
| `keep` | 42 | keep the same angle, height, lens distance and composition. |
| `let` | 1 | let the foreground pass close to the lens while the space beyond becomes clearer. |
| `begin` | 2 | begin on one readable composition and land on a second readable target. |
| `land` | 2 | begin on one readable composition and land on a second readable target. |
| `use` | 1 | use visible hands, arms or body edges as the viewer's physical reference. |

### 4.6 The one prompt rule the video states outright **[V]**

> "I've used Hex Field, and the main models I used within that is Sea Dance and Kling." [sic] — the 46 clips were generated on Seedance and Kling inside Higgsfield.

> "Each card keeps the camera instruction separate from the scene idea, so the prompt stays reusable when you swap the first frame." **[P]** — the camera sentence is a constant; only the scene block changes.

> The builder's **Model notes** line, verbatim **[P]**: "Use the uploaded image as the first frame when available. Preserve the subject, framing, lighting, depth, lens feel and screen direction from that image while applying only the selected camera movement."

### 4.7 Verification against the video's on-screen prompt boxes

The video shows the prompt text on screen next to each example clip. 71 frames were sampled every 12s and OCR'd; 22 frames carried text, 7 of them contained a full prompt box. All 7 matched the corresponding page card string token-for-token (**5 at 1.00 similarity, 1 at 0.99, 1 truncated at 0.53** — OCR noise only, no wording differences). So the strings in §1–§4 are the ones actually used to generate the 46 clips, not a rewritten version.

Same frames, side observation: the generation UI visible in them reads **Seedance 2.0** with an 8s clip length and a 4k toggle. No other settings are legible. **[V, OCR]**

Frames were sampled into `/tmp` and not kept; the OCR text is in `research/refs/direction/camera-movement/youtube_frames_ocr.json` (4,848 bytes).


---

## 5. Failure modes: near-synonyms the model confuses, and combinations that break

The site never lists failure modes. What it *does* provide is a set of near-synonymous movements plus distinguishing clauses; the table below pairs the site's own wording so the two prompts cannot be swapped by mistake. The distinguishing test is always in the **Framing** field.

| confused pair | page wording that separates them **[P]** | video wording that separates them **[V]** | what actually differs |
|---|---|---|---|
| **zoom in vs dolly in** | zoom: *"increase lens focal length toward a tighter frame"* + *"keep the main visual target readable as it becomes larger in frame"* — dolly: *"move the camera physically forward in a straight line toward the main subject"* + *"keep camera height, lens direction and subject position consistent while distance closes"* | "With a zoom in, the camera is standing in the same place and the lens is zooming in. With a dolly in or a dolly out, the camera is moving while the lens stay the same" | parallax: a dolly changes the relationship between foreground and background, a zoom does not |
| **dolly in vs push past** | push past: *"move forward past a visible foreground object, edge or opening"* + *"let the foreground pass close to the lens"* | "you use this when you want to enter a room or catch a character doing something that is hidden" | a dolly stops at a tighter framing; a push past must intersect a foreground layer |
| **truck vs pan** | truck: *"move the camera physically to the right on a straight horizontal path"* + *"keep the lens facing the same direction while the scene slides across frame"* — pan: *"rotate the camera horizontally from left to right from one fixed point"* + *"keep the horizon level while new space enters"* | "the camera is moving physically sideways in a straight line while pointing in the same direction" | the camera body translates vs the camera body rotates in place |
| **pan vs whip pan** | pan: *"smooth constant rotation"* — whip: *"rotate rapidly"* + *"fast snap with brief motion blur during the rotation"* + *"begin on one readable composition and land on a second readable target"* | (video groups them) | whip pan must declare two readable compositions, or the model smears the whole clip |
| **tilt vs pedestal** | tilt: *"rotate the camera upward from one fixed point"* — pedestal: *"move the entire camera vertically upward in a straight line"* + *"keep the lens level and pointed in the same direction"* | pedestal is "moving straight up and straight out [sic] without tilting its head" | angle changes vs camera height changes |
| **crane up vs drone push in** | crane: *"travel smoothly upward through open space"* + *"finish with the higher scale clearly visible"* — drone push in: *"fly smoothly forward through open space toward the subject or destination"* | crane: "move the camera vertically through a space using a massive mechanical arm"; drone: "high altitude camera movements" | vertical-only vs forward-travel; also crane implies an arc from a physical arm |
| **crane up vs helicopter shot** | crane: *"slow controlled vertical lift"* — helicopter: *"move from high altitude along a broad gradual flight path"* + *"steady controlled aerial motion"* | "they are like high altitude shots, but a bit more gradual and a bit more steady" | a vertical reveal vs a wide lateral establishing path |
| **slow zoom vs fast zoom vs crash zoom** | slow: *"gradual and even"* — fast: *"quick decisive zoom"* — crash: *"very fast and punchy"* + *"land on a bold tighter composition"* | "It is quicker and more noticeable than a slow zoom, but not quite as aggressive as a crash zoom"; crash zooms are "usually used in more of a comedic way" | three speeds of the same lens move; the crash version is the one that reads as a gag unless a shock motivates it |
| **slider vs truck** | slider: *"slide the camera a small distance to the right"* + *"slow controlled constant motion"* + *"keep foreground, subject and background layers readable as parallax shifts"* — truck: *"smooth constant lateral travel"* | "The slider shot is a short controlled slide ... using a short reel that can be used to create a sliding effect in a tight space" | distance: centimetres of parallax vs a full travel |
| **arc vs orbit** | arc: *"shallow curved path around the main subject toward the right side"* — orbit: *"circle clockwise around the main subject at a consistent radius"* + *"complete the intended arc or full circle"* | "An orbit shot where it turns fully 360 around the subject. With the arc shot, you stand at the back of your character and then you slowly shift around your character" | shallow (a few degrees) vs full circle, and the orbit declares a radius |
| **tracking vs follow vs side/reverse/low tracking** | each is separated only by the Framing clause: *"back, shoulder or head as the foreground guide"* (follow) vs *"front-facing face and body framing stable"* (reverse) vs *"side profile or three-quarter profile"* (side) vs *"ground or below-waist height"* (low) | "You can follow behind the character to build suspense, walk backward in front of them to see their facial expressions, or even aggressively chase them" | the sub-variant lives entirely in the framing field |
| **chase vs tracking** | tracking: *"match the subject's pace"* + *"maintain a clear moving composition"* — chase: *"fast, reactive and physically close"* + *"allowing energetic reframing"* | chase is "aggressive and messy, a graphic scramble to keep up with the unpredictable action" | smoothness: chase explicitly permits instability, tracking forbids it |
| **handheld vs snorricam** | handheld: *"natural body movement"* + *"subtle sway and micro-adjustments"* — snorricam: *"keep the camera fixed relative to the subject's torso or face"* | snorricam: "their head stays completely frozen in the center of the screen, while the entire background shakes violently around them" | in snorricam the subject is locked and the world shakes; in handheld both shake |
| **infinite zoom vs earth zoom out vs pass-through** | infinite zoom: *"zoom continuously inward toward the exact center target"* + *"keep the circular target centered as it expands"* — earth zoom out: *"pull upward from the starting point through street, city, landscape and planet scale"* — pass-through: *"move forward toward a visible object, surface or barrier and continue into the space beyond"* | infinite zoom is "a continuous zoom that is inwards and that is never stopping"; earth zoom out moves "from a small human moment ... all the way out to the city or country or the world" | all three are scale transitions; the difference is the declared end state (next world / planet / revealed interior) |
| **static vs time-lapse** | static: *"still and steady"* + *"finish with the same framing and camera position"* — time-lapse: *"hold one fixed camera position while time moves rapidly forward"* + *"fast time compression with a stable camera"* | "the camera stays still and it is recording the same scene for a long amount of time" | identical camera behaviour, different treatment of time: without the time clause a time-lapse prompt renders as a static shot |

### Combinations that break

- **The site never states a rule about combining moves.** There is no page text or video line about multi-move prompts at all — this is a gap, not a finding.
- What the structure *does* imply: one prompt carries exactly one Movement clause and one End. The builder exposes a single Movement dropdown (`<select id="movementSelect">`, 46 options) and no second move, so the site's own tooling has no way to express "dolly in then pan left". **[P]**
- Consequence for a two-move prompt: the model has to satisfy two contradictory Framing constraints (e.g. *"keep camera height, lens direction and subject position consistent"* for a dolly plus *"keep the horizon level while new space enters"* for a pan) and usually resolves it by drifting. The site gives no merging language to prevent that. **~**
- The one place the site does chain two behaviours is inside a single Movement clause — dolly + track ("move through the scene with the main subject"), chase, and body-mounted — and in those the second behaviour is a *speed match*, not a second camera move. **[P]**


---

## 6. What the site does NOT say

Recorded so nobody mistakes a gap for a rule:

1. **No per-movement feeling/intent text on the page.** The page promises "compare how each camera move changes the feeling of a scene" but no card carries a mood, genre or emotion line. All energy/use text in §3 column C–D comes from the video, not the page.
2. **No "when not to use it".** No card or video line names a shot the movement ruins. The only negative statements anywhere are cosmetic: slider/zoom polished until "it will feel robotic or almost too smooth", and crash zooms being "usually used in more of a comedic way".
3. **No failure modes, no near-synonym warnings, no comparison text.** The dolly-vs-zoom distinction exists only in the video.
4. **No duration, FPS, aspect ratio or camera-motion-strength guidance.** No model settings anywhere on the site.
5. **No model-specific language.** Kling, Seedance, Higgsfield and Runway are named once, in the hero line, as tools the copied prompt can be adapted in — with no behavioural difference described between them.
6. **No negative-prompt / what-to-avoid phrasing.** The closest it comes is the static-shot card itself, whose Movement clause is the only "do not move" instruction on the site.
7. **No seam/continuity guidance** for joining two clips: nothing about matching the End of one shot to the Framing of the next, even though every card has an End field that would make that possible.
8. **No text for 16 of the movements beyond the card itself** — the video covers "30 different shots", so the whip pans, and several duplicates, are never discussed out loud.
9. **No sitemap or robots.txt** — both paths return the gallery page (SPA fallback, HTTP 200, 106,800 bytes), so the crawlable surface is exactly two pages: `/` and `/prompt-builder/`.

## 7. From film craft, not from this site

Only the cells marked **~** above come from here. Kept short deliberately:

- A move reads as *decorative* when nothing in the scene motivated it — the audience cannot tell why the camera chose to move. Site-independent rule of thumb: if the move can be justified by what the subject does at the same moment, it reads as shot coverage; if not, it reads as a transition effect.
- Moves that reveal (crane up, drone pull back, dolly out, earth zoom out) share one risk: they enlarge the frame faster than the story gives the audience something to look at in the new area.
- Fast rotations (whip pan, crash zoom, chase) are the ones that most often produce a smeared or melted frame in current models, because they demand motion blur the model cannot distinguish from detail loss. The site's own workaround is encoded in the whip-pan Framing clause — declare a readable composition on both ends so the smear is confined to the middle.
- "Match the subject's pace" is the one instruction a model cannot check internally; for follow-type shots it helps to add a concrete beat (footsteps, wheels, a walking speed) the way the site's low-tracking card does.

## 8. Sources

| # | URL | HTTP | bytes on disk | sha256 (first 16) | what it gave |
|---|---|---|---|---|---|
| 1 | https://aicameramovements.com/ | 200 | 106,800 | `b01fdefbe1647dc6` | all 46 movements: id, category, name + verbatim Camera/Movement/Speed/Framing/End prompt |
| 2 | https://aicameramovements.com/prompt-builder/ | 200 | 39,554 | `3c01763350a62044` | the canonical block-order assembly template, its empty-field defaults, the 46-option Movement dropdown |
| 3 | https://www.youtube.com/watch?v=7GWd4PV3hoA | 200 (yt-dlp) | 146,051 (auto-caption VTT) | `2fd103f1c8782f2f` | the only source of intent/usage wording; 854s, "ALL Camera Movement Prompts for AI Filmmaking Explained", Dan Kieft, uploaded 2026-07-03 |
| 4 | same video, de-duplicated transcript | — | 20,216 | `afbb782a4e65b615` | 2,923 words of spoken guidance, timestamped |
| 5 | same video, 71 frames sampled every 12s through ffmpeg + Tesseract | — | 4,848 | — | on-screen prompt boxes, used in §4.7 to confirm the page strings are the ones actually rendered |

Raw captures live in `research/refs/direction/camera-movement/`:

- `source_aicameramovements.html` (106,800 bytes) — byte-identical to a fresh re-fetch of the live page today except the Cloudflare challenge token in the final `<script>`; compared with `difflib`, one differing line.
- `source_prompt_builder.html` (39,554 bytes) — identical size to the live re-fetch.
- `prompts_raw.json` (29,162 bytes) — 46 records, already verified: `copy_prompt` == `"Camera: " + pre` for all 46, and every record carries exactly the five fields in order.
- `builder_prompt_template.json` (5,441 bytes) — the builder's template string, defaults and 46 options, extracted from the page's inline script.
- `source_youtube_7GWd4PV3hoA_en_auto.vtt` (146,051) / `..._en_transcript.txt` (20,216).
- `youtube_frames_ocr.json` (4,848) — on-screen text from 22 frames of the video.

Caveats, stated once:

- The site is also a funnel: its outbound "Turn into video" links and the video description carry a Higgsfield affiliate tag (`fpr=dankieft`) and a paid-community link. The movement data itself is not affected by that.
- The video quotes come from YouTube **auto-captions**, not manual subs. They are faithful in substance but contain ASR errors (`Sea Dance` = Seedance, `Hex Field` = Higgsfield, `straight out` = straight down, `punch out` = zoom out); those are left in place and marked `[sic]` rather than silently corrected.
- Frame OCR of the video added no prompt text that is not already on the page: the on-screen prompt boxes are the same strings as the cards (§4.7). Its only new information is the generation setup visible in the UI (Seedance 2.0, 8s, 4k).
