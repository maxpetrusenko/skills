# QC protocol — five frames per take

Run on every take before it is accepted, cut in, or used as a handoff frame. Judged on stills only:
this machine cannot take video input, and a defect visible at five samples is certainly in the clip.
A clip that passes five samples may still flicker between them — that is the known blind spot.

## 0. Probe first

```
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,nb_frames:format=duration:format_tags=encoder \
  -of default=nw=1 <clip>
```

Expect the requested resolution/aspect and duration. Check `encoder`: `Google` = Veo. Then confirm
the file is not a copy of something else before you read it as evidence:

```
md5 -q <clip>; for f in output/*.mp4 output/tutorial/*.mp4 output/seedance/*/*.mp4; do echo "$(md5 -q "$f") $f"; done | sort
```

## 1. Extract the five frames

Timestamps: `0.5`, `25 %`, `50 %`, `75 %`, `end − 0.3 s`. For an 8 s clip that is 0.5, 2.0, 4.0, 6.0, 7.7.

```
clip=<path>; name=$(basename "${clip%.*}")
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$clip")
for t in 0.5 $(python3 -c "d=$dur;print(f'{d*0.25:.2f} {d*0.5:.2f} {d*0.75:.2f} {d-0.3:.2f}')"); do
  ffmpeg -v error -y -ss "$t" -i "$clip" -frames:v 1 -q:v 2 "review/taxonomy_frames/${name}__t${t}.jpg"
done
```

One-look strip (900 px tall, labelled) and a project sheet:

```
python3 scripts/seedance.py sheet <clip> [<clip> ...] --out review/<name>_qc.png
```

Crops for digit counting — 1080 px wide, at the hand or foot:

```
ffmpeg -v error -y -i review/taxonomy_frames/<frame>.jpg -vf "crop=1080:500:0:<y>" review/taxonomy_frames/_zoom_<frame>.jpg
```

## 2. The checklist

Work top to bottom; the first hard fail ends the take. Record the frame timestamp with every fail.

| # | check | how to read it | pass | hard fail (kill the take) | soft fail (note, keep if nothing else fails) |
|---|---|---|---|---|---|
| 1 | **limb count** | trace each person's outline; count arms and legs leaving each torso | 2 + 2 per person in all 5 frames, outlines never shared | shared outline between two people; an arm entering another torso/sleeve; a leg with no body line supporting it; body count changing between frames | an arm hidden behind a torso where the pose explains it |
| 2 | **finger count** | crop every visible hand at 1080 px wide | 5 separable digits, or a fist/edge-on hand that hides them honestly | mitten, claw, 6+, webbed, a sleeve that ends without a hand, a hand belonging to nobody | digits present but soft/waxy (lite tiers) |
| 3 | **both feet on floor** | look at the contact with the floor and the shadow | flat, grounded, matching the prompt (heel raised only if the action says so) | floating, duplicated, detached, finger-length toes, feet that cut in from nowhere | toes not countable in shadow |
| 4 | **identity vs reference** | frame 1 vs `images[]` reference and vs frames 2–5 | same face structure, hair (bun position!), wardrobe colours, body proportions | hairline/jaw/nose change; trouser or shirt colour flicker; two dancers rendering as the same person; one dancer's face becoming the other's (body swap) | expression change on a still hold |
| 5 | **seam continuity** (scene N+1 only) | frame 1 of N+1 next to `.seedance-state/<N>_last.png` | same pose, same scale, same light patch on the wall/floor, same room landmarks | scale jump, blocking teleport, light patch moved, room landmark moved | small exposure step (fixable in grade) |

Then the two reads that are not anatomy:

| check | pass | fail |
|---|---|---|
| **camera obeyed** | framing scale constant across 5 frames on a "locked" prompt; window/wall/floor lines in the same place | push-in, crop to lower body, head cut off at top of frame, pan |
| **action obeyed** | the described end pose is reached; no lift/spin/roll appeared that was not asked for | model substituted its cliché (bow for lean, embrace for one hand); frozen frames on a prompt that asked for motion |

Living-room merge target (when the scene is Max's room): overlay the generated frame on
`review/me_shots/sheet_Home_Main__Livingroom.jpg` landmarks — slat accent wall, white console with
purple LED, two orange lamps, arched mirror, patterned rug, floating shelves, TV — all in the same
relative places or the room has drifted.

## 3. Decide

- **Accept**: no hard fails in 5 frames. Log `qc: pass` next to the scene in `manifest.json`.
- **Re-roll (same prompt, new seed)**: exactly one soft fail class, and the shot is single-body.
- **Re-prompt**: any hard fail on a single-body shot → fix the specific defect (rule 11 in
  `research/23`), do not reroll the whole shot.
- **Change the shot**: any hard fail in the contact beat of a two-body shot. Twelve of twelve on disk
  say a re-roll will not fix it. Go wider, go silhouette, go overhead, or film it.

## 4. Write it down

Append to `research/26-failure-taxonomy.md` — one row per take: clip, duration, recipe, engine,
frames checked, failure mode from the allowed list (`limb_fusion`, `body_swap`, `face_drift`,
`plastic_skin`, `floating_feet`, `identity_loss`, `clean`, `unknown`), evidence with timestamps.
If a mode is claimed, the frame file must exist in `review/taxonomy_frames/`.
