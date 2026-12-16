# Emotion / Direction — the 25 Seedance 2.5 performance studies

Source: **https://seedance-emotion-direction.vercel.app/** — *"Emotion / Direction — Seedance 2.5
performance field guide. Watch the performance. Copy the acting direction. Adapt it to your own
scene. 25 performance studies for AI video direction."* Meta description: *"Watch 25 Seedance 2.5
emotion performances and copy the acting-only direction for your own scenes."*

Companion to the other direction libraries in this repo (`research/refs/direction/camera-movement/`
for the 46-move camera vocabulary, `research/refs/direction/camera-angles/`, `story/`) and to
`research/27-seedance25-higgsfield-playbook.md`, which documents the locked-block prompt anatomy the
performance line has to fit inside.

Everything in §1 is **VERBATIM** from the source. §2–§5 are synthesis: analysis of the 25 texts plus
the measured properties of the 25 reference clips, with each claim's evidence named. Nothing in §1
is paraphrased, normalised or "cleaned up" — the direction text is the product.

---

## 0. What the source actually is, and where its data lives

The site is a React/Vite single-page app (HTML shell 1,201 bytes, one hashed JS bundle of 206,835
bytes). The page is not server-rendered, so the shell carries no copy; all 25 directions ship inside
the bundle as a single JS array literal. The array, sliced exactly as it is shipped, is saved at
`research/refs/direction/emotion/raw_data_array.js` (9,086 bytes); parsed to JSON it is
`directions_raw.json` (25 objects, fields: `name`, `family`, `intensity`, `cue`, `prompt`, `aliases`,
`videoSrc`).

It holds **all 25 directions, complete.** Each object also names its clip, built by the bundle's own
URL helper `m = (group, file) => https://seedance-emotion-media-${group}.vercel.app/videos/${file}`.

Verification, so this file can be trusted as a capture rather than a transcription:

| Check | Result |
|---|---|
| Bundle data vs rendered live DOM | all 25 **names, cues and direction texts match byte-for-byte** (`live_render_scrapling.md`) |
| Clips reachable | **25/25 HTTP 200, `video/mp4`** (`video_probe.json`) |
| Clip format | every one **1280×720, 24 fps, exactly 7.072 s**, h264 + AAC stereo 32 kHz |
| Cuts within a study | **none detected in any of the 25** (frame-difference probe, 4 fps across all, 12 fps on the two flagged) |
| Camera | **locked off** — verified by eye on two samples (framing identical 0.75 s and 2.5 s into the take while the performer moved) |

The three media hosts are not interchangeable: **group 1 serves 01–09, group 2 serves 10–17, group 3
serves 18–25** (asking the wrong group for a file returns 404 with a 79-byte body).

The site's own "How to use this library" copy, verbatim:

> **Keep performance separate from production.**
> Every prompt here contains only visible acting behavior. Room, camera, wardrobe, story, audio, and
> duration have intentionally been removed.
> 1. Choose the emotion and intensity.
> 2. Copy the performance prompt.
> 3. Add it after your own scene and trigger.

That claim survives checking for everything except audio: **zero** of the 25 prompts contains a
setting or production noun (the only such word anywhere is "the floor" in Guilt, which is a gaze
target, not a set), and **zero** of them contains an emotion adjective (checked against 24 abstract
terms: happy, sad, angry, afraid, surprised, nervous, proud, guilty, …). The clips, however, are not
literally silent — each carries an AAC track at mean −41.6 to −24.4 dB (peak −23.6 to −5.5 dB), i.e.
room tone and breath, no dialogue. The caption track (`/captions/no-dialogue.vtt`) is a three-line
`WEBVTT` with a single `NOTE Performance-only video with no spoken dialogue.` Treat them as
performance-only, not as silent.

The 25 studies are one performer-per-study, mid-chest-up, on a plain painted backdrop, unstyled
(plain long-sleeve top, no jewellery), lit soft and even, eye level, centred. That framing *is* the
calibration: it is the shape of shot the directions were written for and observed in.

---

## 1. The 25 directions — VERBATIM

Format: **family** · **intensity** · cue line, then the clip, then the source's own search aliases,
then the direction exactly as the site ships it.

### 01 · Joy / Laughter

**Family** Joy · **Intensity** Explosive · **Cue** “Laughter breaks loose”  
**Clip** `01-joy-laughter.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 407,612 bytes

**Search aliases (source field)** `happy laugh excited amusement joyful`  
**Direction (VERBATIM):**

> The eyes squeeze into crinkled slits, the mouth opens wide showing teeth, the head drops forward and tips back, and the shoulders bounce with each breath. The laugh settles into a wide lingering grin.

### 02 · Shock

**Family** Surprise · **Intensity** Explosive · **Cue** “Sudden disbelief”  
**Clip** `02-shock.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 168,862 bytes

**Search aliases (source field)** `shocked surprised disbelief stunned`  
**Direction (VERBATIM):**

