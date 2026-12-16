# Hermes context compression, LCM, and auxiliary-provider failures

Session signal: A Telegram gateway session emitted: `Compression summary failed: Error code: 429 ... Insufficient balance or no resource package. Inserted a fallback context marker.` Inspection showed Hermes was configured with `context.engine: lcm` and `plugins.enabled: [hermes-lcm]`, but the LCM plugin was repeatedly failing to load with `database is locked`. Compression then used the older auxiliary summary path, where `auxiliary.compression` pointed at `zai / glm-4.5`, which returned a credit/balance 429.

## Fast diagnosis commands

```bash
HERMES="$HOME/.hermes/hermes-agent/venv/bin/hermes"
"$HERMES" --version
"$HERMES" config path
"$HERMES" config  # or parse ~/.hermes/config.yaml with the Hermes venv Python

grep -E "Compression summary failed|Summary generation failed|Insufficient balance|resource package|hermes-lcm|database is locked|Auxiliary compression" \
  ~/.hermes/logs/gateway.log ~/.hermes/logs/gateway.error.log ~/.hermes/logs/agent.log ~/.hermes/logs/errors.log 2>/dev/null | tail -120

lsof ~/.hermes/lcm.db ~/.hermes/lcm.db-wal ~/.hermes/lcm.db-shm 2>/dev/null | head -80
ps -axo pid,ppid,etime,stat,command | egrep -i '[h]ermes|[p]ython.*run|gateway|cron'
```

Use the Hermes venv Python when system Python lacks YAML:

```bash
~/.hermes/hermes-agent/venv/bin/python - <<'PY'
import os, yaml
cfg=yaml.safe_load(open(os.path.expanduser('~/.hermes/config.yaml'))) or {}
for k in ['model','context','compression','auxiliary','plugins']:
    print(k, cfg.get(k))
PY
```

## Provider triage

Do not trust a configured auxiliary provider just because credentials exist. Smoke-test the exact auxiliary route:

```bash
cd ~/.hermes/hermes-agent
venv/bin/python - <<'PY'
from agent.auxiliary_client import call_llm
for provider, model in [
    ('zai','glm-4.5'),
    ('zai','glm-4.5-flash'),
    ('gemini','gemini-3-flash-preview'),
    ('gemini','gemini-2.5-pro'),
    ('minimax','MiniMax-M2.7'),
]:
    try:
        r=call_llm(provider=provider, model=model, messages=[{'role':'user','content':'Reply exactly OK'}], max_tokens=8, temperature=0, timeout=30)
        print('OK', provider, model, repr((r.choices[0].message.content or '').strip()))
    except Exception as e:
        print('FAIL', provider, model, type(e).__name__, str(e)[:240])
PY
```

If `zai/glm-4.5` is balance-blocked, a known-good immediate route on Max's mini was:

```bash
cd ~/.hermes/hermes-agent
venv/bin/hermes config set auxiliary.compression.provider gemini
venv/bin/hermes config set auxiliary.compression.model gemini-3-flash-preview
venv/bin/hermes config set auxiliary.compression.timeout 120
venv/bin/python - <<'PY'
from agent.auxiliary_client import call_llm
r=call_llm(task='compression', messages=[{'role':'user','content':'Reply exactly OK'}], max_tokens=8, temperature=0, timeout=30)
print((r.choices[0].message.content or '').strip())
PY
```

## Interpretation

- `context.engine: lcm` plus `plugins.enabled: hermes-lcm` means Hermes intends to use LCM.
- Repeated `Failed to load plugin 'hermes-lcm': database is locked` means some sessions may not actually get LCM; they may fall back to legacy compression.
- `Compression summary failed` with a fallback marker means useful previous context may have been dropped from the active prompt. Treat it as data loss for the current conversation, not a harmless warning.
- Do not casually kill the LCM DB holder from a Telegram foreground turn. Inspect active Hermes/gateway/cron processes first; a restart/kill can interrupt hot sessions. Use the safe maintenance/drain pattern when available.

## Task-specific auxiliary fallbacks

Field-tested update from 2026-05-15: when Max sees repeated `⟳ compacting context…`, `Session compressed N times — accuracy may degrade`, or `Reached maximum iterations (75)` during large delegated jobs, diagnose both provider reliability and orchestration pressure.

Root causes observed:
- parallel subagents doing broad review/research lanes can burn context independently and trigger compression multiple times;
- a child agent can hit `delegation.max_iterations` / per-run iteration caps while still retrying/searching;
- already-running gateway/subagent processes do not hot-reload local code/config changes;
- explicit `auxiliary.compression.provider: <provider>` can behave like a hard route unless Hermes core honors `auxiliary.<task>.fallback_providers` for auxiliary calls.

Preferred provider chain for Max when GLM/Z.AI is credit-blocked:

```yaml
auxiliary:
  compression:
    provider: gemini
    model: gemini-3-flash-preview
    timeout: 120
    fallback_providers:
      - provider: minimax
        model: MiniMax-M2.7
      - provider: nvidia
        model: nvidia/llama-3.3-70b-instruct
```

Use available keys only; do not document or paste secrets. If a fallback tier is missing its API key, mark that tier as blocked rather than treating the whole chain as failed.

Smoke-test the real path and a forced-failure fallback, not just raw credentials:

```bash
cd ~/.hermes/hermes-agent
venv/bin/python - <<'PY'
from agent.auxiliary_client import call_llm
for provider, model in [
    ('gemini','gemini-3-flash-preview'),
    ('minimax','MiniMax-M2.7'),
    ('nvidia','nvidia/llama-3.3-70b-instruct'),
]:
    try:
        r=call_llm(provider=provider, model=model, messages=[{'role':'user','content':'Reply exactly OK'}], max_tokens=8, temperature=0, timeout=45)
        print('OK', provider, model, repr((r.choices[0].message.content or '').strip()))
    except Exception as e:
        print('FAIL', provider, model, type(e).__name__, str(e)[:240])

# Then temporarily force the primary to fail in a controlled test or monkeypatch the provider call in tests;
# verify the configured task fallback reaches MiniMax before claiming fallback works.
PY
```

If local code was patched to add auxiliary fallback handling, verify with targeted tests and a fresh process. Old active sessions may keep old imports, so a queued/safe gateway restart may still be required before Telegram/gateway behavior changes.

## Autoupdate versus live process state

Max may ask “why don’t you autoupdate?” when `hermes --version` is current but behavior still looks stale. Distinguish repository update from process restart:

- scheduled update can succeed while `HERMES_UPDATE_SKIP_GATEWAY_RESTART=1` intentionally prevents killing hot gateway sessions;
- restarts may be queued through `maintctl` or another drain coordinator while active agents exist;
- long-running CLI/gateway/subagent processes keep old imported code/config until restart/new session.

So report: repo/version status, latest updater log, whether restart was suppressed/queued, and active-agent blockers. Do not claim autoupdate is broken just because a hot session has old behavior.

## Good default

Use LCM for durable/lossless context once DB locking is healthy, and use a cheap reliable auxiliary model for summary generation. Avoid credit-blocked providers and avoid routing routine compression through the main expensive model unless it is an emergency fallback. For heavy multi-lane work, reduce foreground pressure with tighter subagent scopes and exit criteria; do not reflexively raise max iterations as the first fix.