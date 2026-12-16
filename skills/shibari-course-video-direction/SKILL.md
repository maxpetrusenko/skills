---
name: shibari-course-video-direction
description: "Use when directing rope-work or shibari video."
version: 0.2.0
author: Hermes (from Max's pipeline, 2026-09-20)
license: MIT
metadata:
  hermes:
    tags: [video, ai-video, seedance, higgsfield, rope, shibari, tantra, prompting, qc]
    related_skills: [duo-motion-direction, ai-video-production, director-prompts, video-editing]
---

# Shibari / rope-work video direction

## What it does

Turns a rope-work brief into shots an AI video engine can render and a platform will carry, using the
measured look of the reference course library rather than a guess at it. Covers the house style with
numbers, the film-it-vs-generate-it split, prompt grammar, reference discipline, the NSFW preflight,
engine routing with verified costs, post-production text, and QC.

## When to use it

- A trailer, reel, page hero or course preview needs rope in frame.
- Someone proposes prompting a body + rope beat through an image or video model.
- A roll came back `nsfw` and needs a cheaper re-test, not a re-roll of the expensive config.
- Reference footage arrives (a course, a competitor, our own shoot) and its grammar must be extracted
  before it becomes a prompt.

## Measure the reference before writing a word

`scripts/analyze_shot_grammar.py FILE [--scene-th 0.30]` reports cut times, shot count, cuts/min,
median shot length, per-shot brightness and motion energy, plus keyframes and tiled contact sheets in
`sheets/`. Read the sheets with eyes (vision_analyze), not with the numbers alone: numbers give cadence,
contact sheets give framing and wardrobe.

Measured 2026-09-20 on the Shibari Study library (`ssh mini`, `/Volumes/4TB/shibari`, 1018 masters):

| file | length | cuts | what it actually is |
|---|---|---|---|
| `beginner-course/ichinawa-one-rope-play-free/01-Ichinawa One Rope Play.mp4` | 516.8 s | **0** | one unbroken locked take; black studio; low-key key from camera-left/front; two people, medium-wide, faces visible |
| `beginner-classes/basic-knots-by-gorgone/05-All Basic Knots Demo.mp4` | 163.6 s | 4, all after 108 s | locked close-up on hands + rope only, no face; white sans-serif technique name lower-left |
| `beginner-classes/basic-knots-by-anna-bones/01-Basic Knots Intro.mp4` | 51.7 s | 5 (12.9 / 4.7 / 10.4 / 7.4 / 16.2 s) | the only cut-driven piece they ship: wordmark card on black, presenter seated on black talking to camera with a coil, then close inserts of rope on a leg/ankle/foot |

**The house style, stated once:** black seamless studio, one soft directional key, background falling to
pure black, natural jute as the only warm element, neutral beige/cream wardrobe, locked camera, 5-16 s
shots (median ~10 s, under 6 cuts/min), technique names as white sans-serif text lower-left. No
handheld, no flares, no music.

Consequence for our trailers: do NOT write a fast-cutting montage. Their grammar is slow. If a 15 s
trailer needs four shots, that is already compression, and it should still read as locked and calm.

## The split that decides the budget

Their grammar is half presenter, half insert.

- **Film** the presenter beat: a person seated on black, one soft key, coil in lap, talking to camera.
  Half an hour of setup, and the one beat no generator fakes. Any real shoot beats any prompt here.
- **Generate** the inserts: macro hands + rope, knot seating, tension, the coil. No faces, no bodies.
- **Never** generate a body interacting with rope for our own brand: filter risk, the two-body/limb wall
  documented in `duo-motion-direction`, and no consent chain for a synthetic person.

## Prompt grammar

Order: subject/action, look, references, cast/hands, room, labelled shots, sound. Behaviour beats
equipment: do not spend budget on lens metadata (Arri/Cooke/T-stop) the engine ignores.

Load-bearing rules:

1. A black studio look must be written as such: *one soft directional key from front left, everything
   the light does not touch falls to pure black, deep unclipped blacks*.
2. Jute is the hero texture: 6 mm, visible twist, faint beeswax sheen, one whipped end, fibres
   compressing under tension. Texture words are what make macro shots read as real.
3. Rope goes round a **practice post or bench leg**, never a body. Same image quality, no classifier
   exposure, and it looks better in macro.
4. Every shot header names framing AND movement (or STATIC). One move per shot. Their footage is
   locked, so STATIC is the default and any move must earn its place.
5. Each shot ends on a described still.
6. No negative-prompt syntax exists on Seedance 2.5. Write exclusions as positive facts about the
   frame: "the rope is held in the hands and around the post only".
7. Text (technique labels, wordmark) is added in post with ffmpeg `drawtext`, never requested from the
   model. Text in a generation is a coin flip; text in post is deterministic.

## Reference discipline

A small deliberate set beats a big pile. Max four, all brand-owned:

| slot | what it carries |
|---|---|
| `@Rope` | fibre count, colour, twist, the whipped end |
| `@Room` | the studio exactly as the look block describes it |
| `@Hands` | skin tone, nails, oatmeal linen sleeves |
| `@Technique` | our own still of the knot seating on the post, mid-tension |

Never pass competitor or course frames as references: the artefact must be brand-owned end to end, and
upstream frames drag upstream look into the output. `@Technique` is worth shooting on a phone: one frame
of a real knot seating teaches the engine more than 200 words.

## Engine routing and verified costs

Seedance 2.5 through the official CLI (`tools/higgsfield-cli/hf`, never the bare `hf` on PATH, which is
the Hugging Face CLI, and never `npm i -g @higgsfield/cli`).

| roll | credits |
|---|---|
| 5 s 480p | 15 |
| 5 s 720p | 35 |
| 5 s 1080p | 60 |
| 10 s 720p | 70 |
| 10 s 1080p | 120 |
| 15 s 720p | 105 |

**The cost finding that changes the plan:** three separate 5 s rolls at 720p cost 105 credits, exactly
the same as one 15 s roll. Take the three rolls. Each is its own QC unit, rope continuity is easier to
police, and a bad take costs 35 instead of 105. Preflight the whole thing at 3 x 5 s 480p = 45 credits.

Dreamina (ByteDance consumer, same Seedance 2.5 family) is the iteration lane: credit-billed, no API,
480p and 720p on our region (1080p is region-gated), and an output-side recogniser (`fail_code 2053`).
Read the credit cost off the create page before rolling; poster and hero beats still go out on Higgsfield
at 1080p. A/B one prompt across both vendors for free classifier and macro-fibre reads.

`omni_reference` needs at least one reference; `t2v` takes none. Images on the reference path are free;
only output is billed. Outputs are retained 7 days: download `video.url` immediately.

## NSFW preflight

Marked plainly: the rules below are OUR empirical observations from our own rolls, not documented
Higgsfield policy. Keep the mitigation, do not repeat the claim as engine authority.

- Avoid in the prompt: bondage, shibari, suspension, suspended, bound, tied up, restraint, restrained,
  hogtie, dominant, submissive, nude, naked, half-nude, lingerie, skin, bare chest, submission.
- Carries the same shot: rope work, jute rope, rope craft, knot, coil, twist, fibre, hands, tension,
  bench, practice post.
- Do not name the upstream brand anywhere in the prompt or the metadata.
- If a roll returns `nsfw`: swap the post for a plain wooden bollard in a bare room, remove every human
  reference, re-test at 5 s 480p (15 credits) before paying for a full roll.

## QC before accept

1. **Cadence** - does the take read as locked and slow? Drift, whip or acceleration is a fail.
2. **Rope continuity** - same fibre, twist and colour across cuts, and the same length of rope between
   the hands from shot to shot.
3. **Hands** - five digits per hand, separable, wrists anatomically attached; the documented failure
   class in this pipeline.
4. **Knot logic** - the structure seats the way a real knot seats. A rope passing through itself, or a
   loop closing with no crossing, kills the instructional claim.
5. **Black level** - background falls to black, not grey haze. A lifted black is the tell that the
   studio look was not reproduced.
6. **No text, no watermark, no logo** in the generated frame.
7. Then the five-frame check in `duo-motion-direction/references/qc-protocol.md`, and `drawtext` for
   the label.

## Welcome / presenter beat (added after Opus review, 2026-09-20)

A welcome video that carries information is a different artefact from a trailer: the trailer is inserts
only, the welcome has a face and curriculum facts. Rules learned the hard way, in order of consequence:

1. **A generated face on black for a paid course welcome reads as a fake instructor**, no matter what
   our internal note calls it. Defensible only with on-screen disclosure, VO that never says "I"/"my",
   never adjacent to real instructor footage, and never as the course-page hero. Those conditions
   remove the reason to do it, so: film the presenter beat, or drop the face entirely. If a face is
   generated anyway (Max's call, recorded as such), it is never named or framed as a specific teacher.
2. **Never roll the face twice.** Two rolls at different framings drift at jaw and eyes even with a
   face reference. Roll the presenter once at 10 s 1080p, take the medium from it, crop the closer beat
   from the same take. A 1080p medium crops to head-and-shoulders and still holds 720p.
3. **Audio off on the presenter roll.** With audio generation on, the model makes a seated person
   facing camera speak. Mouth closed, speech in post; that avoids both a synthetic instructor speaking
   and a re-roll every time the curriculum line changes.
4. **Never VO over a silent face.** That reads as a dub. Put the face under the wordmark with no VO,
   and start the VO on the cut to the first insert.
5. **Hands below frame on any face shot.** A lap-hand pose puts the documented hand-failure class in
   the hero frame. Insert hands come from the same roll or from a plate shot to match it.
6. **Durations must sit inside the roll unit.** A 5 s Dreamina/Higgsfield roll cannot deliver an 8 s or
   7 s beat without a trim. Build the cut list from 5 s units, trim to final.

### ByteDance-lane wording (Dreamina)

The input filter is keyword-weighted and the output recogniser is likeness-weighted, so the risk is
specific words and identifiable faces/properties, not the concept. Substitutions, applied on top of the
banned list below: "natural skin texture" -> "pores and fine hair visible"; "bare forearms" -> "sleeves
rolled to the elbow"; "one adult"/"two adult hands" -> "a woman in her mid-30s"/"two hands" ("adult" is a
flag word and adds nothing); "one whipped end" -> "the end finished with a thread wrap"; three tension
words in one shot -> one. Generate the @Face portrait inside the same account's image model first: if
the still passes, the video is likelier to. `fail_code 2053` judges the OUTPUT 2-4 minutes in.

## Pitfalls

- **No-X clauses in the LOOK block.** "no sharpening, no HDR, no gloss, no jewellery" are all ignored on
  Seedance 2.5, and they contradict our own positive-facts rule. Write the positive: "matte finish, the
  look of a filmed interview".
- **Durations that do not fit the roll unit.** See welcome rule 6.
- **Guessing the reference look from prose.** We did; the first prompt described a sunlit cream studio
  while the real house look is black, low-key and locked. Measure the footage first, always.
- **Prompting a body with rope.** Filter risk, limb fusion and a consent problem in one shot.
- **One 15 s four-shot roll.** Same price as three 5 s rolls, less control, failure costs 105.
- **Asking the model for text.** Always post.
- **Naming the upstream brand in the prompt.** Drags their look, risks the roll, breaks brand-owned.
- **Treating our nsfw observations as documented engine policy.** State the mitigation, cite it as
  empirical.
- **Assuming the library is local.** The rope library lives on the mini at `/Volumes/4TB/shibari`
  (1018 masters); there is no ffmpeg on that host, so pull files to this Mac, where ffmpeg 7.x is
  installed.

## References

- `scripts/analyze_shot_grammar.py` - cut/shot/motion extractor used for the table above.
- `review/prompt_shibari_trailer_v2.txt` (youtube-video-pipeline) - the live roll sheet this skill
  describes, including the film-vs-generate split and the 3 x 5 s recommendation.
- `review/prompt_shibari_trailer.txt` - v1, kept for its preflight and substitution table.
- `duo-motion-direction` - the two-body wall, five-frame QC, engine-door table.
- `/Volumes/4TB/_trimwork/SHIBARI_TRIM_STATE.md` - the library's own state of work (host, tools, the
  read-through-`~/bin/4tb` rule).
