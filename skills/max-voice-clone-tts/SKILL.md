---
name: max-voice-clone-tts
description: Use when narration must be in Max's cloned voice.
---

# Max voice clone (F5-TTS)

Kokoro cannot clone a voice; it has 54 baked speaker embeddings and no reference-audio input. Use the F5-TTS clone instead.

## Voice recording reference (see "Recording" below)

Takes live in `~/Movies/work-demo/voice/`; the best clean 8 s clip is `ref2.wav` (take3, 0-8.05 s, scripted) with its transcript in `ref2.txt`.

## The service

`http://127.0.0.1:8881/v1/audio/speech` on the mini (loopback only, so run curl on mini or over ssh).
OpenAI-shaped: `{"input": "sentence", "natural": true, "speed": 0.9, "ref": "C1_script1_s1"}` -> audio/wav.
Code and refs: `mini:~/llm-tools/max-voice/` (`server.py`, `voice_core.py`, `tune.py`, `refs/*.wav|.txt`, `cache/`).
`GET /health` reports version and current default ref. After a restart the model loads for 30-60 s and the port refuses connections — poll `/health` instead of assuming a crash.

## Recording a reference

48 kHz mono pcm_s16le, no EQ/noise-reduction/compression, 25-30 cm off-axis.
Run `~/Movies/work-demo/record_voice.command` (wraps `recorder.py`) — never a bare `ffmpeg` in a terminal.

**Ctrl-C does not save a WAV.** SIGINT hits the whole foreground process group, ffmpeg dies mid-write and never rewrites the header (`Error writing trailer: Immediate exit requested`), leaving a truncated or 0-byte take. Trapping INT in bash does not help. `recorder.py` starts ffmpeg with `start_new_session=True` and writes `q` to its stdin on Ctrl-C — the only clean shutdown.

## Choosing the reference clip

- 8-15 s, cut on a sentence boundary, no handling noise.
- Verify with `whisper-cli -m ~/.cache/ci-whisper/ggml-small.bin -f clip.wav -nt -l en`; sizzling or a garbage transcript means drop the take.
- `ref_text` must match the audio exactly. A mismatch bleeds the reference's trailing words into the start of every generated line (symptom: the same stray sentence opens each output).
- `whisper-cli -ml 1 -oj` gives word timings for finding that boundary.

## Rendering

POST each sentence, save the wav, then stitch:

```
ffmpeg -i l0.wav -i l1.wav -filter_complex "[0:a]apad=pad_dur=0.45[a0];[1:a]apad=pad_dur=0.45[a1];[a0][a1]concat=n=2:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map "[a]" -ar 24000 -ac 1 out.wav
```

Whisper every line before muxing; it catches dropped words and mispronunciations. Pronunciation is fixed in the text (`sign-up`, not `signup`), not by re-rendering.

## Pitfalls

- `F5TTS(device="mps")` — `device` belongs to the constructor, **not** to `infer()`.
- Every run ends with `config_init_hash_seed: PYTHONHASHSEED must be "random" or an integer` from the multiprocessing resource_tracker **even on success**. Set `PYTHONHASHSEED=0`; judge by the DONE line and the wav files, never by exit code.
- The mini runs near-full. `uv cache clean` and the HF cache are the quick wins; check `df -h ~` first, since a full disk leaves a partial model blob and the render then fails oddly.
- Max approved (2026-11-10) the cloned voice for narration on his own X/LinkedIn completed-work post videos (auto-rendered by `~/.hermes/scripts/x-routines/xr_video.py`). Never use it on graded tasks (Mercor/Odin) or anywhere that speaks for someone else.
