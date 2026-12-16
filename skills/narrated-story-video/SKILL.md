---
name: narrated-story-video
description: "Use when a post, promo or explainer should be a short first-person story told in Max's cloned voice over illustrated stills: true events, short lines, a wait and a turn. Called by post-video-director."
version: 0.2.0
author: rebuilt for Max, 2026-11-04
license: private
metadata:
  hermes:
    tags: [video, narration, story, voice-clone, hyperframes]
    related_skills: [post-video-director, image-vision-verification, unslop]
---

# Narrated story video

Rebuilt from an outline. The original is Grok Bot's "Illustrated narrated promo video" (`sand-workflow:illustrated-narrated-promo-video`) and its full text stays in Grok Bot's library. Only its step list survived outside it, so the steps below come from that list, from `what_is_ci_B_story.mp4`, its `script.json`, and `assemble.py`.

Two tools are replaced: Grok Bot's GenerateImage becomes a local image route, and GenerateVideo becomes HyperFrames camera moves on stills. Cartesia becomes Max's clone on the mini.

## What the reference does

`what_is_ci_B_story.mp4`: 1080x1920, 63 s, 11 narration lines.

- Lines run 4 to 7 s, with about 0.8 s of air between them.
- The shape is a place, a lack, a far-off discovery, a wait, a decision, a room, the plain facts, a quiet end. "Miami." is the whole first sentence.
- About 2 stills per line, one character with fixed clothes, a continuous slow move on each.
- Captions sit in the lower third, thin and pale, with the key phrase in gold.
- Voice sits on music, mixed to -14 LUFS.

Take the rhythm from it, not the look. Each new story gets its own world from the catalog.

## Steps

1. **Script first.** Max approves scripts. Put the full text at the top of the brief and mark it as waiting for him. Render anyway only if he asked to see it.
2. **Stills** per scene in one world.
3. **Camera moves** in HyperFrames, one per still, continuous across a scene.
4. **Voice** line by line through the gate.
5. **Timing** from the real word times, never from estimates.
6. **Mix** and render.
7. **Check** frames, hands, words. Then the reviewer.

## Writing the script

A stranger should want the end. That comes from order and from what's held back, never from adjectives.

- Open on the strangest true fact, in under 2 seconds.
- Then step back: a day, a place, one physical detail.
- Hold one thing back for the last line. If the listener could guess the ending from the first line, reorder.
- Short lines. Fragments are fine. One number per line.
- Soft target: 30 to 45 s, about 90 to 110 words at the calm preset. Longer is fine if the turn needs it. No hard length gate. Count, then time the render.

Hard limits:

- Every line needs a source: a thread, a log line, a file. The brief carries a source table with one row per line.
- Real events and real numbers only. Drama comes from pacing and word choice. No invented feelings, people, results, or weather.
- If a detail is close but not exact, use the less exciting true version and say so in the table.
- Plain, nothing to sell, no call to action, no "here's how", no "the hard part". The method is implied.
- No clients, job platforms or private names. Run unslop on the script.

## Voice

`POST http://127.0.0.1:8881/v1/audio/speech`, one render at a time. Max's trained model, `models/model_max_ft.safetensors` (the ".74" voice).

| Preset | Body |
|---|---|
| calm | `{"input":…,"ref":"C1_script1_s1","speed":0.9,"cfg":2.5,"nfe":64,"gate":true}` |
| energetic | same with `"ref":"E1_energetic","speed":1.0` |
| natural | same as calm with `"natural":true,"fillers":0`. The current server ignores `natural`, so check before relying on it. |

The route has **no style tags**. Line-level control means choosing `ref` and `speed` per render. Default to calm for a whole story: mixing refs changes the room and the delivery between lines. Energetic had 7 script words wrong in 129 against calm's 4.

- Render a scene's lines as one input. More context gives falling endings, and very short inputs like "It hit this." come out clipped.
- The gate is a Whisper round trip plus a rising-ending check, up to 3 seeds. Log `heard`, missing and extra per line, and keep any failure in the brief.
- `word_errors` counts a replaced word on both sides, so "DM us" heard as "DMS" scores 3. Report script words not heard, not the raw sum.
- Word times: `POST http://127.0.0.1:8883/words` with wav bytes returns `{"words":[[word,start,end],…]}`.

## Stills

- Prompts name no people and no hands unless the story needs them. The original workflow's check stands: if hands appear, count 5 fingers on each.
- Never ask the model for text. Captions, labels and numbers are set by the browser.
- Same seed family, same style sentence, one subject per still.
- Don't start an image model on the mini without checking RAM. FLUX fp8 (17 GB) took the 16 GB mini offline on 2026-11-04.

## Camera and transitions

HyperFrames at 1080x1920, 30 fps. Project and all temp on `/Volumes/4TB`: set `TMPDIR` and `HYPERFRAMES_EXTRACT_CACHE_DIR` there, `--workers 1`.

- Generate stills larger than the frame, so a push never shows an edge.
- One move per still: slow push 4 to 7 percent, a lateral drift, or a parallax split of two layers. Vary by scene. No random Ken Burns.
- Cut on the word. Use `cut-the-curve`, `match-cut` or `ink-bleed-reveal` when the move earns it. A crossfade is the fallback, not the default.
- `camera-shake` only for a physical hit, and `grain-overlay` at low strength to keep flat stills from looking digital.

## Captions

- Inside the central 1080x1350 box, so a 4:5 feed crop keeps them.
- 3 to 7 words at a time, at least 56 px, placed by word times. Key phrase in the world's accent colour.
- Must read on a phone with the sound off. The story has to work muted.

## Sound

Follow `assemble.py`: render each line, place it at its start time, gain the voice bus to target, add the bed, limit, check.

- Target -14 LUFS integrated, true peak under -1 dBFS. `alimiter=limit=0.89:level=false` if over.
- Bed sits about 18 dB under the voice and dips under speech.

**Music must be licensed for reuse, and the credit is recorded in the brief.** A CC BY credit goes in the post or in a reply. Night City did this: Retrowave by raspberrymusic, CC BY 4.0, credited in the reply. `music.wav` from the Bali video has no known licence, so it must not go in anything meant for posting unless its source is found. Options: a track with a clear licence, a bed generated by our own code (record that in the brief), or no music.

## Check

1. Frames: `review_frames.py` from post-video-director. Reviewer is a `claude -p` subscription run. Max 2 re-render rounds, then no media.
2. Hands: 5 fingers, or none in frame.
3. Whisper the final mix, not only the stems, and report word errors and which lines. Names like FileMaker come out as "file maker", which the gate accepts as spacing. Anything else is an error.
4. Nobody has heard it until a person has. Say so in the report.
