---
name: natural-voice
description: Make synthetic narration sound like a person talking through their own work. Speech rewrite, semantic pauses, per-segment pacing, F5 (Max's voice) and Kokoro adapters, light post chain, eval checklist, mini run recipe. Use for "natural voice", "more natural narration", "voice only round", "narrate this video", any TTS script for Max.
---

# natural-voice

Naturalness is prosody: timing, pitch, emphasis, pauses. Fix it in this order: (1) the text, (2) pauses, (3) pace per segment, (4) delivery clip, (5) light post. One segments file drives every engine. All numbers below are starting points. Tune them by listening; only Max's ears decide.

Related, not replaced: `media-use` (generic voiceover, HeyGen or `hyperframes tts`), `earshot` (reply memos), `unslop` (run it on the script text first), `hyperframes` (video render). This skill owns the speech rules, Max's voice and Kokoro here.

## 1. Speaker profile first

`speaker_profile.json` (next to this file) holds numbers from Max's real recordings: words per minute, pause histogram, pitch, fillers per minute. Read it before writing and use it over the generic numbers below. Current sample is about 24 s of free talk and memo plus 35 s of read script, so treat it as rough (under 60 s). Rebuild when there is more audio:
`scripts/build_profile.py speaker_profile.json NAME=clip.wav:natural ... NAME=clip.wav:read` (needs clip.txt beside each wav; pitch only where librosa exists, on the mini use `~/llm-tools/f5env/bin/python`). Prefer free-talk and memo clips; read-script clips only as a contrast.

Measured now: natural 150 to 198 wpm (overall 173), read 131 to 206 (149). Pauses: median 0.21 s, p90 0.46 s, none over 0.5 s in the natural clips. Pitch median 93 to 107 Hz. About 2.5 fillers or repeats per minute. His transitions in the sample: "So", "Maybe", "right now", "I'm going to ...".

## 2. Rewrite for speech (prompt)

Rewrite the script as someone talking through their own work. Keep every fact, step and reason. Add nothing. Rules:
- Contractions ("I'm", "that's", "doesn't"). Short thought groups, 2 to 5 sentences. Vary sentence length; fragments are fine ("Down to Manage.").
- Transitions that match a real event: "Okay, so", "now", "then", "to check the result". Reflection or discovery wording only where the screen actually shows something.
- Numbers and symbols said as spoken ("one to five", "the third item").
- Narrate action, place, reason for every click when the video's job is to teach it. A reason can be a short clause after the action.
- No hype, no corporate words, no filler for its own sake. Disfluency budget: 1 to 2 audible per minute, at most 5 per piece. Write them as real words ("uh", a repeated word). Never misspell to force one.
- Run `unslop` on the result.

## 3. Pauses (ms, starting points)

| Boundary | Guide | For Max (profile says p90 = 460 ms) |
|---|---|---|
| between small phrases | 120 | 120 to 200 |
| clause | 250 | 250 |
| sentence | 450 | 450 |
| before a key conclusion | 700 | 700 |
| topic or step change | 1000 | 800 to 1000 |
| thinking or inspecting the screen | 1500 | 1000 to 1500 (his sample has none; listen) |

A pause is silence you insert between segments, after trimming the silence already inside each clip.

## 4. Pace per segment

| Segment | wpm guide | `relative_speed` |
|---|---|---|
| intro | 150 to 170 | 1.0 |
| routine step | 155 to 185 | 0.95 to 1.0 |
| complex detail | 120 to 145 | 0.95 |
| discovery, verify | 120 to 150 | 0.8 to 0.9 |
| conclusion | 110 to 140 | 0.78 to 0.82 |

Calibrate against the engine first: F5 at speed 0.9 measured about 181 wpm per line on the round 1 practice take (`measure.py --lines`), already above the guide, so only slow-downs pay off there. Let the engine generate the pace through its speed setting. Never time-stretch the finished file. Keep `relative_speed` within about 0.75 to 1.1.

## 5. Segment format (engine independent)

```json
{"segments": [{"id": "05", "line": 4, "text": "So, uh, now I click File in the menu bar.",
  "delivery": "walkthrough", "relative_speed": 1.05, "pause_after_ms": 700}]}
```
`line` groups segments that belong to one original script line (used by `measure.py`). `delivery` is one of `natural | walkthrough | steady | bright`. Example: `examples/practice_round2.segments.json`.

## 6. Adapters (`scripts/render_segments.py`)

F5 (Max's fine-tuned voice, mini `~/llm-tools/max-voice`):
- `delivery` to ref clip: natural = `B_freetalk` (free talk, fastest), walkthrough = `D_memo` (his "I'm clicking" memo), steady = `C1_script1_s1` (read, slower, falling endings), bright = `E1_energetic`. Optional `ref` overrides.
- `relative_speed` to `speed` = 0.9 x relative_speed. F5 has no tags or SSML: levers are text, punctuation, ref clip, speed, seed, chunking, inserted silence.
- Chunks of 2 to 5 sentences, split at thought boundaries. `server_8891.py` runs the Whisper round-trip and rising-ending gate with up to 3 seeds per request. Regenerate only failing segments: delete that wav in `OUTDIR/segs` and re-run; finished ones are kept.
Kokoro (Kokoro-FastAPI, text, punctuation, voice and speed only, cannot clone Max):
- `speed` = base x relative_speed, kept within +-10%. Send whole thought groups. Pronunciation fixes via `--lexicon lex.json` ({"FileMaker": "File Maker"}). Closest stock voice is a taste call; try `af_heart`, `am_michael`.
- Check the voices folder first: a Max voice pack does not exist unless `ls` of the voices dir shows one. Later options (document only): voice pack from reference audio (Kokoro-FastAPI experimental, Kokoro Voice Lab), phoneme-duration control, breath samples, Kokoro delivery then voice conversion into Max's voice.
Both: each clip is trimmed of its own leading and trailing silence, given 10 ms boundary fades, then joined with the planned silence.

## 7. Post chain (applied by the script)

`ffmpeg -i raw.wav -af "highpass=f=70,acompressor=threshold=-24dB:ratio=2:attack=20:release=250:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 1 out.wav`
No pitch shift, no denoise or upscaling on clean audio, keep natural breaths. Light means light: skip it with `--no-post` if the raw already sits near -16 LUFS.

## 8. Eval

Weights: rhythm and prosody 25, conversational phrasing 20, contextual pausing 15, emphasis 15, voice consistency 10, pronunciation 10, audio quality 5.
Measure with `scripts/measure.py AUDIO --plan plan.json` (or `--lines timeline.jsonl` for an old take): duration, wpm, line-to-line wpm spread, pause histogram, LUFS and true peak. Whisper round-trip on each segment is already in the F5 gate. Report numbers and what changed. "Sounds more natural" is never a measurement: ship a blind A/B for Max to listen to.

## 9. Mini run recipe

- Mini is often overloaded: renders take minutes. Nothing new on its internal disk. Work under `/Volumes/EVO 990 4TB/cache/<job>/`.
- launchd cannot read `/Volumes` (TCC): run anything that touches them through `ssh -o BatchMode=yes localhost` on the mini. Do not rely on `com.max.voice.f5`.
- Env for F5: `HF_HOME=/Volumes/Models/hf HF_HUB_OFFLINE=1`. Start `server_8891.py` via ssh localhost, then launch a detached local driver (`render_segments.py ... --wait-health 1800`) with `nohup`/`start_new_session`. It retries, resumes, and writes `OUTDIR/DONE` with `bad=N`. End the turn and hand over the DONE path. No sleep, polling, cron or launchd.
- Kokoro is light: call the running server only (tailnet 100.121.158.120:8882; the 127.0.0.1:8880 server was retired 2026-12-05). Never restart or reconfigure it. Render Kokoro first so there is something to hear while F5 runs.
- Pre-flight: `/Volumes/Models` and `/Volumes/EVO 990 4TB` must answer `ls`. If it returns "Interrupted system call" both F5 and Kokoro (voices and models are symlinks into `/Volumes/Models`) fail. Stop and report.
- Host results: copy mp3 and html into `~/.earshot/reports/` on pro; URL base `https://macbook-pro-5.tail3d8fc4.ts.net:8443/r/`. Verify 200 with proxy variables emptied.

## 10. Render locally on pro when the mini is down

Kokoro only (cannot clone Max). No server, no torch: `kokoro-onnx` in `~/.cache/natural-voice/venv` (about 480 MB venv, 325 MB `kokoro-v1.0.onnx`, 28 MB `voices-v1.0.bin`; models from the thewh1teagle/kokoro-onnx `model-files-v1.0` release). Run in the foreground:
`~/.cache/natural-voice/venv/bin/python scripts/render_segments.py SEGMENTS.json OUTDIR --engine kokoro-local --voice am_michael --name NAME [--base-speed 0.92]`
- Each segment is one call (whole thought group), trimmed, 10 ms fades, joined with `pause_after_ms`, then the section 7 post chain. A 20-step round renders in about 10 s.
- Voice pick: render one sentence per voice and take the pyin median pitch (librosa is in the venv). Measured 11-29: am_onyx 85 Hz, am_michael 111, am_liam 118, am_adam 121, am_eric 158 against Max at 93 to 107, so `am_michael`.
- Track numbers: `scripts/style_metrics.py` (wpm while speaking, 15 s window spread, pause stats, sentences, contractions) on a 16 kHz wav plus `whisper-cli -m /opt/homebrew/share/whisper-cpp/ggml-base.en.bin -ml 1 -sow -oj`; `measure.py` for LUFS and per-line wpm. Reference speaker: `reference_style_nstHesL0p8g.json`.
- Host: `build_page.py OUT.html CONFIG.json`, copy the page and mp3s to `~/.earshot/reports/` (`https://macbook-pro-5.tail3d8fc4.ts.net:8443/r/`), check 200 with proxy variables emptied.
- Kokoro adds its own pause at every comma and sentence end, so the shortest pauses you can plan are set by punctuation; fewer commas gives tighter rhythm.
