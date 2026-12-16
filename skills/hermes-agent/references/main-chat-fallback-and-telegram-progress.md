# Main-chat fallback + Telegram human-progress notices

Session signal: Max asked why a GPT/OpenAI-Codex usage-limit failure did not fall back to MiniMax, and corrected that Telegram should show concise emoji progress/status notices, not raw tool spam.

## Durable distinction

Hermes has several separate model routes:

- `model.provider` / `model.default`: the main chat model.
- top-level `fallback_providers`: main-chat fallback chain used when the primary fails with rate-limit, billing, 5xx, connection, malformed/empty response, etc.
- `auxiliary.<task>.fallback_providers`: task-specific auxiliary fallback chains, e.g. compression. These do **not** automatically back up the main chat model.

If main chat hits `HTTP 429 usage_limit_reached` and only `auxiliary.compression.fallback_providers` is configured, the user will still see a failed main turn. Configure top-level `fallback_providers`.

## Max-preferred Telegram status shape

Use concise human-intent/status updates, not raw command/tool narration:

- `👀 ...` intent/checking
- `⏳ ...` working/progress
- `⚠️ ...` degraded/fallback/blocked
- `✅ ...` done/verified

Keep raw tool progress quiet unless Max explicitly asks for verbose logs. Telegram config can keep `display.platforms.telegram.tool_progress: off` while status callbacks and natural assistant messages still provide human progress.

## Configure MiniMax as main-chat fallback

Use the Hermes fallback command when interactive, or write the config shape directly:

```yaml
fallback_providers:
  - provider: minimax
    model: MiniMax-M2.7
```

CLI verification:

```bash
cd ~/.hermes/hermes-agent
venv/bin/hermes fallback list
venv/bin/hermes chat -q 'Reply with exactly OK' --provider minimax -m MiniMax-M2.7 -Q --toolsets ''
```

Runtime fallback smoke test without waiting for a real outage:

```bash
cd ~/.hermes/hermes-agent
venv/bin/python - <<'PY'
from run_agent import AIAgent
from agent.error_classifier import FailoverReason
agent=AIAgent(provider='openai-codex', model='gpt-5.5', fallback_model=[{'provider':'minimax','model':'MiniMax-M2.7'}], enabled_toolsets=[], quiet_mode=True, max_iterations=2, skip_memory=True, skip_context_files=True)
print('primary', agent.provider, agent.model, agent.api_mode)
print('activated', agent._try_activate_fallback(reason=FailoverReason.rate_limit), agent.provider, agent.model, agent.api_mode, agent.base_url)
res=agent.run_conversation('Reply with exactly OK', conversation_history=[])
print((res.get('final_response') or '').strip())
PY
```

Expected successful runtime fallback shape:

```text
primary openai-codex gpt-5.5 codex_responses
🔄 Primary model failed — switching to fallback: MiniMax-M2.7 via minimax
activated True minimax MiniMax-M2.7 anthropic_messages https://api.minimax.io/anthropic
OK
```

## Gateway activation caveat

The gateway loads the top-level fallback chain at startup (`GatewayRunner._load_fallback_model`). After changing `fallback_providers`, queued/safe restart is required for long-running Telegram gateway sessions to pick it up.

On Max's machine, do **not** hard-restart a hot gateway from Telegram. Use the safe maintenance coordinator:

```bash
~/.local/bin/maintctl status
~/.local/bin/maintctl request gateway-restart --urgency urgent --reason 'Load main-chat fallback_providers update'
~/.local/bin/maintctl drain
```

If blocked by active agents, report that the config is written and verified but fully live in Telegram only after the drain/restart.

## Pitfall

MiniMax may resolve through an Anthropic-compatible endpoint. Runtime fallback should set `api_mode=anthropic_messages` for `https://api.minimax.io/anthropic`. If a direct init-time fallback test routes MiniMax through OpenAI-style chat completions and gets `HTTP 404`, verify the runtime `_try_activate_fallback()` path before claiming real 429 fallback is broken.