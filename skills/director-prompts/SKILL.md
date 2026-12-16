---
name: director-prompts
description: Use when writing a shot-ready prompt for an AI video model.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ai-video, prompting, cinematography, camera-movement, camera-angles, emotion-direction, story-structure]
    related_skills: [ai-video-production, duo-motion-direction, video-understanding]
---

# Director prompts

## When to use

- Turning a scene idea into a prompt for an AI video model (Seedance, Veo, Kling, Sora, Runway).
- A generation came back with the right subject and the wrong *shot*: flat framing, a camera that
  drifts, an actor who performs the emotion instead of feeling it.
- Choosing the words for camera movement, camera angle or a performance beat.
- Structuring a story into shots before spending a generation (see `references/story-structure.md`).

## The four vocabularies

A director's prompt is four separate decisions per shot, and the model needs each one in its own
vocabulary. Mixing them is why a prompt reads well and renders wrong.

| Decision | Vocabulary | Reference |
|---|---|---|
| Where the camera stands | angle, height, lens, distance, blocking | `references/camera-angles.md` |
| How the camera travels | static, pan, tilt, dolly, truck, crane, handheld, orbit, whip, push | `references/camera-movement.md` |
| What the actor is doing inside | emotion as behaviour, micro-timing, subtext, gaze | `references/emotion-performance.md` |
| Why the shot exists | beat, turn, setup/payoff, shot order, coverage | `references/story-structure.md` |

## The composition rule

One locked global look for the whole project, then per shot: angle + movement + performance + duration.
The look never changes; the other four change per shot. Write it as blocks so the model can bind
each decision to a slot:

```
[GLOBAL LOOK — LOCKED]      camera, lens, stock, grade. Identical in every generation.
[CAST — IDENTICAL]          wardrobe and body, plus that person's identity constraints.
[LOCATION]                  the set, and what is alive in it (extras, curtain, dust, lamp).
SHOT 1 (0:00-0:02.5) — MEDIUM TWO-SHOT, STATIC
                            action with micro-timing, then the camera line, then dialogue.
SHOT 2 (...) — SIDE PROFILE, SLOW PUSH IN
[SOUND]                     ambience, music on/off, dialogue sync, silence requirements.
```

Rules that survive contact with the models:

- **One camera move per shot.** Two moves in one shot and the model picks one at random; if a move
  must change, it is a cut, so write it as the next shot.
- **Name the angle before the action.** The header places the camera; the sentence then describes
  what happens in front of it.
- **Movement needs a motivation and a speed.** "Slow push in, ending just past his shoulder" beats
  "cinematic camera movement".
- **Emotion is behaviour, never a label.** "He swallows before answering" plays; "he looks sad"
  renders a stock face (see `references/emotion-performance.md`).
- **Durations must sum to the generation length**, and micro-timing inside an action controls whether
  a beat lands ("holds a half-second too long") or drags.
- **Sound is promptable** when the model generates native audio, including "music off" and
  "no dialogue" — say the latter explicitly whenever a generated voice would misrepresent a real
  person.
- **Tags bind pixels to prose.** Attach reference images and cite them by name (Higgsfield `@
Elements`, or `[Image1]`) so cast and set come from the files, not the adjectives.

## What the sources actually pin down

Each reference is built from the source itself, not from film-school memory. The load-bearing findings:

- **Movement is a five-field spec, not a verb.** All 46 moves in the library ship the same fields:
  `Camera` (the move's name), `Movement` (what it physically does), `Speed`, `Framing` (what must stay
  stable), `End` (where it lands). The `Framing` clause is what separates near-synonyms and it is the
  part people drop: pan vs truck is `keep the horizon level while new space enters from the right`
  vs `keep the lens facing the same direction while the scene slides across frame`; pedestal vs tilt
  is `keep the lens level and pointed in the same direction`; zoom vs dolly is `readable as it becomes
  larger in frame` vs `while distance closes`. Speeds are also enumerated per family (`match the
  subject's pace`, `fast snap with brief motion blur during the rotation`, `very fast and punchy`).
- **Angles get measured, not chosen.** In the blocking tool, shot size and camera height are derived
  from the lens and the distance (FOV to focal length via `12/tan(fov/2)`, subject size via
  `1.8/(2·d·tan(fov/2))` against a 1.3 m reference), which is why chip names lie: the `Low Angle`
  chip emits `MEDIUM-WIDE SHOT · FRONT · GROUND LEVEL · 24MM`, and `overhead` fires from just 2.5 m
  and prints `a directly overhead bird's-eye view` — the easiest way to get a top-down shot nobody
  blocked. It has no roll, no aspect control (16:9 hard-coded) and no eyeline or headroom field, so
  those have to be written by hand into the prompt.
