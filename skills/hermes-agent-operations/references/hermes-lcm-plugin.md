---
name: hermes-lcm-plugin
description: Install, enable, activate, and verify the hermes-lcm lossless context engine for Hermes Agent. Covers the non-obvious plugin-name vs runtime-engine-name distinction and fresh-session activation.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, context-engine, lcm, plugins, memory, context]
---

# Hermes LCM Plugin

Use this when the user wants lossless-style context management in Hermes instead of the built-in lossy compressor.

## Key gotcha

There are two different names:
- plugin name: `hermes-lcm`
- runtime context engine name: `lcm`

This means a correct setup needs both:
- `plugins.enabled` contains `hermes-lcm`
- `context.engine` is set to `lcm`

Do not set `context.engine: hermes-lcm`.

## Install

```bash
hermes plugins install stephenschoettler/hermes-lcm
hermes plugins enable hermes-lcm
```

## Activate in config

Ensure `~/.hermes/config.yaml` contains:

```yaml
plugins:
  enabled:
    - hermes-lcm

context:
  engine: lcm
```

If editing by script, preserve existing plugin entries and only add `hermes-lcm` if missing.

## Activation timing

The plugin takes effect on a fresh Hermes session.

Use one of:
- `/reset` in the current Hermes CLI session
- restart Hermes CLI entirely
- run a fresh one-shot `hermes chat ...` session

## Verification steps

### 1. Plugin list

```bash
hermes plugins list
```

Use `hermes plugins list` for non-interactive verification. Bare `hermes plugins` is the interactive toggle entrypoint in current Hermes CLI, so it is less reliable for scripted checks.

Expected signal:
- `hermes-lcm` appears as enabled

### 2. Config readback

Check `~/.hermes/config.yaml` and confirm:
- `plugins.enabled` includes `hermes-lcm`
- `context.engine: lcm`

### 3. Fresh-session runtime check

Run a fresh one-shot session:

```bash
hermes chat -Q -q "Reply with exactly LCM fresh session OK."
```

Expected result:
- session starts successfully
- no context-engine load failure

### 4. Log signals

Check `~/.hermes/logs/agent.log` for signals like:
- `Plugin 'hermes-lcm' registered context engine: lcm`
- `LCM plugin loaded — lossless context management active`
- `Using context engine: lcm`

### 5. Tool visibility (optional)

In a fresh session, LCM-related tools may appear, such as:
- `lcm_grep`
- `lcm_describe`
- `lcm_expand`
- `lcm_expand_query`
- `lcm_status`
- `lcm_doctor`

## Notes

- Hermes built-in compression keeps persisted history recoverable through host/session paths, but it is still lossy in the active prompt.
- `hermes-lcm` adds a direct current-session lossless drill-down path.
- If testing immediately after config changes, prefer a brand-new session over assuming the current session picked it up.

## Troubleshooting

### Plugin installed but not active
- Confirm `hermes plugins enable hermes-lcm` was run
- Confirm `plugins.enabled` contains `hermes-lcm`
- Confirm `context.engine` is `lcm`
- Start a fresh session with `/reset`

### Context engine set wrong
If you see `context.engine: hermes-lcm`, change it to:

```yaml
context:
  engine: lcm
```

### Fresh session still unclear
Use both:
- `hermes plugins list`
- `~/.hermes/logs/agent.log`

The logs are the most reliable runtime confirmation.

### Startup warning: compression model context is smaller than threshold
If Hermes/Gateway prints a warning like:

```text
Compression model <aux-model> context is 131,072 tokens, but the main model <main-model>'s compression threshold was 204,000 tokens. Auto-lowered this session's threshold to 131,072 tokens so compression can run.
```

Meaning: the main model/context engine wanted to wait until a large token threshold before compacting, but the auxiliary model used for summaries cannot fit that much input. Hermes clamps the live session threshold so summarization does not fail.

For LCM specifically, `config.yaml`'s `compression.threshold` may not control the LCM threshold; the plugin reads `LCM_CONTEXT_THRESHOLD` from the process environment and otherwise defaults to `0.75`. To make the warning stop permanently for LCM, set an env value small enough that `main_context_length * threshold <= auxiliary_context_length`, then restart Hermes/Gateway. Example for a 272k main context and 131k aux context:

```bash
# ~/.hermes/.env
LCM_CONTEXT_THRESHOLD=0.48
hermes gateway restart
```

If you want the built-in compressor instead of LCM, use `compression.threshold` in `~/.hermes/config.yaml`.
