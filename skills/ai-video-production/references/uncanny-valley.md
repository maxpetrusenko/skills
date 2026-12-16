# The uncanny valley, and the tells that put you in it

Doctrine teardown of one teaching video, worked through tell by tell.

**Source**: "How I Make Ultra Realistic AI Videos using Seedance 2.5" (channel: Dan Kieft),
`https://www.youtube.com/watch?v=Zo8KaTs0l6k`, 1362 s, 7 chapters:

| t | chapter |
|---|---|
| 0:00 | Intro |
| 2:12 | What makes a video Realistic? |
| 3:18 | How to create imperfection |
| 7:22 | The importance of dialogue |
| 13:18 | The Art of Camera Movement |
| 16:10 | Sound design sells your video |
| 18:48 | The Most underrated thing is Editing |

Engines named in the video: **Seedance 2.5** on Higgsfield for video, **Seedream 5.0 Pro** for the
character sheet / reference stills, **Higgsfield Soul / "Soul Cinema"** for the cinematic portrait
stills. Captures used: `youtube-video-pipeline/research/refs/zo8/`.

**Provenance tags used below** — every claim is marked:

- `[frame]` — read off the captured frames or crops (OCR of `frames_text.json` / `ocr/`, or a vision
  read of the full-resolution frame). This is what was literally on screen.
- `[speech]` — from `transcript_flow.txt` / `transcript.txt`. This is what was said.
- `[frame+speech]` — both agree.

When they disagree, the frame is the evidence for what was on screen and the speech for what was
claimed. Where the capture could not settle something it says **NOT GROUNDED** in place.

Relation to `realism-and-imperfection.md`: that file is about the AUDIO/performance axis
(room tone, disfluencies, uneven pacing, breaths, picture-only cuts) and about what post cannot fix.
This file is about the IMAGE/PROMPT axis — the valley you fall into by being too clean, too smooth
and too un-authored, and the prompt blocks that pull you out of it. They are different levers; do not
merge them into one "make it look real" checklist.

---

## The doctrine, stated once

`[speech]` "This is called the uncanny valley… it goes from a robot to a cartoon character to a
stylized humanoid. And then there is a dip. That's called the uncanny valley. When it's too real, too
human, it feels off." / "And that is the thing that most people overlook when making AI images
because it's too polished, it's too perfect. And that's when you miss that spot. It can be the
movement, it can be the flaws. It just starts to feel strange and creepy." / "Because realism is
imperfection, and that's what we're going to create."

`[frame]` The graph slide says the same thing in writing: axis labels "Human Likeness →", "Likeable",
"Familiar", "but something feels \"off\"", and six stops along the curve —
"Cartoon Character — Very human-like, but stylized. We accept it." / "Stylized Humanoid — More
realistic, still clearly not real. We're comfortable." / **"IN THE UNCANNY VALLEY — Almost human, but
subtle differences feel disturbing."** / "REALISTIC ANDROID — Very close to human, but still
something feels \"off\"." / "REAL HUMAN — 100% human. We feel at ease."

`[frame]` The video's own worked example of the dip: "A puppet that looks 90% like a real person
might have slightly glassy eyes or stiff movements. That small difference creates big discomfort."

**The load-bearing consequence**: the fix is never "more detail" and never "a stronger negative
prompt". It is *authored imperfection and authored physics*, in the prompt and in the edit. Below,
each tell gets Mechanism / Fix / Verify.

---

## T1. Hands: the model knows the shape of a hand, not the count

**Mechanism** `[speech]` "The machine knew what a hand looked like. It just had no idea how to
count." A hand is learned as a texture-and-silhouette prior; digit count is a discrete fact that the
prior does not carry, so the decoder interpolates a plausible-looking finger field and lands on
five, six or a fused web. It is worst exactly where the hand is biggest in frame (close-up, pressed
to a surface, gripping).

**Fix**
- Keep hands out of the hero framing when you can, and say so in the still prompt. `[frame]` The
  video's own reference still reads: "Both hands in his coat pockets. Phone not visible." — hands
  resolved, not modelled.
