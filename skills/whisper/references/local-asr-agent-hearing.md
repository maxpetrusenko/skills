# Local ASR agent-hearing pipeline

Use this when the user wants Hermes/agents to hear speech with low latency and store transcripts in an owned database, especially when a vendor wearable/cloud transcript path is too slow or unreliable.

## Durable pattern

Vendor wearable/cloud pipelines can be useful for archival context, but they are often the wrong source of truth for realtime control. If measured utterance lag is seconds-to-tens-of-seconds, bypass the vendor cloud and run local ASR.

Recommended shape:

1. Capture microphone audio locally in short chunks.
   - macOS: `ffmpeg -f avfoundation -i ':<audio_device_index>' -ac 1 -ar 16000 ...`
   - Use `ffmpeg -f avfoundation -list_devices true -i ""` to discover audio device indexes.
2. Keep the ASR model loaded once.
   - `faster-whisper` with `tiny` or `base` is good for low-latency command/hearing loops.
   - Use CPU `int8` for portable Mac operation; use larger/local accelerated models only after baseline works.
3. Process rolling 1–3 second chunks.
   - 2 seconds is a good first compromise: low enough latency, enough speech for Whisper to decode.
   - Enable VAD/no-speech filtering and suppress known empty/hallucinated fragments.
4. Keep transport open.
   - Do not open SSH/database/model per utterance.
   - Use one persistent SSH pipe to the server-side ingester.
   - Keep sqlite connection open in the server daemon.
5. Store raw transcript events in the owned DB before triggering actions.
6. Trigger on normalized sliding-window text, not exact current chunk only.
   - Normalize case/punctuation.
   - Join recent chunks so split phrases like `hello` + `world` fire.
   - Deduplicate one trigger per session/conversation to avoid spam.
7. Send Matrix/chat notifications only after DB insert succeeds.

## Latency diagnosis

Measure these separately:

- `spoken_at`/capture time → local chunk finalized
- chunk finalized → ASR finished
- ASR finished → DB insert
- DB insert → Matrix event

If cloud/vendor events arrive 10–30s late, websockets around that cloud stream will not fix it. The only real fix is local capture + local ASR.

## Session-specific example

A Bee Computer cloud path emitted realtime utterances 13–39s after `spoken_at`. Replacing it with Mac microphone capture + local `faster-whisper` tiny produced generated-speech transcription in ~0.24s after model load, with 2s live chunks. The server side stored events in sqlite and sent Matrix acknowledgements through a persistent daemon.

Representative components:

- Local watcher: captures short ffmpeg chunks, runs `faster-whisper`, writes JSON lines to persistent SSH stdin.
- Server daemon: reads JSON lines, stores in sqlite, checks normalized sliding window, sends Matrix message.

Keep the reference as a pattern, not as hardcoded paths; paths, hostnames, and Matrix rooms vary by machine.