> The eyes snap wide with white visible above the iris, the eyebrows shoot up, the jaw drops fully open, and the head jerks back. The face freezes in that expression before a single blink.

### 03 · Terror

**Family** Fear · **Intensity** Explosive · **Cue** “Fear refuses to release”  
**Clip** `03-terror.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 252,362 bytes

**Search aliases (source field)** `scared fear panic horror terrified`  
**Direction (VERBATIM):**

> The eyebrows pull up and together, the eyes lock wide open without blinking, the mouth stretches open, the chin tucks back, and the chest rises and falls with fast, shallow breaths.

### 04 · Rage

**Family** Anger · **Intensity** Explosive · **Cue** “Control breaks open”  
**Clip** `04-rage.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 280,036 bytes

**Search aliases (source field)** `furious explosive mad anger snarl`  
**Direction (VERBATIM):**

> The eyebrows slam down and inward, the upper lip peels back from the teeth, the nostrils flare, the neck tendons tighten, and the head pushes forward. The snarl holds as hard breaths move through the nose.

### 05 · Disgust

**Family** Disgust · **Intensity** Medium · **Cue** “Full recoil”  
**Clip** `05-disgust.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 424,575 bytes

**Search aliases (source field)** `revolted repelled gross distaste recoil`  
**Direction (VERBATIM):**

> The nose wrinkles hard and pulls the upper lip upward, the eyes squint nearly shut, the chin draws in, and the head recoils and turns away. The revolted expression holds.

### 06 · Crying

**Family** Sadness · **Intensity** Explosive · **Cue** “Composure collapses”  
**Clip** `06-crying.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 303,639 bytes

**Search aliases (source field)** `cry sob grief devastated tears`  
**Direction (VERBATIM):**

> The eyes and nose flush red, tears spill over the lower lid, the breath catches in visible stutters, the mouth pulls into a square shape, and the chin crumples and trembles. The shoulders begin to shake.

### 07 · Pain / Wince

**Family** Physical · **Intensity** Explosive · **Cue** “Sharp jolt”  
**Clip** `07-pain-wince.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 385,079 bytes

**Search aliases (source field)** `pain hurt wince grimace jolt`  
**Direction (VERBATIM):**

> The eyes clamp shut, the teeth bare in a hard grimace, the head snaps to one side, and one shoulder rises toward the ear. The face stays contracted before easing only slightly.

### 08 · Eye Roll

**Family** Social · **Intensity** Medium · **Cue** “Patience is gone”  
**Clip** `08-eye-roll.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 219,795 bytes

**Search aliases (source field)** `annoyed impatient dismissive sarcastic`  
**Direction (VERBATIM):**

> The eyes roll in a full, slow arc while the head tilts with the movement. Air pushes out through the nose, the eyes return with lowered lids, and a flat stare holds before the gaze turns away.

### 09 · Suspicion

**Family** Fear · **Intensity** Subtle · **Cue** “Something does not add up”  
**Clip** `09-suspicion.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 1 · 180,302 bytes

**Search aliases (source field)** `suspicious skeptical distrust wary`  
**Direction (VERBATIM):**

> The chin drops while the eyes stay lifted. One eyebrow rises higher, the head turns slightly so the gaze lands sideways, and the mouth tightens at one corner. The stare holds without blinking.

### 10 · Flirtation

**Family** Social · **Intensity** Subtle · **Cue** “Playful restraint”  
**Clip** `10-flirtation.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 248,124 bytes

**Search aliases (source field)** `flirty playful charming half smile`  
**Direction (VERBATIM):**

> The chin lowers, the gaze returns with a slow, deliberate blink, and a warm, playful half-smile grows at one corner of the mouth. The expression holds without rushing or breaking eye contact.

### 11 · Smug / Gloating

**Family** Social · **Intensity** Medium · **Cue** “Quiet superiority”  
**Clip** `11-smug-gloating.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 161,509 bytes

**Search aliases (source field)** `smug gloating smirk superior proud`  
**Direction (VERBATIM):**

> The eyelids lower, one corner of the mouth pulls into a slow smirk, the eyebrows rise once and settle, and the chin lifts slightly. The smirk holds through unbroken eye contact.

### 12 · Boredom

**Family** Physical · **Intensity** Subtle · **Cue** “Attention drains away”  
**Clip** `12-boredom.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 171,945 bytes

**Search aliases (source field)** `bored tired uninterested listless`  
**Direction (VERBATIM):**

> The eyelids grow heavy, the gaze drifts and loses focus, a slow blink lasts too long, the jaw slackens, and a long sigh lowers the chest. The head sinks and the body settles into stillness.

### 13 · Confusion

**Family** Surprise · **Intensity** Medium · **Cue** “Meaning will not settle”  
**Clip** `13-confusion.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 335,259 bytes

**Search aliases (source field)** `confused puzzled uncertain lost`  
**Direction (VERBATIM):**

> The eyebrows become asymmetric, one raised and one lowered. The eyes search rapidly, the head tilts sharply, and the mouth hangs slightly open. The puzzled expression deepens instead of resolving.

### 14 · Realization

**Family** Surprise · **Intensity** Medium · **Cue** “The answer lands”  
**Clip** `14-realization.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 264,485 bytes