- If the sheet has to prove the hands, demand readability and a clean crop instead of a pose.
  `[frame]` "Body only, standing, feet in frame. **Wardrobe and hands readable.** Same clothes as
  image 1." and "The head is not visible. Crop cleanly at the neck. No head, no face, no hair, no
  neck stump cheat."
- Keep the hand in a locked still or a 1–2 s insert, never as a moving hero beat.

**Verify** Count digits on the frame where the hand is largest, at 1:1 pixels, in the contact-sheet
read. `[frame]` The video's own demonstration frame (`frames/f_0003.png`) is a hand pressed flat
against glass reading **six fully formed digits** — that is what the failure looks like, and it is
the frame to imitate in the QC sheet. Fail on: any digit count ≠ 5, webbing that merges two fingers,
a finger that ends inside a sleeve.

---

## T2. Eyes: nothing blinks

**Mechanism** `[speech]` "She's not — She isn't blinking." / "Every frame is a stranger doing an
impression of the last one." Each frame is re-invented from the last, so a blink — a discrete,
sub-200 ms event that changes the whole face and must be timed to the performance — is never
spontaneously authored. The face instead holds one expression, glassy and unblinking, which is
precisely the "glassy eyes or stiff movements" example on the valley slide.

**Fix** Author blinks and stare-holds as explicit acting beats, not as an absence. `[frame]` The
video's own emotion prompts do exactly this, in both directions:
- "The face freezes in that expression **before a single blink**." (Sudden disbelief)
- "The eyes lock wide open **without blinking**…" (Fear refuses to release)
- "The stare **holds without blinking**." (Suspicion)
- "The eyes roll in a full, slow arc while the head tilts with the movement." (Eye Roll)

Blink is a scripted event with a location in the beat list, exactly like a footstep.

**Verify** Watch the face at delivery size for a 5-second window with the sound off. There should be
an authored blink (or an authored deliberate unblinking hold) roughly every 4–6 s; a face that never
blinks across a 10 s shot is the failure. `[frame]` The video's equivalent shot at `f_0007.png` is a
held closed-eye profile in blue light — the shot the "she isn't blinking" line is laid over.

---

## T3. Identity drift: "every frame is a stranger"

**Mechanism** `[speech+frame]` Same root cause as T2, at the level of the whole person: without a
locked identity reference, each frame re-samples the face, wardrobe and hair from the prompt's
distribution. A face that is 95 % the same person reads as uncanny, not as a render failure, so it
survives review and ships.

**Fix** Three blocks, in this order of strength.
1. Reference the identity explicitly in the prompt. `[frame]` "@image 1 is used for the man's
   identity, face, the scar above his right eyebrow, short salt-and-pepper hair, stubble, navy pea
   coat, and charcoal-and-tan striped sweater. **Do not recast. Do not beautify. Do not use the
   image background.**"
2. Lock the whole sequence with a continuity block. `[frame]` (`f_0053`, verbatim):
   > [CONTINUITY]
   > Subject A (Man): mid-30s, disheveled dark hair, white shirt half-untucked, visibly intoxicated
   > — unsteady gait, glassy eyes, flushed face. **Appearance and clothing never change across the
   > sequence.**
   > Subject B (Woman): mid-30s, wearing a loose cardigan over a simple dress, hair slightly messy,
   > barefoot. **Appearance and clothing never change across the sequence.**
   > Scene: a modest, lived-in house at night — a small bedroom leading into an open living room, a
   > narrow hallway near the front door with a coat rack, and the front yard/porch outside the same
   > house. All three spaces are visibly part of the same continuous home; layout stays consistent
   > and recognizable.
   > Props: the man's coat hangs on the same coat rack in the hallway throughout the scene and is
   > the one he puts on. The front door is the same single door used for the exit.
3. Prefer one continuous take. `[frame+speech]` The video's drama example is declared as "A single
   continuous one-take, fully handheld, immersive drama shot… Duration: 30 seconds." and every stage
   ends "Cut type: NO CUT — continuous take."

