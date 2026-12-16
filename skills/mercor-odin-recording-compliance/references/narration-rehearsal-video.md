# Narrated rehearsal video before a graded take

The 70% "what + where" narration finding is the one you cannot fix after the fact, and it is the
one you can rehearse in five minutes without a recorder. Build a voice-only pass first, listen to
it, then record for real.

## 1. Source the beats from the spec, not from your head

The task's Notion page usually carries a script block ("Full script — what to do + what to say")
with `Do:` and `Say:` lines per scene. Read the child blocks, keep the times, and use the `Say:`
wording verbatim — it was written to satisfy the narration check. Pull the beats out with the API
(`v1/blocks/<heading_id>/children`) and keep each beat's scene label as its card title.

Rewrite any beat that names only the action: add the window and the control's position on screen.
"I'll create the field" fails; "in the Manage Database window, in the field-name box at the top,
I'll type FirstName" passes.

## 2. Voice

Hermes' own `text_to_speech` uses the configured provider, which is often a female edge voice and
not a fit for Max. The `edge-tts` binary that ships inside the Hermes venv takes a voice per call:

```bash
ETTS=$(ls ~/.hermes/installs/*/environments/*/venv/bin/edge-tts | head -1)
"$ETTS" --voice en-US-AndrewNeural --rate=+6% \
        --file beat_f1.txt --write-media vo_f1.mp3
```

- `en-US-AndrewNeural` is the usable male voice; `+6%` matches a brisk but clear pace.
- `NoAudioReceived` on the first call of a run is transient — retry that one beat once.
- ElevenLabs is configured with a stock `voice_id`, not a clone. If Max wants his own voice,
  ask for the clone's `voice_id`; do not silently ship a stock voice and call it his.

## 3. Build the video

`scripts/build_narration_rehearsal.py` takes `beats.json`, the directory of `vo_<key>.mp3` files
and an output path. It renders each beat as a dark 1920x1080 title card (title, the spoken lines,
footer), sets the card length to audio + 0.8 s, and concatenates.

```bash
python3 scripts/build_narration_rehearsal.py beats.json /path/audio ~/Movies/odin-demo/rehearsal.mp4
```

Escaping in `drawtext` is not optional: `:`, `'`, `%` and `\\` are syntax there, and one
unescaped apostrophe turns the render into a parse error.

## 4. Verify, do not assume

- `ffprobe -show_entries stream=codec_type,codec_name,width,height,duration` must show one video
  and one audio stream at the expected length.
- Extract one frame (`ffmpeg -ss 3 -i out.mp4 -frames:v 1 check.png`) and look at it: clipped or
  overlapping text is invisible to ffprobe.

## 5. What this is not

It is a pacing and phrasing rehearsal, not a submission. AutoQC reads the real recording's
accessibility log and screenshots, so the graded take still has to be recorded on the task machine
with TaskRecorder. Deliberate mistakes, filler clicks and "human" wanderings are fine in a demo
and actively harmful in a take: every extra action joins the denominator of the 70% narration
ratio, and filler carries no "where".