**Search aliases (source field)** `realize epiphany recognition understanding`  
**Direction (VERBATIM):**

> A blank thinking expression breaks as the eyes widen, the eyebrows jump, the lips part on a silent breath, and focus snaps back. A slow nod follows while the knowing, slightly stunned look holds.

### 15 · Awe / Wonder

**Family** Joy · **Intensity** Medium · **Cue** “Drawn toward wonder”  
**Clip** `15-awe.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 301,564 bytes

**Search aliases (source field)** `awe wonder amazed inspired reverent`  
**Direction (VERBATIM):**

> The eyes widen gradually without tension in the brow, the mouth opens little by little, the head tilts upward, and the body leans forward. The open, reverent expression never drops.

### 16 · Determination

**Family** Drive · **Intensity** Medium · **Cue** “Resolve locks in”  
**Clip** `16-determination.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 245,992 bytes

**Search aliases (source field)** `determined resolve focused motivated`  
**Direction (VERBATIM):**

> The eyes lift and lock forward, a deep breath expands the chest, the jaw sets visibly at the hinge, the eyes narrow, and the shoulders roll back. One sharp nod completes the change.

### 17 · Frustration

**Family** Anger · **Intensity** Medium · **Cue** “Effort turns to defeat”  
**Clip** `17-frustration.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 2 · 293,026 bytes

**Search aliases (source field)** `frustrated defeated annoyed exasperated`  
**Direction (VERBATIM):**

> The eyes clamp shut, the jaw slides from side to side, a sharp breath pushes through the nose, and the head shakes once. The head tips back as one long defeated breath leaves the tension in the face.

### 18 · Anxiety

**Family** Fear · **Intensity** Medium · **Cue** “Restlessness will not stop”  
**Clip** `18-anxiety.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 256,540 bytes

**Search aliases (source field)** `anxious nervous worried restless tense`  
**Direction (VERBATIM):**

> The eyebrows stay knitted, the eyes flick rapidly from side to side, the lower lip pulls between the teeth, and breathing remains shallow and quick. The hands grip together as the weight keeps shifting.

### 19 · Sadness

**Family** Sadness · **Intensity** Subtle · **Cue** “Quiet hurt”  
**Clip** `19-sadness.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 240,912 bytes

**Search aliases (source field)** `sad quiet hurt sorrow downcast`  
**Direction (VERBATIM):**

> The inner corners of the eyebrows pull up and together, the mouth corners drag down, the chin trembles once, and the gaze sinks as the head lowers. A slow blink and hard swallow fail to change the expression.

### 20 · Guilt

**Family** Sadness · **Intensity** Subtle · **Cue** “The truth weighs down”  
**Clip** `20-guilt.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 231,553 bytes

**Search aliases (source field)** `guilty remorse regret ashamed sorry`  
**Direction (VERBATIM):**

> The mouth opens but no words come. The eyes slide down and away, the head lowers, a hard swallow moves through the throat, and one hand reaches to the back of the neck. The gaze stays on the floor.

### 21 · Embarrassment

**Family** Social · **Intensity** Medium · **Cue** “Confidence folds inward”  
**Clip** `21-embarrassment.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 242,755 bytes

**Search aliases (source field)** `embarrassed awkward ashamed blushing`  
**Direction (VERBATIM):**

> Color rises in the cheeks, the eyes dart down and to the side, and an awkward pressed-lip half-smile appears. The head ducks and turns away while one hand rises near the mouth. The eyes stay lowered.

### 22 · Exhaustion

**Family** Physical · **Intensity** Subtle · **Cue** “Nothing left to give”  
**Clip** `22-exhaustion.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 162,655 bytes

**Search aliases (source field)** `exhausted tired drained sleepy fatigue`  
**Direction (VERBATIM):**

> The eyelids drag downward, a long blink stays closed too long, the head drifts down and lifts again slowly, the jaw hangs slack, and one long breath empties out. The eyes reopen only halfway.

### 23 · Relief

**Family** Joy · **Intensity** Medium · **Cue** “Pressure finally releases”  
**Clip** `23-relief.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 354,287 bytes

**Search aliases (source field)** `relieved safe reassured tension release`  
**Direction (VERBATIM):**

> A large visible exhale empties the chest, the eyes close, the raised eyebrows drop to neutral, and the shoulders collapse downward. One hand rises to the forehead. A small, shaky smile appears only after the breath finishes.

### 24 · Pride

**Family** Drive · **Intensity** Subtle · **Cue** “Satisfaction held quietly”  
**Clip** `24-pride.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 265,162 bytes

**Search aliases (source field)** `proud satisfied achievement confidence`  
**Direction (VERBATIM):**

> The chin lifts, the chest expands, and a closed-lip smile spreads slowly and evenly. The shoulders roll back, followed by one slow, satisfied blink. The smile remains as the arms fold.