Note the two moves that are specific to this doctrine and not in the generic "use a reference image"
advice: the **Props** clause (name each prop once and declare it is the same object all the way
through) and the **layout-stays-recognizable** clause (name the rooms once and declare them one
continuous home). Both are anti-drift clauses, not description.

**Verify** Compare frame 1 against the end frame of the clip on a face crop and on the wardrobe, and
check the room's fixed furniture sits in the same relative place in every shot. A numerical
frame-to-frame diff does not catch this (a drifting face diffs as little as a stable one) — it is a
read, or a face crop from each end, side by side.

---

## T4. Too polished: the "too perfect, too plastic" surface

**Mechanism** `[speech]` "one thing that comes to mind with a lot of these AI scenes, it seems a bit
too like perfect, too plastic almost." A model optimises toward the cleanest plausible sample: skin
with no pores and no creases, a sharp line across every edge, a hero complexion. Every one of those
is a cue that the image was synthesised, and the psyche reads it as *almost* human.

**Fix** Write the imperfection in, at the still stage, before any video is generated.
- `[speech]` The image-model check he shows is a portrait with "all of the imperfections on this
  guy's face. It's not fully sharp. There's a bit of stuff like on his jacket. He has bags under his
  eyes. He has wrinkles. He doesn't have the best hairline." — that list is the mechanism spelled
  out by its own example.
- `[frame]` The prompt behind that class of portrait (verbatim):
  > Medium close-up portrait of a weathered dockworker in his late forties: broad-shouldered white
  > man with **sun-creased, wind-burned skin**, salt-and-pepper stubble, short cropped hair going
  > gray at the temples, deep-set hazel eyes, a faint scar cutting through his left eyebrow. Faded
  > navy peacoat over a worn thermal shirt, **hands rough and calloused from rope and cold water**.
  > … Composition: chest-up, slightly low angle, shallow depth of field, 35mm lens. Medium:
  > documentary film grain, 16mm capture, **lived-in realism**. Mood: stoic, quietly tired,
  > unbreakable.
- `[frame]` On the face panel of the character sheet: "Shoulders in, face sharp, **natural skin, not
  smoothed**." and in the same image family "Photographed. not illustrated. No logos."
- `[speech]` Two hard negatives worth copying verbatim into any identity prompt: **"Do not
  beautify."** and **"Do not recast."**
- `[speech]` Remove the small costume detail that cannot hold: he deleted the character's hat —
  "you don't want to have the AI use such small details when it makes videos because if you do that,
  then it's not going to look sharp… It might even change the characteristics of your character."

**Verify** 100 % crop of skin on two frames a second apart, read at the delivery size. Uniform
luminance across the cheek, a hard clean edge where the jaw meets air, or a costume detail that
changes shape between frames all mean the imperfection is not in yet — re-roll the still rather than
spending on video.

---

## T5. Flat pictures: no light, no weight, no consequence

**Mechanism** `[speech]` "We stopped feeding it flat pictures. Started teaching it how the world
actually works. Light, weight, what happens when something falls." A prompt that names objects but
not their illumination, their mass or their effect gives the model nothing to be consistent about,
so light direction, shadow contact and impact response are re-invented per frame.

**Fix** Three kinds of sentence, all three present in the video's own prompts:
- **Light as a named source, with direction.** `[frame]` "soft overcast key from frame left with
  cool water highlights, dark shadows, filmic contrast"; "the open living room lit by a single warm
  lamp"; "in the shallow-focus background, two more streetlights click off in quick succession."
- **Weight in the body.** `[frame]` "both unsteady on their feet"; "the man's head turned slightly
  from the impact, hand not yet moving to his cheek"; "he is pedaling with a frantic uneven force."
- **Consequence, written as an event with a result.** `[frame]` "the rock hits the hull. A dull
  clink. The ship stays dead. He stares"; "she slaps him hard across the face. A beat of shocked
  silence follows, both of them breathing heavily, the slap landing loud in the quiet room."

