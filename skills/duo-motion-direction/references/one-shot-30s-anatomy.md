# One-shot 30 s prompt anatomy (Seedance 2.5 on Higgsfield)

Source, verbatim, read off the model's own prompt in a tutorial frame: `research/27-seedance25-higgsfield-playbook.md`
and `research/refs/rourke/frames/f_0109.png`. A 15-shot 30 s prompt came in at 4,975 characters.

Use this when a single generation has to carry several shots. When shots are separate 10 s renders
tied by a last-frame handoff, use the handoff section of SKILL.md instead.

## The block order (do not reorder)

```
[GLOBAL LOOK — LOCKED, APPLIES TO EVERY SHOT]
<one camera + grade sentence, identical in every generation of the project>

[CAST — IDENTICAL IN EVERY SHOT]
NAME: <wardrobe and body, plus the identity constraints from the person's own sheet>

[LOCATION]
<the set, its props, where the bodies sit in it, and what is alive in it>

SHOT 1 (0:00-0:02.5) — MEDIUM TWO-SHOT
<physical action in present tense, with micro-timing, and the camera line>
NAME: "<dialogue for this shot only>"

SHOT 2 (0:02.5-0:07) — SIDE PROFILE, RACK FOCUS HELD
...

[SOUND]
<ambience bed, whether music is on, dialogue sync, and any silence requirement>
```

## Why each block earns its place

- **Global look first, unchanged.** The grade, camera, lens, T-stop, grain and black level decide
  whether the cuts look like one crew shot them. Re-typing it per shot is how a project ends up
  looking like three different films.
- **Cast as wardrobe and body, not adjectives.** One line per person, identical in every shot. Add
  the constraints from that person's own identity sheet, worded as prohibitions ("never a full
  beard", "do not widen the face"): an invented descriptor drifts the likeness, and a wrong
  descriptor is worse than none.
- **Location plus what is alive in it.** Name the extras, the curtain, the lamp, the dust. A set with
  no described motion renders as a ghost town, and a dead background reads as AI even when the
  subject is clean.
- **Shots with explicit timecodes and a CAPS shot-type header.** The header tells the model where the
  camera is before the action starts; the timecode fixes how long a beat can breathe. Add micro-timing
  inside the action ("laughs obnoxiously for half a second") or the model stretches the beat to two
  seconds and the pacing dies.
- **Sound last.** Audio is native, so ambience and music-off are promptable. Say "no dialogue"
  explicitly whenever any generated voice would be a lie about a real person's voice.
- **Tag the references in the prompt.** Attach the files as elements and mention them by name
  (Higgsfield's `@ Elements`, or `[Image1]` style tags) so the cast and the set bind to the pixels
  rather than to the prose.

## Run-sheet settings that go with the prompt

Read off the composer in the same session (frame `f_0127.png`): Model `Seedance 2.5`, duration `30s`,
aspect `9:16` for a vertical reel (`16:9` for a film cut), quality `720p` (their ceiling), `Bitrate`
`High`, audio `On`, and an `Unlimited mode` toggle that only matters with the unlimited plan active.

## Generating and checking it

```sh
python3 scripts/seedance_prompt.py vocab   # 46 known camera moves, from the movement library
python3 scripts/seedance_prompt.py prompt projects/<project>.json --out review/prompt_<project>.txt
python3 scripts/seedance_prompt.py check  projects/<project>.json
```

A shot may declare `angle`, `movement` and `performance` instead of one hand-written `header`; the
script then composes the header from them. The movement vocabulary (46 moves, each with the site's
own Camera / Movement / Speed / Framing / End fields) lives at
`research/refs/direction/camera-movement/prompts_raw.json` in the youtube-video-pipeline project, and
the checks enforce the two rules that break shots: **every shot names an angle and exactly one known
camera move**, and **no shot carries two moves** (two moves in one shot and the model picks one at
random — if the move changes, it is a cut, so write the next shot).

The project JSON carries `global_look`, `cast`, `location`, `shots[]` (duration, header, body,
dialogue) and `sound`; the script renders the anatomy, prints the run sheet with the reference paths
in attach order, and fails on: over the 5,000-character working cap, shot durations that do not sum
 to the project duration, a missing block, weasel words ("hyper-realistic", "8k", "masterpiece"), or
a cast name that is never used in the body. Fix the failures before spending a generation.

## Finish the roll, do not bless it

Run it, judge the acting, refine the prompt, run it again; once it is good, roll three times and mine
the best parts of each into the edit. Top and tail the dead second of silence at the head, then add
subtle grade and grain to kill the "straight out of the model" polish.