### 25 · Nervous Fake Smile

**Family** Social · **Intensity** Subtle · **Cue** “Smile without warmth”  
**Clip** `25-nervous-fake-smile.mp4` — 1280×720 · 24 fps · 7.072 s · h264 + AAC 32 kHz stereo · media host 3 · 364,593 bytes

**Search aliases (source field)** `nervous fake smile strained awkward masking`  
**Direction (VERBATIM):**

> The mouth stretches into a smile while the eyes stay flat, with no crinkling at the corners. Blinking speeds up, the throat makes a hard swallow, and the gaze drops before the strained smile snaps back into place.


---

## 2. How the directions are constructed

Measured across the 25 (all figures computed from the verbatim text in `directions_raw.json`, not
estimated):

| Property | Value |
|---|---|
| total direction text | 4,832 characters |
| length | 170–224 chars, mean 193; mean 34 words |
| structure | 5–7 comma clauses (mean 5.6), in 1–3 sentences (**18 of 25 are exactly 2**) |
| emotion adjectives | **0 of 25** |
| setting / camera / wardrobe nouns | **0 of 25** (one gaze target: "the floor") |
| intensity split | 6 Explosive · 11 Medium · 8 Subtle |
| family split | Social 5 · Joy 3 · Surprise 3 · Fear 3 · Sadness 3 · Physical 3 · Anger 2 · Drive 2 · Disgust 1 |

### 2.1 The recurring sentence pattern

Seven slots, in this order, every time:

1. **Name a face part and give it a direction.** `The eyes squeeze into crinkled slits`, `The
   eyebrows slam down and inward`. 22 of 25 open on a named part (eyes 8, eyebrows 4, chin 3,
   eyelids 3, mouth 2, nose 1, inner eyebrow corners 1); the other 3 open on an event (`A blank
   thinking expression breaks as…`, `Color rises in the cheeks`, `A large visible exhale empties the
   chest`).
2. **Stack mechanical clauses, one unit of movement each** — mouth, then head/neck. Across the set:
   eyes 19, head 15, mouth 12, eyebrows 9, chin 8, nose 5, jaw 5.
3. **Add the involuntary layer**: breath, blink or swallow appears in **18 of 25** (breath 7, blink
   6). It is what makes a performance read as a body rather than a face.
4. **Add a body vector** — but only in **11 of 25**, and always last: shoulders 5, chest 5, hand 3,
   weight 1, arms 1.
5. **Time it explicitly.** 22 of 25 carry a rate or magnitude word: *slowly, gradually, little by
   little, once, again, lasts too long, halfway, only, slightly, nearly, fully, to one side*.
6. **Close on residue, not on the peak.** 14 of 25 end with a hold/remain/settle/keep/stay clause.
   The label for the emotion, where it appears at all, sits here, *after* the mechanics.
7. **Define it by what does not happen** in 6 of 25 (Terror, Suspicion, Flirtation, Awe, Guilt,
   Nervous Fake Smile): `without blinking`, `without rushing or breaking eye contact`, `never drops`,
   `no words come`, `no crinkling at the corners`. The negation is the anti-caricature device.

Intensity is **not** length. Explosive entries average 5.5 clauses, Subtle 5.8. Intensity is the
**verb class** plus the restraint clause:

| Tier | clause mean | impact verbs (slam, snap, peel, squeeze, jerk, clamp) | sustained verbs (stay, hold, drift, tighten, drag, settle) | carries a negation | carries breath/blink |
|---|---|---|---|---|---|
| Explosive (6) | 5.5 | **6/6** | 4/6 | 1/6 | 5/6 |
| Medium (11) | 5.5 | — | — | 1/11 | 5/11 |
| Subtle (8) | 5.8 | **1/8** | **7/8** | 4/8 | **8/8** |

Subtle opens lower on the face too: chin 3, eyelids 2, mouth 2 (vs eyes/eyebrows for Explosive).

### 2.2 Three entries broken down, clause by clause

**Rage — Explosive, 6 clauses, 2 sentences.** The whole method in one entry, label last.

| # | clause (verbatim) | what the clause is doing |
|---|---|---|
| 1 | `The eyebrows slam down and inward,` | upper face first; one part, one direction pair (down + inward), impact verb `slam` |
| 2 | `the upper lip peels back from the teeth,` | mouth; motion given relative to a landmark (`from the teeth`) so the shape is unambiguous |
| 3 | `the nostrils flare,` | micro-part, single beat, cheap to render |
| 4 | `the neck tendons tighten,` | structural tension — tension is shown in anatomy, not in an adjective |
| 5 | `and the head pushes forward.` | the one body vector: the emotion has a direction in space |
| 6 | `The snarl holds as hard breaths move through the nose.` | residue + involuntary in one clause; **the emotion word "snarl" arrives only here**, naming what the face is already visibly doing |

**Anxiety — Medium, 5 clauses, 2 sentences.** Restlessness written as self-contact and rate, never
as a face shape.