**Verify** Take the highest-energy event in the clip (the slap, the landing, the door) and
frame-step it: the frame before and the frame after must show the body reacting (head displaced,
hand not yet at the face, weight shifted). If the body is unchanged across the event, the model was
never told the world is physical.

---

## T6. The still is not cinematic, so the video cannot be

**Mechanism** `[speech]` "If your starting frame or your reference doesn't look cinematic, you can
still achieve cinematic realistic videos, but it's going to be a little bit harder." The first frame
sets the lens language — focal length, depth of field, grain, grade — and the video inherits it.

**Fix** End every still prompt with a lens block. `[frame]` Verbatim, and this is the block to reuse:
> 35mm lens, f/1.8, shallow depth of field, visible fine film grain, muted desaturated color grade,
> soft overcast key from frame left with cool water highlights, dark shadows, filmic contrast.

`[speech]` He introduces it as "the final touch is adding in the lens details… These are like film or
camera instructions." `[frame]` The companion still uses the longer form: "Medium: documentary film
grain, 16mm capture, lived-in realism." and the composition line "chest-up, slightly low angle,
shallow depth of field, 35mm lens."

**Verify** Open frame 1 alone as a still. Passes only if: the background is measurably softer than
the subject (depth-of-field falloff), there is visible grain in a flat area, and the grade is not
neutral-log. If it reads as a phone photo, the video will too.

---

## T7. Generic AI dialogue

**Mechanism** `[speech]` He plays the "average AI generation" (`"I can't keep doing this anymore."`
→ `"You know I love you more than anything."`) against his own version and concludes the difference
is not image quality: "it's not just the image quality or the video quality that makes the video
real… the thing that plays a huge role here is the dialogue." A prompt that gives the model only a
line gives it only a *reading*: no state to start from, no beat to pivot on, no state to end at. The
result is line-shaped, evenly-paced and un-motivated, which registers as machine.

**Fix** Prompt the scene as a director's stage sheet, not as dialogue. The video's own structure,
verbatim:

```
[GOAL]
A single continuous one-take, fully handheld, immersive drama shot — shot as if the camera operator
is physically in the room with them — following a man and a woman, alone in their house, through a
drunken argument that escalates fast from a broken apology to shouting, a slap, and him fleeing
outside, ending with him screaming a raw confession and collapsing. Oppressive, claustrophobic
tension throughout — just the two of them, no one else. Duration: 30 seconds.

[CONTINUITY]
… (see T3)

[STAGE 1 | 0-7s | Bedroom to living room, the apology]
Initial state: the man and woman walk out of a dim bedroom together, both unsteady on their feet,
into the open living room lit by a single warm lamp. They are alone in the house — no one else
present.
Primary event: they stop in the middle of the living room, close to each other. The man speaks
first, quiet and broken, eyes wet, struggling to get the words out — an apology with no real
explanation behind it. Before he can finish, the woman cuts him off sharply, telling him to stop
talking, her face already tight with anger.
End state: the two are close together in the living room, him mid-sentence and glassy-eyed, her jaw
clenched, having just cut him off.
Cut type: NO CUT — continuous take.
```

`[frame]` Stage 2 is titled "[STAGE 2 | 7-12s | The outburst and the slap]" and Stage 3
"[STAGE 3 | 12-17s | He storms toward the exit, she follows]". `[speech]` He names the four
constituents explicitly: "you want to see on the screen. That includes the action, the words they
need to say, the shift in the tone, but also the pauses that they need to add in there. And lastly,
the emotion at these moments."

The two micro-moves inside that block that do the work: a **stage title carrying its own timecode**
(`[STAGE 2 | 7-12s | …]`) so the beat has a duration, and **the interruption written in**
("Before he can finish, the woman cuts him off sharply"). Generic AI dialogue never interrupts
itself.

**Verify** Transcribe the delivered audio and read the line list. Hard fails: every line is a
complete sentence, no one is interrupted, the volume never changes, the speaker never starts over.
`[speech]` The video's own line script makes this checkable because it writes the timings and the
interruptions in: "0-8 seconds: Walking, unhurried, half over his shoulder: {…}" → "8-11 seconds: He
stops mid-step… Soft: {Wait. Wait.}… Loud: {Bombaclat.}" → "16-18 seconds: The rock hits the hull. A
dull clink… He stares: {You seeing this?}" `[frame]`

