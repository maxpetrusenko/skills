# Server Hermes provider repair after stale Codex/OpenAI config

Use this when a VPS/root Hermes install exists and `hermes --version` works, but actual generation fails because the default config still points at an old Codex/OpenAI-compatible endpoint or consumed OAuth token.

## Symptom

- `hermes doctor` or `hermes --version` looks mostly fine.
- `hermes chat -q ...` fails with one of:
  - Codex refresh token was already consumed.
  - `Incorrect API key provided` from OpenAI for a key that is not an OpenAI key.
  - A provider request is routed through a stale `model.base_url`, e.g. `https://chatgpt.com/backend-api/codex`.

## Repair pattern

1. Inspect config without printing secrets:

```bash
python3 - <<'PY'
from pathlib import Path
p=Path.home()/'.hermes/config.yaml'
for i,line in enumerate(p.read_text().splitlines(),1):
    if i <= 30 or any(s in line for s in ['provider', 'default', 'base_url', 'api_mode']):
        print(f'{i}: {line[:160]}')
PY
```

2. Try explicitly configured providers with a real generation smoke test. Do not trust auth/key presence alone.

```bash
for p in minimax gemini anthropic openrouter; do
  echo "provider $p"
  hermes chat -q 'Reply exactly OK' --provider "$p" -Q --toolsets '' 2>&1 | tail -8 || true
done
```

3. Set a provider/model that actually completed inside Hermes, then clear stale base URL/API mode:

```bash
hermes config set model.provider minimax
hermes config set model.default MiniMax-M2.7
hermes config set model.base_url ""
hermes config set model.api_mode ""
```

4. Verify default chat with no provider override:

```bash
hermes chat -q 'Reply exactly SERVER_OK' -Q --toolsets ''
```

## Pitfalls

- A valid-looking API key in `.env` can be wrong for the selected provider if `model.base_url` still points at a previous provider's endpoint.
- OAuth/Codex auth failures are not a Hermes install failure; route to a working API-key provider or re-authenticate Codex interactively.
- On root/server installs, use the concrete entrypoint if PATH is ambiguous, e.g. `/root/.local/bin/hermes` or `/root/.hermes/hermes-agent/venv/bin/hermes`.