| # | clause (verbatim) | what the clause is doing |
|---|---|---|
| 1 | `The eyebrows stay knitted,` | *sustained* verb (`stay`) — a held state, not a movement; sets the tone for the tier |
| 2 | `the eyes flick rapidly from side to side,` | rate word (`rapidly`) + direction (`from side to side`) — searching, and pointedly **not** at the lens |
| 3 | `the lower lip pulls between the teeth,` | self-contact micro-action; the body does something to itself |
| 4 | `and breathing remains shallow and quick.` | involuntary promoted to a full clause with both depth (`shallow`) and rate (`quick`) |
| 5 | `The hands grip together as the weight keeps shifting.` | below the neck, one clause carrying the whole body: hands grip (static) while weight shifts (dynamic) — two opposing states at once |

**Suspicion — Subtle, 6 clauses, 2 sentences.** The emotion lives entirely in the eyes and in
asymmetry.

| # | clause (verbatim) | what the clause is doing |
|---|---|---|
| 1 | `The chin drops while the eyes stay lifted.` | two opposite vectors in one clause; `while` is how this set writes simultaneous contradiction |
| 2 | `One eyebrow rises higher,` | asymmetry — one-sided units read as thought, symmetrical ones read as pantomime |
| 3 | `the head turns slightly so the gaze lands sideways,` | head action given a purpose and an outcome (`so the gaze lands sideways`) |
| 4 | `and the mouth tightens at one corner.` | corner-level micro-action instead of a whole-mouth shape |
| 5 | `The stare holds without blinking.` | residue and restraint in a single clause |

### 2.3 The rules that fall out of the 25

1. **Name parts, never feelings.** No emotion adjective exists anywhere in the set.
2. **Order is fixed**: upper face → mouth → head/neck → body vector → involuntary → residue.
3. **One mechanical unit per clause**, each with a direction (`down and inward`, `back`, `sideways`,
   `up and together`).
4. **Timing is always explicit** — at least one rate or magnitude word per direction.
5. **Put the involuntary layer in** (18 of 25): breath, blink, swallow. It is the difference
   between a face and a person.
6. **End on residue**, not on the peak: what the expression is doing when the shot ends.
7. **Intensity is verb class + restraint**, not clause count and not adjectives.
8. **Write the label last, if at all** — the mechanics carry it.

---

## 3. Emotion → the behaviour that renders it → the cliché to avoid

Column 2 is a compression of each verbatim direction in §1 (go back to §1 for the wording you
actually paste). Column 3 is **synthesis, not from the source**: it is the generic default a video
model reaches for when the bare emotion noun is all you give it, anchored to the `aliases` field that
ships with each entry — the aliases are the retrieval vocabulary, and a model handed only that
vocabulary animates the caricature rather than the behaviour.