---

## T8. Accent flattened to "put on an accent"

**Mechanism** `[speech]` "You don't just want to write out add in an Irish accent or a Jamaican
accent. That's not going to give you a result like this." A bare accent label is a *category*, not a
performance target — no region, pace, energy or emotional state attached, so the model produces a
stock voice, which is the comedy-voice failure he names.

**Fix** Name the speaker, then six fields. `[speech]` "you first want to name the speaker. Then,
you're going to include the region from where they're from, the pace, the energy, the emotional
state, and then their exact line." `[frame]` The prompt block as captured:

```
WHO
Clement: early 70s Black Jamaican man, short grey hair, lived-in face, short-sleeve shirt, worn
trousers, walking a forest path. He is not performing. He is talking to the younger person behind
him. We never see a camera body, a lens, a strap, or hands holding a camera.

ACCENT
Clement speaks English with an unhurried Kingston accent, natural, not exaggerated, not a comedy
voice. When the shock hits, the voice jumps and the words get short.
```

Two reusable clauses: **"natural, not exaggerated, not a comedy voice"** (the anti-caricature
negative) and **"When the shock hits, the voice jumps and the words get short."** (the accent's
behaviour under emotion). The `WHO` block also contains the anti-camera clause
("We never see a camera body, a lens, a strap, or hands holding a camera") — that is a prompt that
keeps the generated "documentary" from inventing camera gear inside its own frame.

**Verify** Listen for the region surviving the whole line, not just the first phrase; check the shock
line gets shorter and jumps in pitch; confirm no line reads as caricature.

---

## T9. No performance in the body

**Mechanism** Same root as T7, one layer down: a model with no acting direction performs the action
and nothing else — no micro-action, no change of state mid-beat, no recovery. Bodies move
efficiently and emotionlessly.

**Fix** Write an "Action and performance" beat list, one clause per beat. `[frame]` Verbatim from the
video's panel:

```
Action and performance
• pedals happily with loose shoulders and a broad smile.
• Hear the footsteps, lose the smile, and tighten the fingers.
• Look behind slowly and reluctantly.
• Freeze and scream involuntarily.
• Pedal with frantic, uneven force.
• Leave the bicycle and hide.
• Cover the mouth and remain rigidly still.
• Wait for the footsteps to recede, then release one shaky breath.
```

`[speech]` He describes these as "words that describe the state of being of your character in terms
of how he has to act", says the shot in question took "a four-page prompt", and notes the grammar
that makes them land: **a state change per beat, with the verb doing the work** ("lose the smile",
"tighten the fingers", "release one shaky breath") rather than an adjective list.

Emotions get the same treatment — a name, a mechanism, and the face's physical detail. `[frame]`
Verbatim from the emotion library shown in the video:

- **"Laughter breaks loose — The eyes squeeze into crinkled slits, the mouth opens wide showing
  teeth, the head drops forward and tips back, and the shoulders bounce with each breath. The laugh
  settles into a wide lingering grin."**
- **"Sudden disbelief — The eyes snap wide with white visible above the iris, the eyebrows shoot up,
  the jaw drops fully open, and the head jerks back. The face freezes in that expression before a
  single blink."**
- **"Fear refuses to release — The eyebrows pull up and together, the eyes lock wide open without
  blinking, the mouth stretches open, the chin tucks back, and the chest rises and falls with fast,
  shallow breaths."**
- **"Pain / Wince — Sharp jolt: The eyes clamp shut, the teeth bare in a hard grimace, the head snaps
  to one side, and one shoulder rises toward the ear. The face stays contracted before easing only
  slightly."**
- **"Eye Roll — Patience is gone: The eyes roll in a full, slow arc while the head tilts with the
  movement. Air pushes out through the nose, lowering the lids, and a flat stare holds before the
  gaze turns away."**
