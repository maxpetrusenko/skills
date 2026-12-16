# wacli voice-note (audio) STT pipeline — field-verified 2026-08-16

Recipe for making a wacli CLI poll loop answer WhatsApp voice notes. Built for
the Tantra Studio 954 lane (wa-cli-loop.sh on the mini) and verified live:
endpoint transcribes, command syntax confirmed, fresh media downloads work.

## Why naive text handling misses voice notes

`wacli messages list --json` stores voice notes with:
- `MediaType: "audio"` (PascalCase; `'ptt'`/`'voice'` possible variants)
- `Text` = the literal placeholder `[Audio]` — NOT empty text

So a collector that keys off `not text` misses them entirely, and one that
just passes text through would draft replies to the string "[Audio]". The
signal is `MediaType`, not text emptiness.

## Pipeline (3 steps inside the poll loop)

1. Collector: flag rows where `MediaType.lower() in ("audio","ptt","voice")`
   with a marker (e.g. `[AUDIO]`) instead of the placeholder text.
2. Download the media:
   ```bash
   wacli media download --store "$STORE" --chat "$chat" --id "$mid" --output "$AUDIO_DIR"
   ```
   (output dir must exist; pick the newest file after, `ls -t "$AUDIO_DIR"/* | head -1`).
3. Normalize to 16k mono wav (this whisper.cpp build cannot decode ogg/opus):
   ```bash
   ffmpeg -y -loglevel error -i "$AUDIO_FILE" -ar 16000 -ac 1 "$AUDIO_WAV"
   ```
   (ffmpeg installed on the mini via `brew install ffmpeg` 2026-08-16.)
4. Transcribe via the local LLM gateway (OpenAI-compatible) with the
   MULTILINGUAL model — returns text AND detected language:
   ```bash
   curl -s -m 120 -H "Authorization: Bearer $LLM_KEY" \
     -F "file=@$AUDIO_WAV" -F "model=whisper-multi" \
     https://llm.maxpetrusenko.com/v1/audio/transcriptions
   # → {"text":"...","language":"ru","language_confidence":"0.988"}
   ```
   `LLM_GATEWAY_API_KEY` lives in mini `~/.hermes/.env` (read it the same way
   the loop reads `DEEPSEEK_API_KEY`).

Then replace the marker with the transcript and run the NORMAL gate/scripted/
LLM path — voice notes must not bypass the deterministic policy gate.

## Failure fallback (never leave the client hanging)

- Download fails or transcript empty → send a warm nudge:
  "I got your voice note but couldn't make it out — could you type it instead? 🙏"
- Mark the message handled either way (state row `sent`), and escalate only
  if even the nudge send fails.

## Gotchas

- **Old media 403s on download.** WhatsApp media URLs expire; a June row
  returns `download failed with status code 403`. Expected for stale rows,
  fresh notes work. Don't debug the command — test with a fresh note.
- **Store lock collisions.** `wacli media download` takes the store lock
  (needs the socket) like `sync`; if a manual test collides with the cron
  loop's sync you get `store is locked ... acquired_at=...`. Retry after the
  loop's cycle; inside the loop the run's own sync has already exited.
- **SKIP_CHATS can silently swallow the owner's live test.** If the owner's own
  number/LID is in the loop's skip list, their test texts are ignored — un-skip
  for testing windows, restore after (or leave open if they want self-tests).
- **Gateway restart** after editing `~/ollama-proxy/gateway.py` on the mini:
  `launchctl kickstart -k gui/$(id -u)/com.ollama.proxy`; verify with
  `GET /v1/models` showing `whisper-multi`.
- **whisper.cpp decoders + multilingual (three gotchas).** (1) It picks the
  decoder by FILE EXTENSION — a `.wav`-named temp file containing OggS bytes
  decodes 0 frames → empty transcript; the gateway sniffs magic bytes
  (OggS→.ogg, ID3/0xFFEx→.mp3, fLaC→.flac, RIFF→.wav) for the temp suffix.
  (2) This build cannot decode ogg/opus at all — normalize with ffmpeg to 16k
  mono wav before STT. (3) Without `-l auto` whisper silently defaults to `en`
  even on a multilingual model; with `-l auto` it prints `auto-detected
  language: xx (p = 0.99)` to STDERR, which the gateway parses into the
  `language` / `language_confidence` response fields. The gateway serves
  `whisper` (base.en) + `whisper-multi` (ggml-small.bin, multilingual);
  verified RU voice → Russian transcript + `language: ru` (p=0.988).
- **Transcription is text-in, text-out.** No voice replies yet — outbound is
  text only. The Baileys bridge can send ptt (ogg/opus) but the CLI loop
  doesn't generate audio replies; that's a future add.

## Multi-language layer (voice AND text)

- Detect: voice → whisper's `language`; text → Cyrillic → `ru`, pure ASCII →
  `en`, else qwen3 classify.
- Translate to EN for the gate/scripted/intent matching: local ollama
  `http://localhost:11434/api/chat`, model `qwen3:8b`. **CRITICAL: pass
  `"think": false` — qwen3's default reasoning mode returns empty `content`
  (the answer sits in a separate `reasoning` field).**
- Unknown scripts: one combined call, prompt `Reply exactly in this format:
  LANG|TRANSLATION (example: es|Hello there)`, parse on first `|`. JSON-format
  prompts from qwen3 are flaky (empty content, fences); the pipe format is
  robust (verified ES → `es|Hello, I would like to join your network...`).
- Reply language: DeepSeek draft system prompt gets `The client wrote in
  <lang>. Reply in <lang>.`; English scripted replies are suppressed for
  non-EN clients (forced to LLM draft); deterministic policy replies
  (Bali/geo/language hard-stops) stay English.

## Pre-flight verification (no WhatsApp needed)

Test the STT + language + translation chain without touching the number:

```bash
# 1. Generate a Russian test clip with macOS built-in TTS (Milena = ru_RU voice)
say -v Milena -o /tmp/ru.aiff "Здравствуйте, я хочу присоединиться к вашей сети как преподаватель тантры"
ffmpeg -y -loglevel error -i /tmp/ru.aiff -ar 16000 -ac 1 /tmp/ru.wav

# 2. Transcribe + detect language
curl -s -H "Authorization: Bearer $LLM_GATEWAY_API_KEY" \
  -F "file=@/tmp/ru.wav" -F "model=whisper-multi" \
  https://llm.maxpetrusenko.com/v1/audio/transcriptions
# → {"text":"…","language":"ru","language_confidence":"0.988"}

# 3. qwen3 translate (think off — critical)
curl -s http://localhost:11434/api/chat -d '{"model":"qwen3:8b","messages":[{"role":"user","content":"Translate to English. Output ONLY the translation.\n\nЗдравствуйте…"}],"stream":false,"think":false}'

# 4. classify+translate for unknown scripts (pipe format)
curl -s http://localhost:11434/api/chat -d '{"model":"qwen3:8b","messages":[{"role":"user","content":"Detect the language and translate the text to English. Reply exactly in this format: LANG|TRANSLATION (example: es|Hello there).\n\nText: Hola, quiero unirme…"}],"stream":false,"think":false}'
# → es|Hello, I would like to join…
```

Also handy: `say -v '?' | grep -i ru` lists available Russian voices on the main Mac.

## Related

- `wacli-cli-transport.md` — the poll-loop transport this runs inside.
- `tantrastudio-project` skill → `references/mini-whatsapp-agent-breakage-2026-08-16.md`
  RESOLVED section — the full single-transport fix + audio wiring applied to 954.
