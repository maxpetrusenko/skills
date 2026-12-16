# OpenClaw GPT-5.5 default-model setup (2026-04-29)

Session-specific note for future OpenClaw/Hermes configuration work.

## What worked

OpenClaw was changed from:

```text
minimax/MiniMax-M2.5
```

to:

```text
openai-codex/gpt-5.5
```

The edited file was:

```text
~/.openclaw/openclaw.json
```

A timestamped backup was created before editing.

## Config shape

Set:

```json
"agents": {
  "defaults": {
    "model": {
      "primary": "openai-codex/gpt-5.5",
      "fallbacks": [
        "minimax/MiniMax-M2.5",
        "zai/glm-4.7-flash",
        "google/gemini-3-flash-preview"
      ]
    }
  }
}
```

A custom provider block was also present under `models.providers.openai-codex` with API `openai-codex-responses` and model id `gpt-5.5`. The built-in OpenClaw Codex OAuth sync still mattered; `openclaw infer model auth status` showed `openai-codex:default=OAuth` and no missing provider in use.

## Verification commands

```bash
openclaw --no-color config validate
openclaw --no-color config get agents.defaults.model.primary
openclaw --no-color infer model run --local --prompt 'Reply exactly OK' --json
```

Expected smoke-test shape:

```json
{
  "ok": true,
  "capability": "model.run",
  "transport": "local",
  "provider": "openai-codex",
  "model": "gpt-5.5",
  "outputs": [{"text": "OK"}]
}
```

If the gateway is running, restart it after changing config:

```bash
openclaw --no-color gateway status
openclaw --no-color gateway restart
```

## Important quirk

`openclaw infer model inspect --model openai-codex/gpt-5.5` returned `Model not found`, while `openclaw infer model run --local --model openai-codex/gpt-5.5 --prompt 'Reply exactly OK' --json` succeeded.

So for Codex OAuth/OpenClaw model changes, treat the real local generation smoke test as the decisive verification. Catalog inspection is useful, but not sufficient.

## Safety / wording note

For CAPTCHA-related learning work, describe this as defensive research, local robustness evaluation, or learning new skills. Avoid casual “cracking” wording unless quoting an upstream section title or describing a disallowed bypass category.