- **"Suspicion — Something does not add up: The chin drops while the eyes stay lifted. One eyebrow
  rises higher, the head turns slightly so the gaze lands sideways, and the mouth tightens at one
  corner. The stare holds without blinking."**
- Also in the same library, name-only: "Rage — Control breaks open", "Disgust — Full recoil",
  "Crying — Composure collapses", "Flirtation", "Smug / Gloating", "Boredom".

`[frame]` The UI text around that library states the method: "Watch the performance. Copy the acting
direction. Adapt it to your [scene]".

**Verify** Play the emotion beat with the sound off. If the face does not carry the beat unaided, no
sound design will save it. Then check the beat list against the clip: every clause should be locatable
as a moment; clauses that produced nothing are the ones the model skipped.

---

## T10. Camera that is not a camera

**Mechanism** `[speech]` "You literally have to learn traditional filmmaking… you need to know how the
camera moves, where the camera focuses on, and how it shows its subject." A prompt with no camera
grammar yields a drifting, always-in-focus, floating observer — which is a strong tell, because a
real camera has a fixed operator, a focal plane and a reason to move.

**Fix** Three separations, each promptable on its own:
1. **Focus, with a trigger.** `[speech]` "here we have our main subject and then we perform a
   deliberate rack focus on the thing behind… we also set up triggers. So, for example, in this case,
   after he crawls, then we see the focus change." The rack focus is cued to an action, not to a
   timecode.
2. **Movement, as a card with four fields.** `[frame]` The video's camera-movement library renders
   each move as a prompt with Movement / Speed / Framing / End — verbatim for four of them:
   > **Slow zoom out** — "Movement: slowly decrease lens focal length toward a wider frame. Speed:
   > gradual and even. Framing: keep the main visual target readable as more surrounding space
   > appears. End: finish on a stable wider composition."
   > **Fast zoom in** — "Movement: quickly increase lens focal length toward the main visual target.
   > Speed: quick decisive zoom. Framing: keep the target centered or clearly readable during the
   > scale change. End: finish on a stable tighter composition."
   > **Fast zoom out** — "Movement: quickly decrease lens focal length away from the main visual
   > target. Speed: quick decisive zoom. Framing: keep the target readable as the surrounding space
   > appears. End: finish on a stable wider composition."
   > **Crash zoom in** — "Movement: snap the lens rapidly toward the main visual target. Speed: very
   > fast and punchy. Framing: keep the target readable through the sudden scale change. End: land on
   > a bold tighter composition."

   (`[frame]` The same card grid also offers "Whip pan left", "tilt up", "tilt down", "slow zoom in",
   "Crash zoom out", "Dolly in", "Dolly out", "Truck right"; only the four above were captured with
   their full body text.)
   `[speech]` And the framing that makes a move readable: "Camera movement isn't style. It's emotion."
3. **Angles, chosen for coverage rather than prettiness.** `[speech]` The worked example blocks the
   shot as: "an establishing shot first… Then we focus on the character. We keep tighter framing like
   the shoe insert… Then I motivate the desperation by altering between myself and the truck, which
   reinforces the widening gap… uninterrupted static wide shots for the bike… Then it all escalates.
   The camera's dropping to a low mounted camera bar rigs, and there's a final sprint that is very
   aggressive."

**Verify** Ask of each shot: what cued this movement, and what did the focus change *on*? A rack
focus with no trigger reads as a lens breathing; a move with no end composition never settles, and a
never-settling frame is a tell. Check that the shot ends on the stated End composition.

---

## T11. Sound that is either absent or not authored

**Mechanism** `[speech]` "The final layer that brings everything together is the sound." Default video
output gives generic, close-miked, unplaced sound. The tell is not loudness — it is the absence of
*placement*: no distance, no room, no before/after, and no hit landing on the frame it belongs to.