| Emotion | The behaviour that renders it (from the verbatim direction) | The cliché to avoid — what comes out if you only name the emotion |
|---|---|---|
| Joy / Laughter | eyes squeezed to crinkled slits, mouth wide with teeth, head drops forward then tips back, shoulders bounce per breath, settles into a wide lingering grin | a symmetrical toothy grin held rigidly, eyes untouched and uncrinkled (the eyes are what make it real) |
| Shock | eyes snapped wide with white above the iris, brows shot up, jaw fully open, head jerked back, face frozen until one blink | hands to cheeks, a gasp with the whole body, no freeze and no blink timing |
| Terror | brows up and together, eyes locked wide unblinking, mouth stretched, chin tucked back, chest rising on fast shallow breaths | a scream: mouth wide, no breath rhythm, no chin tuck, no unblinking lock |
| Rage | brows slammed down and inward, upper lip peeled off the teeth, nostrils flared, neck tendons tight, head pushed forward, snarl held through hard nasal breaths | shouting with clenched fists and wide eyes; the snarl shape and the nostril/neck anatomy are what read as rage on a close-up |
| Disgust | nose wrinkled hard pulling the lip up, eyes squinted nearly shut, chin drawn in, head recoils and turns away, held | tongue out or a gagging gesture; a full-body shudder; the nose and the squint are the load-bearing parts |
| Crying | eyes and nose flushed red, tears spilling over the lower lid, breath catching in stutters, square mouth, chin crumpling and trembling, shoulders shaking | a single tear on a neutral face, or a wail; no reddening, no breath stutter, no chin collapse |
| Pain / Wince | eyes clamped shut, teeth bared in a grimace, head snapped to one side, one shoulder rising toward the ear, face held contracted | a full scream; pain in a close-up is a flinch that stays flinched, not a vocal performance |
| Eye Roll | eyes rolling a full slow arc with the head tilting along, air pushed out through the nose, eyes returning under lowered lids, flat stare, then the gaze breaks away | a head that rotates with the eyes on a 90° arc; the roll is an eye event with a small head assist, and the held flat stare after it is the payoff |
| Suspicion | chin dropped with eyes lifted, one brow higher, head turned so the gaze lands sideways, mouth tightened at one corner, stare held unblinking | chin-stroking, a slow nod, narrowed eyes at the lens; suspicion looks *off-axis* and holds |
| Flirtation | chin lowered, a slow deliberate blink, warm half-smile growing at one corner, expression held without rushing or breaking eye contact | a wink, a lip bite, eyebrows pumping; the whole effect is a blink rate and a corner of the mouth |
| Smug / Gloating | eyelids lowered, one mouth corner pulled into a slow smirk, brows rising once and settling, chin lifting slightly, smirk held through unbroken eye contact | a villainous wide grin; smug is a *reduced* expression — eyelids down, one corner, chin up |
| Boredom | eyelids heavy, gaze drifting out of focus, one blink lasting too long, jaw slackening, a long sigh lowering the chest, head sinking into stillness | a yawn on cue, a big eye roll, clock-watching; boredom is droop and loss of focus, and it needs the long blink |
| Confusion | asymmetric brows (one raised, one lowered), eyes searching quickly, sharp head tilt, mouth slightly open, the puzzle deepening rather than resolving | a head scratch, a shrug, a comic double-take; confusion is the brows fighting each other |
| Realization | a blank thinking face breaking: eyes widening, brows jumping, lips parting on a silent breath, focus snapping back, then a slow nod while the stunned look holds | a lightbulb gesture, a finger raised, a gasp; the direction is *the break* from a prior blank state — so the shot must start blank |
| Awe / Wonder | eyes widening gradually with no brow tension, mouth opening little by little, head tilting up, body leaning forward, the open expression never dropping | mouth agape with blank eyes staring at nothing; awe is slow onset with no brow tension (brow tension is what makes the wide eyes read as fear) |
| Determination | eyes lifting and locking forward, deep breath expanding the chest, jaw setting visibly at the hinge, eyes narrowing, shoulders rolling back, one sharp nod | the "determined face": furrowed brow and a fist clench; resolve is a breath and a jaw hinge, and it ends on one nod |
| Frustration | eyes clamped shut, jaw sliding side to side, sharp breath through the nose, one head shake, head tipping back on one long defeated breath | hair-pulling, a slammed fist; frustration is the jaw grinding plus the breath leaving |
| Anxiety | brows knitted, eyes flicking rapidly side to side, lower lip pulled between the teeth, shallow quick breathing, hands gripping while the weight keeps shifting | trembling, hand-wringing at the lens, visible shaking; the tell is the eye flick rate and the self-contact |
| Sadness | inner brow corners up and together, mouth corners dragged down, one chin tremble, gaze sinking as the head lowers, a slow blink and a hard swallow that change nothing | a single tear and a pout; sadness is the *inner* brow corners and a swallow that fails to reset the face |
| Guilt | mouth opens with no words, eyes sliding down and away, head lowering, hard swallow, one hand to the back of the neck, gaze pinned to the floor | head in hands, sobbing; guilt is a failed attempt to speak plus a self-soothing touch |
| Embarrassment | colour rising in the cheeks, eyes darting down and sideways, awkward pressed-lip half-smile, head ducking and turning away, one hand rising near the mouth | a face-palm, a loud fake laugh; embarrassment is the half-smile and the hand that stops short of covering |
| Exhaustion | eyelids dragging down, a long blink closed too long, head drifting down and lifting slowly, jaw slack, one long breath emptying out, eyes reopening only halfway | a yawn, a stretch; exhaustion is the half-open eyes after the blink and the too-long closure |
| Relief | a large visible exhale, eyes closing, raised brows dropping to neutral, shoulders collapsing down, one hand to the forehead, a small shaky smile only after the breath finishes | an exaggerated "phew" and a big grin; relief is sequenced — the smile must arrive *after* the breath, or it reads as joy |
| Pride | chin lifting, chest expanding, a closed-lip smile spreading slowly and evenly, shoulders rolling back, one slow satisfied blink, the smile held as the arms fold | arms crossed with a wide grin; pride is a closed mouth and an unhurried spread, and the blink is the signature |
| Nervous Fake Smile | mouth stretched into a smile while the eyes stay flat with no crinkling, blinking speeding up, a hard swallow, gaze dropping, the strained smile snapping back | a broad genuine grin; the whole direction exists in the missing eye crinkle and the blink rate |

---

## 4. Transplanting a direction into a different scene

The source's own instruction is the whole method: *"Add it after your own scene and trigger."* The
directions are deliberately setting-free, so the transplant is mostly about **rebinding the words
that secretly need a target**.

1. **Keep the mechanics, supply the trigger.** The cue line is the trigger (`Laughter breaks loose`,
   `The answer lands`, `Pressure finally releases`). In a scene you must write what causes it: the
   line just spoken, the thing just seen. The direction has no cause in it by design.