- **Performance has no adjectives in it.** Across all 25 performance directions there are zero
  emotion words and zero setting, camera or wardrobe nouns: the direction is behaviour plus
  micro-timing only, with an involuntary layer (breath, blink, swallow) in 18 of 25, a residue or
  after-effect clause in 14, and an explicit negation in 6. Intensity is verb class and restraint,
  not sentence length. Every study clip is 1280x720 at 24 fps, exactly 7.072 s, locked-off camera and
  no cuts, which is the measured basis for the rule that a strong camera move eats a subtle
  performance.
- **Story is a spine plus a reaction.** The one-line spine (WHO / WANTS / BLOCKED BY / DOES / CHANGES)
  comes before any prompt; coverage that carries a beat is establishing or wide, medium, close, insert
  and reaction, and the reaction shot is what makes an emotional beat land rather than be described.
  AI video reads as a montage when shots are chosen for their own beauty, nothing is set up that pays
  off, no one reacts, and the space between shots cannot be mapped — `references/story-structure.md`
  has the diagnosis-to-fix table and a 15-item pre-generation checklist.

## Workflow

1. Story first: what changes between the first frame and the last. Break it into beats
   (`references/story-structure.md`), then beats into shots.
2. Per shot, pick the angle that carries the beat, the movement that carries the energy, and the
   performance that carries the subtext. Write the four vocabularies into one header + one action.
3. Lock the look block and never touch it again in that project.
4. Render and check the prompt mechanically (character count, block presence, duration sum, weasel
   words) before spending a generation — `scripts/seedance_prompt.py` in the youtube-video-pipeline
   project does this for the locked-block anatomy.
5. Generate, judge the acting, refine, re-roll. Mine the best takes from three rolls rather than
   blessing the first good one.

## Verification

- Every shot header names an angle AND a movement (or an explicit `STATIC`).
- No shot contains two camera moves.
- Shot durations sum to the generation duration.
- Every named cast member appears in a shot body.
- Zero weasel words: "cinematic", "hyper-realistic", "8k", "masterpiece", "epic".
- The look block is byte-identical across every generation in the project.

## References

Large by design (78 KB / 46 KB / 43 KB / 26 KB): read the section you need, not the file.

- `references/camera-movement.md` — all 46 moves in the library's own words with the five-field
  grammar, the complete speed vocabulary, the shoot-from table, the failure modes (which near-synonyms
  the model confuses and why), and the movement library's own prompt-builder template.
- `references/camera-angles.md` — the shot-blocking tool's full vocabulary read off the live app and
  its shipped bundle: shot chips, measured shot sizes, camera height bands, facing labels, the lens
  slider and its focal ladder, both auto-written prompt templates character for character, the
  framing maths, and the 12 things the tool cannot express.
- `references/emotion-performance.md` — all 25 performance directions captured verbatim, how they are
  constructed (behaviour, involuntary layer, residue, negation; no adjectives), the 25-row
  emotion-to-cliché table, and how to transplant a direction into your own scene without inheriting
  the original setting.
- `references/story-structure.md` — the story spine, beats to shots with a worked 7-shot 30-second
  example, load-bearing vs decorative coverage, the continuity rules (axis of action, eyeline,
  looking space, screen direction, one light direction, prop drift), the montage fix list, and the
  pre-generation checklist. 27 cited sources; craft consensus is separated from single-author
  scaffolds and vendor marketing.

Prompt-side imperfection — the uncanny valley doctrine, one section per tell with Mechanism, Fix and
Verify — lives in the `ai-video-production` skill at `references/uncanny-valley.md` (continuity block,
"do not recast / do not beautify", authored blinks and skin, stage sheets with Initial state / Primary
event / End state / Cut type, diegetic versus non-diegetic sound symbols). Read it before generating,
not after: it is the failure mode of every prompt written only from this skill's vocabularies.

## Provenance — one author, not three authorities

The movement library, the camera-control tool and the performance library are all Dan Kieft's
(`@Dankieft`), the same practitioner whose tutorial the AI-video skills quote, and their outbound
links all carry one Higgsfield affiliate tag. Treat them as **one source with one house style**, not
as three independent references: their vocabularies, templates and blind spots agree because a single
person built them. The vocabulary itself is concrete and verbatim and is worth using; any model
capability, price or credit number on those pages is marketing and needs a second source, and each
reference names what its own site never states.

## Tooling

```sh
python3 scripts/seedance_prompt.py vocab    # list the known camera moves
python3 scripts/seedance_prompt.py check projects/<project>.json
python3 scripts/seedance_prompt.py prompt projects/<project>.json --out review/prompt_<project>.txt
```

(Lives in the youtube-video-pipeline project; the movement vocabulary it validates against is
`research/refs/direction/camera-movement/prompts_raw.json`, extracted from the library and
regenerable from the URL.)
