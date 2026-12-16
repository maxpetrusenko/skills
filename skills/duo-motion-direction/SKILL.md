---
name: duo-motion-direction
description: "Use when directing duo/contact dance shots. Prompt + QC. Prompt grammar, surviving camera genres, last-frame scene handoff, five-frame QC and verified engine doors for two-body AI video (Seedance 2.5 / Veo 3.1) in Max's pipeline."
version: 0.1.0
author: Claude (drafted for Hermes review, 2026-09-18)
license: MIT
metadata:
  hermes:
    tags: [video, ai-video, seedance, veo, dance, contact-improv, prompting, qc, ffmpeg]
    related_skills: [video-editing, seedance-scene-pipeline, anti-slop-prose-check]
---

# Duo motion direction

## What it does

Turns a two-dancer (or dancer + partner) shot request into scenes an AI video engine can actually
render, and rejects the ones it cannot. Concretely: writes the prompt in the grammar that has held
on disk, picks a camera genre from the list that survives, chains scenes by last-frame handoff with
`scripts/seedance.py`, and runs a five-frame QC before any take is accepted or any second dollar
is spent.

Evidence base: 19 generated clips in `output/` classified in `research/26-failure-taxonomy.md`,
frames in `review/taxonomy_frames/`. Every rule below cites those clips. Engine facts are in
`references/engine-doors.md`, the QC checklist in `references/qc-protocol.md`.

## When to use it