**Fix** Split the design into diegetic and non-diegetic and write both. `[frame]` The slide in the
video: "Types of sound / **Diegetic** — Sounds inside the scene (…) / **Non-diegetic** — Sounds
outside the scene (Music, Bass, Whoosh, Riser, Etc)". (The diegetic parenthetical's example list is
cut off at the left edge in every captured frame; only "…the scene" is visible. The non-diegetic list
is verbatim. **NOT GROUNDED**: the diegetic example words — the speech at 16:58 covers the concept:
"diegetic sounds. Those are sounds that the characters also hear".)

Use the symbol legend so the engine knows which layer each cue belongs to. `[frame]` As used in the
captured prompts: `{ }` for spoken lines, `< >` for diegetic sound, `( )` for non-diegetic. `[speech]`
He names the same three: "we've used all three of these different symbols. We used the normal bracket
for the music. Then we use the other symbol… for the footsteps. And then we used different bracket
symbol for what she's saying."

Write diegetic cues with **source, distance and decay**. `[frame]` Verbatim:
> <A soft hydraulic door-closer hiss is followed by one heavy steel-door slam approximately two
> meters behind her. The impact produces one short, boxy echo inside the concrete stairwell,
> positioned behind and slightly to camera-left.>
> <Each step produces one close rubber-sole squeak followed immediately by one small wet splash
> beneath the corresponding foot.>
> <The exhaust fan produces a medium-distance low motor hum, uneven loose-bearing chatter, and a thin
> airflow hiss. The sound grows slightly louder as she approaches, passes close on camera-right, then
> moves behind the camera toward rear-right and becomes quieter.>

Write non-diegetic cues as **timed to a visual event**. `[frame]` Verbatim:
> (A low non-diegetic drone plays clearly under the scene from the first frame)
> <a sharp electrical buzz-click as the light dies> (A hard non-diegetic sub-bass hit lands on the
> exact frame the light goes dark, and the drone rises louder)

`[speech]` "that's added bass in there, added sound that the character won't necessarily hear, but it
makes it more dramatic for you."

**Verify** Frame-step the visual event the cue was written against (the light going dark, the door
closing) and confirm the transient lands on that frame, not near it — check the waveform against the
frame time. Then check the placement claims: the door slam should be behind her, the fan should get
quieter as it passes behind camera. A cue with no placement reads as library sound.

---

## T12. Slow motion nobody believes

**Mechanism** `[speech]` "the first thing I didn't like was this slow motion of this guy jumping
down. Like that makes it unbelievable to me." A generated slow-motion beat is a stall: the model
interpolates the pose rather than capturing high-speed detail, so the "drama" reads as a pause with
mush in it.

**Fix** Trim it out. `[speech]` "To me, we don't need this dramatic slow motion. What we just can do
is we can make a cut like right about here where we see this guy jumping off. Then we make a cut and
then we go up until this point… So that part entirely removed." The unit he trims in is **the shot**:
"the first thing I always do is I start to trimming up my clip in terms of each different shot that
has been used."

**Verify** Play the delivered clip and mark every stretch where the picture is slower than the action.
Each one is either motivated by the edit (a hold the shot needs) or it is the failure — delete it.
`[frame]` The editing chapter is labelled "#1 Trim the footage".

---

## T13. No grain: the un-textured picture

**Mechanism** `[speech]` "One thing that comes to mind with a lot of these AI scenes, it seems a bit
too like perfect, too plastic almost." Generated video is noiseless by construction; real sensors are
not. Grain is the cheapest single cure for the plainness, and the video ranks it first among the
post fixes: "Especially the noise plays a huge part in making it look more believable."

**Fix**
- Put it in the prompt as lens character: `[frame]` "visible fine film grain" (in the standard lens
  block, T6), and "documentary film grain, 16mm capture".
- Then add it again in the edit: `[speech]` "you can drag over a bit of noise on your clip… you can
  change and play around with the intensity until you get something that you like. I wouldn't do it
  too much, just like a little bit to make sure your scene looks a bit more realistic. And you can
  adjust that for each clip, or you can add that at the beginning of your original clip."
- `[frame]` The video demonstrates it as a split comparison captioned "without grain / with grain".