2. **Rebind every reference to an unstated other.** These clauses assume a person facing a lens in a
   solo frame, so they point at targets your scene has to define. **Nine of the 25** contain such a
   clause: `turns away` (Disgust, Eye Roll, Embarrassment) — away from whom? `pushes forward` (Rage)
   and `leans forward` (Awe) — toward whom? `eye contact` / `the stare holds` (Flirtation, Smug) —
   with the lens, or with the other character? `the gaze lands sideways` (Suspicion) — at what? And
   `The gaze stays on the floor` (Guilt) — the single line in the entire set that names a piece of a
   set; in another scene it becomes whatever surface is below the actor (table, phone, hands in lap),
   or the line is dropped and the head-lower kept. **Three more** are not directional but assume both
   hands are free: `one hand reaches to the back of the neck` (Guilt), `one hand rises near the mouth`
   (Embarrassment), `The hands grip together` (Anxiety) — they collide with props, phones and held
   objects.
3. **Re-fit to the shot length.** Each study is a complete 7.07 s arc: onset → build → residue. In a
   2–3 s shot, keep the **onset clauses plus one hold clause** and drop the rest; a 2 s shot cannot
   carry five beats. Never trim by deleting the involuntary clause (breath/blink) — that is the one
   that survives best at short lengths.
4. **Scale intensity by swapping verbs, not by adding adverbs.** To go down a tier: replace the
   impact verb with a sustained verb (`slam` → `stay`, `snap` → `drift`), move the opening further
   down the face (eyes → chin/eyelids), and add or keep the negation clause. To go up: impact verb,
   open on the eyes/brows, add the body vector.
5. **One emotion per shot block.** Concatenating two directions averages them into mush. If a shot
   contains a change of state, write the change the way the set itself does — as a break from a
   prior condition: Realization's `A blank thinking expression breaks as…` and Relief's `A small,
   shaky smile appears only after the breath finishes` are the two built-in models for that.
6. **Keep the negatives.** The `without blinking`, `no crinkling`, `no words come` clauses are what
   stop a model from substituting the caricature in §3. They are the cheapest words in the prompt and
   the first ones a rewriter deletes.
7. **Re-check the wardrobe and the face.** The studies are unstyled (plain long-sleeve top, hair
   loose, no jewellery, no noticeable makeup). A beard, glasses, a hat, a high collar or long hair over
   the face will hide exactly the parts the directions animate (inner brow corners, nose wrinkle,
   chin tremble, mouth corners) — either clear the face or move down a tier.

Worked example — Suspicion (verbatim) transplanted into a kitchen, two people:

    She keeps her chin dropped while her eyes stay lifted to him. One eyebrow rises higher, her head
    turns slightly so her gaze lands on the mug he set down, and her mouth tightens at one corner.
    She holds the stare without blinking for two beats, then looks away at the sink.

The mechanics are untouched; `sideways` became an object, and the held stare was given a target and
a release.

---

## 5. Directing emotion inside a locked-block prompt

The anatomy this pipeline generates (from `research/27-seedance25-higgsfield-playbook.md`, emitted by
`scripts/seedance_prompt.py`) is:

    [GLOBAL LOOK — LOCKED, APPLIES TO EVERY SHOT]   camera, lens, stock, stop, grade, grain
    [CAST — IDENTICAL IN EVERY SHOT]               one line per person, wardrobe and body
    [LOCATION]                                      set, props, where the bodies sit
    SHOT n (0:00-0:02.5) — ANGLE, MOVEMENT          header from the movement vocabulary
    <staging and action>  <performance>  <camera sentence>
    [SOUND]                                         ambience, music off, dialogue sync

### Where the performance line goes

Inside its shot block, **attached to the beat it belongs to** — never in the global blocks, never as
a block of its own at the end of the prompt. The working order inside a shot body:

1. **header** — timecode, angle and the one movement name from the vocabulary;
2. **staging** — where the bodies are and what starts the beat;
3. **performance line** — the direction, rebound per §4, directly after the staging it belongs to;
4. **camera sentence** — movement, speed, framing (the dance project's shots carry it here, as
   `Camera locked wide, 24 mm at hip height, no zoom and no push in.`);
5. **constraints** — `one head, one pair of shoulders`, `no text anywhere in frame`, the negatives.

Mechanically, `scripts/seedance_prompt.py` appends `shot["performance"]` to the end of `shot["body"]`
if it is not already contained (`shot_body()`), which puts it *after* the camera sentence in today's
shot bodies. For a reaction or performance beat, hoist the camera sentence to the end and let the
performance line sit next to the staging: the performance is the shot's subject there, and in the
reference set it is the only thing in the frame. One direction per shot block; never let one
performance line straddle two shots, because the cut resets the face and the second half of the arc
will play on nothing.

### How the performance interacts with camera movement

The evidence for the rule is the library itself: **all 25 studies are locked off** — identical
framing 0.75 s and 2.5 s into the take while the performer moved, no cuts in any of them, one 7.072 s
take at 1280×720/24, chest-up. The reference set removes camera entirely so that the only variable
is the acting. That is the calibration a performance line is written against.

- **A strong move eats a subtle performance.** The Subtle tier's whole payload is eyelid height, a
  corner of the mouth, a blink that lasts too long — one or two percent of the frame. A whip pan,
  crash zoom or travelling dolly spends the same frame real estate on background motion and the
  micro-action stops being readable. Pair Subtle directions with **static framing or pixel-level
  micro-drift**, and let the cut — not the camera — supply the emphasis.
