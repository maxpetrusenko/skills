# Install and Smoke Test Notes

Use this when installing or verifying `codex-meeting-recorder` on Max's macOS Hermes environment.

## Safe install pattern

Clone the source repo to a temp directory, then copy the skill directory into Hermes skills without destructive cleanup of the home directory.

Preferred destination:

```text
~/.hermes/skills/codex-meeting-recorder
```

Set executable bits on scripts after copying:

```bash
chmod +x ~/.hermes/skills/codex-meeting-recorder/scripts/*.py
```

## Build helper

The Swift helper should build from the skill's `helper` directory:

```bash
cd ~/.hermes/skills/codex-meeting-recorder/helper
swift build -c release
```

## Key check

Do not print the key. Verify presence only:

```bash
doppler run --project api_keys --config dev -- sh -lc 'test -n "$OPENAI_API_KEY" && printf "OPENAI_API_KEY present (%s bytes)\n" "${#OPENAI_API_KEY}"'
```

## Smoke tests

Status check:

```bash
doppler run --project api_keys --config dev -- python3 ~/.hermes/skills/codex-meeting-recorder/scripts/recorderctl.py status --workspace .
```

Expected idle result: no active recording.

Dry-run transcription can be tested with a dummy audio file if needed, but do not start live capture without user approval.

## Live test cautions

- First real run may trigger macOS Microphone and Screen Recording permission prompts.
- If permission is granted but capture still fails, restart the terminal/Hermes host and retry.
- Recording streams audio to OpenAI Realtime. Always get explicit consent before starting.
- Test with a fake/local 30-second audio call before using on a client call.

## Other skills observed in the source repo

The source repo also contained:
- `podcast-generator`
- `polished-presentations`
- `video-overview-generator`

Do not install these automatically. Recommend them only if the user asks for podcast, presentation, or video-overview workflows; they overlap with existing media/design skills.