**Verify** Look at the flattest region in the frame (sky, dark wall, out-of-focus background) at
100 %. Passing: grain is present but static-in-character, not crawling or pumping between frames.
Also compare two clips in the same edit — grain intensity per clip should not be visible as a jump.
Note the ordering rule from `realism-and-imperfection.md`: grain is a cosmetic fix and does not
rescue a bad performance.

---

## T14. The video itself looks like video

**Mechanism** Nothing in the frame tells the eye it was photographed through a lens system: every
edge is equally sharp, the frame is filled edge to edge, and the aspect is whatever the model
returned. Both are "too clean" tells, and both are cheap to fix.

**Fix** Two passes, both in the edit. `[speech]`
- "you can add in a blur. So, you can add in a blur over your scene, and that allows you to blur the
  edges a little bit. So, by doing so, it becomes a bit more like it was shot on a camera."
  `[frame]` The editor's effect list in the same segment includes "Gaussian Blur", "Lens Blur",
  "Bokeh Blur", "Compound Blur", "Unsharp Mask" and "sharpen" — i.e. the edge treatment is a
  deliberate two-sided pass (soften the frame edge, keep the subject sharp), not a global blur.
- "you can add in some cinema bars… if you crop the top, you can see you can adjust this, you can
  play around with this. I would do like 10 to 15%, and then once you have done that for both sides,
  on the top and the bottom right here, then you have these cinema bars."

His build order for the edit, in his words: `[frame+speech]` "#1 Trim the footage" → zoom ins/outs
("at the beginning, I keep it at 100. Then near the end, I keep it at 120") → noise → blur → cinema
bars → "those are small little tweaks that you can do to make your video look more real."

**Verify** Measure the top black bar height as a fraction of frame height — it should be the 10–15 %
he names, and equal top and bottom. Then check the sharpness claim: the subject should be at least as
sharp as the original while the frame border is measurably softer; a uniformly blurred frame is a
different (also visible) mistake. `[speech]` His closing line on it: "Trust your vision. Don't let
the AI direct your art."

---

## Application order (do them in this order, stop when the budget runs out)

1. **Identity and continuity blocks, and the still's lens block** (T3, T6, T5) — free, and everything
   downstream inherits them. A drifting face or a flat first frame cannot be fixed later.
2. **Authored imperfection in the prompt** (T1, T2, T4) — hands out of hero framing, blinks as named
   beats, "do not beautify / not smoothed / lived-in face". Still costs nothing.
3. **Authored performance and sound** (T7, T8, T9, T11) — the largest realism return per word, and
   the part that most distinguishes this doctrine from generic "AI video" advice.
4. **Camera grammar** (T10, T12) — a cued rack focus, a move with an End composition, and no
   unmotivated slow motion.
5. **Post texture** (T13, T14) — noise, edge blur, cinema bars. Last, cosmetic, and never the reason
   something looks real.

## What the video mentions that this capture could not ground

- **The diegetic example list** on the "Types of sound" slide. Every frame and crop showing that
  slide cuts the left panel off mid-word; only "…the scene" is visible. The concept is grounded in
  speech at 16:58 ("sounds that the characters also hear"), the example words are not.
- **Stages 4 and 5 of the 30-second drama prompt.** The captured panel scrolls through `[GOAL]`,
  `[CONTINUITY]`, `[STAGE 1]`, `[STAGE 2]`, `[STAGE 3]` and is cut at "he storms toward the exit, she
  follows" — the closing stages (the flee, the confession, the collapse, which `[GOAL]` promises) are
  never on screen in this capture. Do not attribute a stage structure beyond Stage 3 to the video.
- **The "glass" line** ("There's no glass." / "You only need glass for the things that break when you
  look too close", 1:40). It reads as cold-open metaphor over the six-finger shot; no frame in the
  capture turns it into a promptable rule, and nothing later in the video returns to it. Treat it as
  flavour text, not doctrine.
- **Whether the cold-open shots are themselves AI.** The six-finger hand at `f_0003.png` is the
  video's proof-by-example of the hand tell; nothing in the capture states which engine produced it,
  so do not cite that frame as evidence for any particular model's behaviour — only as the shape of
  the failure.