- **Spend the movement budget on the explosive beat.** The pipeline's own check allows **one** camera
  movement per shot. Given a sequence, give the move to the Explosive/Medium direction (the
  performance is large enough to survive a changing frame) and keep the reaction shot after it
  static. Two moving shots in a row costs the contrast that makes the second one matter.
- **Mind the repo's global look line.** The playbook's look block says `Handheld with micro-drift,
  never locked off`. Against these studies, "micro-drift" has to mean pixels over the take, not a
  wandering frame; if the drift is visible against a static background, the take reads as a camera
  performance. If a Subtle direction cannot be shot static within the look, change the look for that
  shot rather than gambling with the performance.
- **Frame the eyes.** The studies frame head and shoulders (mid-chest up, centred, eye level), so the
  whole direction vocabulary — eyelid height, one raised brow, a mouth corner — occupies a few pixels
  of a 720-line, 24 fps frame. If your scene frames the actor smaller than that, no Subtle direction
  survives the scaling; move up a tier or move the camera in.
- **Mind the fade and the tail.** The Awe study fades up from black over about a second (first
  sampled frame luma 24 → 83 within 1 s); the other 24 open at full level. If you want the fade, it
  is a global-look decision, not a performance one — and the performance's onset clause has to start
  *after* the fade finishes or it is spent in the dark.

---

## 6. Sources, files, and what is missing

Fetched 2026-09-18 (all captures in `research/refs/direction/emotion/`):

| Source | Size | File |
|---|---|---|
| `https://seedance-emotion-direction.vercel.app/` — HTML shell | 1,201 B | `index_shell.html` |
| the same URL's app bundle (hashed JS) — carries the whole dataset | 206,835 B | `source_bundle.js` |
| the data array sliced from that bundle, exactly as shipped | 9,086 B | `raw_data_array.js` |
| parsed dataset, 25 objects, all fields | 10,663 B | `directions_raw.json` |
| rendered live DOM (stealthy fetch, `--ai-targeted`) — verbatim check | 9,675 B | `live_render_scrapling.md` |
| per-clip HTTP probe: host group, status, bytes, content-type | 3,082 B | `video_probe.json` |
| per-clip motion probe: cuts, frame diff, corner patches | 7,535 B | `video_motion_probe.json` |
| per-clip measurements: codecs, audio levels, luma, corner patches | 15,217 B | `media_measurements.json` |
| vision-verified frame pairs (Awe 0/0.75 s, Sadness 1.0/3.5 s) | 40 KB | `probe_frame_*_montage.jpg` |
| a single clip's frames (Nervous Fake Smile 1.25 s / end) | 58 KB | `probe_frame_frame_a.jpg`, `_b.jpg` |

Clips: 25 files under `https://seedance-emotion-media-{1\|2\|3}.vercel.app/videos/`, all 200 /
`video/mp4`, total 6,762,623 bytes downloaded for measurement (per-file sizes in
`media_measurements.json`). Caption track
`https://seedance-emotion-direction.vercel.app/captions/no-dialogue.vtt` — 3 lines, no cues.

Repo cross-references used: `research/27-seedance25-higgsfield-playbook.md` (locked-block anatomy and
the "no shot carries two camera moves"/micro-drift rules), `scripts/seedance_prompt.py`
(`shot_body()`, the `performance` field, the movement vocabulary load from
`research/refs/direction/camera-movement/prompts_raw.json`), `projects/tiktok-dance-invite-higgsfield.json`
(the live shot bodies the performance line will join).

**Nothing of the 25 was lost.** All 25 names, families, intensities, cues, aliases and direction
texts were captured twice — once from the bundle array, once from the rendered DOM — and the two
agree byte-for-byte. `directions_raw.json` is the complete dataset.

Known gaps, so they are not discovered later:

- **Not in the source at all**: which model or route generated the studies, who the performer is,
  whether it is the same performer in all 25, the site's own per-study notes, and posters — the
  component references `posterSrc` but **no entry defines it**, so the grid shows video without
  poster images.
- **The clips are not silent**, despite the site's "audio … intentionally removed" line: each has an
  AAC stereo 32 kHz track (mean −41.6 to −24.4 dB, peak −23.6 to −5.5 dB — room tone and breath). The
  caption file is an empty `NOTE`. Take "performance-only" as true; take "no audio" as marketing.
- **Host groups are fixed**: 01–09 on `-media-1`, 10–17 on `-media-2`, 18–25 on `-media-3`. A wrong
  pairing 404s, which is easy to mistake for a dead clip.
- **Awe (15) fades up from black** over roughly a second; the rest open at full level. This also
  explains the two whole-frame difference spikes that the first motion sweep flagged on that clip —
  checked frame by frame at 12 fps and by eye, it is an exposure lift plus the head lift, **not a
  cut**. No cut was detected in any of the 25.