- The brief has two people in one frame and at least one of them touches the other.
- A scene list needs to be chained (scene N+1 starts on scene N's last frame).
- A presenter shot needs the YouTube layout: cut Max out of his own photos, seat him at a mic in his
  own room, and fix the bubble geometry before anything is generated.
- A generated take has come back and needs a pass/fail before it is cut in or re-rolled.
- Someone proposes "a better model / a stronger negative prompt will fix the hands". Read
  Pitfalls first.

Not for: code-drawn cards (`ffmpeg drawtext`, no model), real footage restoration
(`scripts/restore-footage.sh`). A single presenter is not a duo problem — it has no two-body wall, so
it IS the achievable class: build the plate (below), then let the engine animate it.

## The wall, stated once

Two bodies in overlapping volume fuse. 12 of 12 two-body clips on disk carry `limb_fusion`, on
three Veo tiers, with and without negative prompts, at full speed and quarter speed. Two faces (or a
face and a shoulder) touching is the specific case: 5 of 5 fused. No engine on this machine has
produced a clean close-contact frame. Direct around it; do not prompt through it.

## Prompt grammar for duo / contact shots

Order matters. Anatomy first, action last, one contact point, camera as the final sentence.

```
[realism line] Ultra-photorealistic documentary footage of real people, not animation. Vertical 9:16.
[bodies]       Two adults: <A: age, hair, skin, top, trousers, bare feet>; <B: same fields, visibly different from A>.
[room]         <one room, one light source, one floor> — reuse the exact wording across every scene.
[separation]   They stand <N> metres apart. Silhouettes never overlap. Faces at least a head-width apart.
[contact]      Exactly one contact: <A's open right hand> flat on <B's left forearm>, outside the sleeve.
               A's other arm and both of B's arms hang free and clear of both torsos.
[action]       One slow <verb> over the whole shot, no acceleration, no lift, no spin, no travel.
[end pose]     The shot ends with <pose described as a still>.
[counts]       Exactly two people: two heads, four arms, four legs, ten fingers each, both feet flat on the floor.
[camera]       <one genre suffix from projects/scene_presets.json, verbatim>
[negatives]    No text, no watermark, no logo. (send the engine's negative field too; do not expect it to help)
```

Rules that are load-bearing (clip evidence in `research/26-failure-taxonomy.md` §Empirical rules):

- One contact point, one limb in it, three limbs free (`t2`, `t5`, plate 2 vs plate 3). Never
  "embrace", "wrap", "rests her head", "supports across the back".
- Faces a head-width apart, always (`ci_veo_01`, `t1`, `t2`, `t4`, `t6`).
- Write the end pose as a still. The model swaps the verb for its nearest cliché (`t2` lean → bow,
  `t4` side-by-side → forehead-to-forehead), but it tends to land the described end pose.
- Slow does not help (`t6`), the negative list does not help (`t1`). Spend the words on separation
  and counts instead.
- Two dancers must be described as visibly different people or the engine renders one person twice
  (`t2`).

## Camera genres that survive

From `projects/scene_presets.json`; one genre per scene, never the same genre back to back.

| genre | status on disk | use it for |
|---|---|---|
| `locked_wide` (24 mm, hip height, static) | room/light/wardrobe held in every take (`t2`, `t3`, `ci_b_*`) | the default for any shot with two bodies; put the pair ≥4 m back so outlines never touch |
| `silhouette_backlit` (35 mm, window behind) | two people readable as two for most of the take (`ci_b_lite`), lower bodies still merge | a hold-under-a-card shot or a 2-s beat, never the hero |
| `overhead_dance_floor` (feet + shadow, no faces) | untested on disk; `ci_d` shows the risk (digits centre-frame) | contact beats where faces must not touch; QC toes hard |
| `detail_insert` (hands, 50 mm, locked) | `ci_d`: 5 countable digits, frozen for 4 s | cutaway between takes, 1–2 s max |
| `mirror_medium`, `low_angle_hero`, `handheld_wide`, `dolly_out` | single-body only (`t3`, `ci_c` prove the single body holds) | solo scenes in a duo edit — alternate width/height across cuts |

Genres that do not survive with two bodies: anything closer than a full-body wide, any three-quarter
angle that lets one torso pass in front of the other (`t5`, `t6`), any dip/lift/roll (`ci_a_*`,
`ci_veo_01`).

## Movement vocabulary (contact improvisation)

Evidence: 6 real CI videos (155 MB) in `research/ci/videos/`, 1 fps frames in `research/ci/frames/`,
10-frame labelled strips in `research/ci/strips/`, vocabulary in `research/ci/ci-motion-vocabulary.md`
(26 numbered phrases plus a
corrected piggyback row added by Hermes, each cited `slug @ m:ss`, the hard list, and the five test shots).

What the real footage says, in four rules that contradict the obvious instinct:

1. **Long takes, few cuts.** Real CI video holds 20–60 s of unbroken duet; cuts land between phrases,
   never on the lift or the held peak. So a generated scene is a *phrase*, and the edit is
   phrase → phrase, not beat → beat.
2. **The locked wide is the presentation camera, not only the QC camera.** Real jams are shot
   static and full-body, which is exactly the framing that survives two bodies here.
3. **Cut away from the failure.** Where a real video cuts on the landing (`hassmann @ 1:19–1:22`),
   the generated scene should end there too: write the end pose as the instant of contact with the
   floor and let the next scene start from that frame.
4. **Rank the shots before spending.** Hardest first: shoulder lift with trailing legs, face-up arch
   over a posted back, table-top roll / surfing, interlocked wrist grip in counterbalance, spiral
   around a back. Easiest: back-to-back standing, palm point, grazing entry, small dance.

Test order for the first paid rung (from the five test shots, cheapest diagnostic first):
counterbalance sink-and-rise locked wide → back-to-back rolling point with 180° rotation →
curled shoulder carry with three walking steps and slide-off. The first one is the diagnostic: if
four hands in a 200 px region survive, the grip is real; if not, everything above it is hopeless.

Do not start with the shoulder lift or surfing. They are the two worst rows of the hard list and
they burn attempts.

## Presenter plate (single body, no wall)

One person in frame has no fusion wall, so this is where the pipeline actually ships. Full procedure
in `references/character-sheet-pipeline.md`; the short version:

1. Cut him out offline with Apple Vision (`tools/cutout.swift`, no key, no download) — person mask plus
   a face-anchored head crop.
2. Build the character sheet from those cut-outs, with a checkerboard behind them so the alpha is
   visibly real.
3. Composite the plate on a REAL frame of his room (his own locked-off `IMG_2638.MOV`), grade him into
   the room's lamp light, add the rim and the cast shadow.
4. State in the artifact that a composited plate is a COMPOSITION MOCK, not a photoreal frame. The
   plate fixes geometry, scale, headroom and the empty upper-right quadrant; the engine does the
   photoreal pass with the cut-outs and the room frame as references.

## Scene handoff (last frame → next first frame)

`scripts/seedance.py` already does the plumbing. The direction rules on top of it:

1. Scenes are 5–15 s. Never generate the long form; edit proven scenes together.
2. End each scene mid-gesture, described as a still in `[end pose]`. Start the next scene's prompt
   with "Continue the same take: same room, same clothes, same light" and the same `[bodies]` block
   verbatim.
3. The runner grabs the last frame 0.12 s before the end (`grab_frame`, `-sseof -0.12`) into
   `.seedance-state/<scene>_last.png`, then passes it as `image` (Replicate, base64 data URL),
   `image_url` (fal / Higgsfield, via the cloudflared `serve` URL) or `role: first_frame`
   (BytePlus, which also returns `last_frame_url` when `return_last_frame: true`).
4. Reference images (`images: [...]`) are the identity anchor and go on every scene; the handoff frame
   is the continuity anchor and goes on scenes 2..N only.
5. Before the handoff frame is reused, run the QC on it alone: if the last frame is already fused or
   drifted, the next scene inherits it.
6. `plan` previews are not the run: the dry run only reports a real `handoff_from` when that scene's
   output already exists on disk. Otherwise it prints `handoff_planned` plus a note naming the scene
   it will chain from at run time. Read those two fields, not `handoff_from: null`, or you will think
   the chain is broken when it is only unrendered.

```
python3 scripts/seedance.py doctor                                   # which doors have keys
python3 scripts/seedance.py plan projects/<project>.json             # dry run: request bodies + handoff chain
python3 scripts/seedance.py run  projects/<project>.json --provider replicate [--only s1_id]
python3 scripts/seedance.py frame output/seedance/<project>/s1.mp4 --which last
python3 scripts/seedance.py sheet output/seedance/<project>/*.mp4 --out review/<project>_qc.png
python3 scripts/seedance.py serve output/seedance/<project>          # public URL for local handoff frames
```

Outputs land in `output/seedance/<project>/`, manifest in `manifest.json`, every call in
`output/logs/seedance_calls.jsonl`.

## QC protocol (per take, before accept or re-roll)

Five frames — 0.5 s, 25 %, 50 %, 75 %, end − 0.3 s — checked in this order; any hard fail kills the
take. Full commands in `references/qc-protocol.md`.

| check | pass | hard fail |
|---|---|---|
| limb count | 2 arms + 2 legs per person, every frame | shared outline, arm through torso, airborne leg with no body line |
| finger count | 5 per visible hand, separable | claw, mitten, 6+, hand ending inside a sleeve |
| both feet on floor | flat and grounded where the prompt planted them | floating, duplicated, finger-length toes |
| identity vs reference | same face, hair, wardrobe as `images[]` and as frame 1 | bun/hairline/jaw change, trouser colour flicker, two dancers becoming one person |
| seam continuity | frame 1 of scene N+1 matches last frame of scene N in pose, scale, light patch | scale jump, light patch moves, blocking teleports |

Also read the room: on a "locked" camera the framing may still push in (`t4`) or crop to a lower body
(`ci_c`). Compare the window/wall/floor lines across the five frames. For the living-room merge
target, QC is objective: slat wall, white console with purple LED, two orange lamps, arched mirror,
patterned rug, floating shelves must sit in the same relative places as `review/me_shots/sheet_Home_Main__Livingroom.jpg`.

## Engine table (verified prices, per output second)

Provenance and endpoint shapes in `references/engine-doors.md`. Read that file before quoting a number.

| door | model | 480p | 720p | 1080p | status here |
|---|---|---|---|---|---|
| Replicate `bytedance/seedance-2.5` | Seedance 2.5 | $0.1028 | $0.2312 | — | key missing; default provider; cheapest 480p, no minimum |
| fal `bytedance/seedance-2.5/*` | Seedance 2.5 | $0.2205 | $0.4730 | $1.164 | key missing; first-party price |
| BytePlus ModelArk `dreamina-seedance-2-5-260628` | Seedance 2.5 | ~$0.103 | ~$0.231 | ~$0.569 | key missing; **US/CA/UK/AU/NZ excluded** |
| Higgsfield API | **Seedance 2.5 (live, verified 2026-09-19)** | 15 cr /5s | 35 cr /5s | 120 cr /10s high-bitrate | browser-OAuth CLI `hf`; API launch pricing $0.144/s (30% off $0.2057/s); docs page lists 480p/720p only — CLI schema wins |
| Gemini API `veo-3.1-fast-generate-preview` | Veo 3.1 Fast | — | $0.10 | $0.12 | all clips on disk; 8 s cap; 429 on >5 concurrent |
| Gemini API `veo-3.1-lite-generate-preview` | Veo 3.1 Lite | — | $0.05 | $0.08 | rejects `negativePrompt`; preview tier only |
| Gemini API `veo-3.1-generate-preview` | Veo 3.1 Standard | — | $0.40 | $0.40 | 3.3x Fast, no anatomical gain (`ci_a_standard`, `ci_b_standard`) |

Spend ladder for a wall test: Replicate 480p 10 s = $1.03 → 720p 10 s = $2.31 → second engine only if
the two disagree. Decision rule written before spending: *moves the wall* = no fusion in the contact
beat, two distinct faces, readable hands, non-plastic skin, across all five frames.

## Pitfalls

- **The wall.** Two bodies touching fuse on every tier and recipe tried (12/12). Do not sell a
  close-contact hero shot as achievable; direct it wide, silhouette, overhead, or film it for real.
- **Plastic skin.** `lite` renders glossy poreless skin (`lite_contact_recipe`, `lite_single`) and the
  community names it as MiniMax's tell. Preview composition on cheap tiers; judge skin only at the
  delivery tier, and write "pores, slight redness, unpolished exposure" into `[bodies]`.
- **Provider output retention.** Higgsfield documents 7-day retention; Replicate/fal retention is not
  verified here — treat every output URL as expiring today. `seedance.py run` downloads immediately;
  never hold a URL in a manifest as the only copy.
- **Higgsfield API correction — UPDATED 2026-09-19: Seedance 2.5 IS on the API now.** The API launched
  publicly and the CLI's live schema (`hf model get seedance_2_5`) exposes `seedance_2_5` with modes
  `t2v | omni_reference | video_edit | video_extension`, `resolution 480p|720p|1080p`,
  `bitrate_mode standard|high`, up to **30 image references and 50 video references**, 5s–30s duration.
  Advertised rate on `open.higgsfield.ai/pricing`: **30% off, $0.144/s (list $0.2057/s)** — the $0.144/s
  line in `research/21a` and `research/17` is therefore CORRECT as an API rate, and the stale claim that
  "their 2.5 is web/MCP only" should not be repeated. CLI credit quotes measured 2026-09-18: 15 credits
  (5s 480p), 35 (5s 720p), 70 (10s 720p 9:16), 120 (10s 1080p, high bitrate). Docs at
  `docs.higgsfield.ai` still list only 480p/720p for 2.5 — live CLI schema wins over the docs page.
- **Do not install a CLI from npm, but DO use the official release binary.** `@higgsfield/cli` is still
  an unverified postinstall package that inherits the whole env. The official CLI is `higgsfield-ai/cli`
  (MIT), shipped as a platform release artifact named `hf` — download it project-local, verify against
  the release `checksums.txt`, never `npm i -g` and never a global install (a bare `hf` also collides
  with the Hugging Face CLI). Auth is browser OAuth (`hf auth login`), so no API key lands in `.env`.
  The API-side balance is separate from any website plan, the minimum top-up is $5, and the cheapest
  Seedance job (15 credits) is more than a fresh account's 10 registration credits.
- **Placeholder files.** `output/seedance/tiktok-dance-invite/_DRYRUN_FIXTURE_s1_invite_setup.mp4` is a byte
  copy of `t2_contact_anchored_fast.mp4` (same md5, `encoder=Google`), left there on purpose by Hermes on
  2026-09-18 to exercise the handoff chain without spending. It is not an engine output. Check `md5` and the
  `encoder` tag before citing any clip as evidence of an engine; anything under `output/seedance/*/` whose
  name does not start with `_DRYRUN_FIXTURE_` came from a real call.
- **Negative prompts and slow motion are not levers for contact.** `t1` (longest negative list) and
  `t6` (quarter speed) failed the same way as the control.
- **Bodyless inserts move digits to centre frame.** `ci_d` toes at t=2.5 read as fingers. An insert is a
  digit test, not a safe shot.

## References

- `references/engine-doors.md` — provider table: endpoint shapes, auth headers, verified prices with
  provenance, region rules, retention.
- `../media/ai-video-production/references/uncanny-valley.md` — the prompt-side imperfection doctrine
  (continuity block, "do not recast / do not beautify", authored blinks, lens block, diegetic vs
  non-diegetic sound symbols): write these blocks into a duo prompt for the single-body beats and the
  plastic-skin fix, while the two-body wall stays governed by `references/qc-protocol.md` here.
- The `director-prompts` skill — the shot vocabulary this skill assumes throughout: 46 camera moves
  with the five-field grammar, camera angles and framing from a 3D blocking tool, 25 verbatim
  performance directions, and story-to-shot structure. Read it before writing a shot header.
- `references/qc-protocol.md` — the five-frame checklist with the ffmpeg/ffprobe commands and the
  hard-fail definitions.
- `references/character-sheet-pipeline.md` — cut-outs, character sheet, presenter plate, the 12 s
  scene from images, and the review defects that actually come back.
- `references/one-shot-30s-anatomy.md` — the locked-block prompt anatomy for a single 30 s
  multi-shot generation (Seedance 2.5 on Higgsfield), the run-sheet settings that go with it, and
  `scripts/seedance_prompt.py` which renders and checks it.
- `research/26-failure-taxonomy.md` — per-clip table and the 14 empirical rules this skill is built on.
- `review/taxonomy_frames/` — the extracted frames; `_strips/<clip>.jpg` for a one-look read per clip.
- `projects/scene_presets.json` — the eight camera genres and four edit rules.
- `scripts/seedance.py` — runner (`doctor | plan | run | frame | serve | sheet`).
