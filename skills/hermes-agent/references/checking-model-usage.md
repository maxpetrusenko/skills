# Checking Model Usage in Observability Events

Hermes records detailed observability events for agent runs, including model usage information. This guide explains how to check which models were actually used in past sessions.

## Event Log Location

Observability events are stored in:
```
~/manager/observability/events/
```

Files are named by date: `YYYY-MM-DD.jsonl`

## Checking for Specific Model Usage

To check for GPT-5.5 or other specific model usage:

```bash
# Search all event files for a model pattern
grep -h "gpt-5.5" ~/manager/observability/events/*.jsonl

# Or use jq for structured parsing (if available)
# jq -r '.model' ~/manager/observability/events/*.jsonl | sort | uniq -c
```

## Common Model Name Patterns

In observability events, you may see these model name formats:

- `gpt-5` - Often used instead of `gpt-5.5` (base model name without variant)
- `gpt-5.5` - Full variant specification
- `mini+gpt-5.5` - Fallback or supplemental usage (MiniMax + GPT-5.5)
- `gpt-5+mini/gemini-3-flash-preview` - Complex fallback chains
- `mini` - Pure fallback model usage

## Understanding Usage Discrepancies

If you observe fewer `gpt-5.5` events than expected:

1. **Logging inconsistency**: Some events may log `gpt-5` instead of `gpt-5.5`
2. **Fallback activation**: When primary model encounters issues (quota, latency, auth), fallback to MiniMax/NVIDIA occurs
3. **Auxiliary tasks**: Vision, compression, or session_search tasks may use different providers
4. **Hybrid usage**: Some tasks use multiple models in sequence

## Quick Verification Command

```bash
# Count events by model type
for file in ~/manager/observability/events/*.jsonl; do
  if [ -f "$file" ]; then
    echo "=== $file ==="
    grep -h '"model"' "$file" | sed 's/.*"model": "\([^"]*\)".*/\1/' | sort | uniq -c
  fi
done
```

## Related Files

- `~/manager/observability/events/README.md` - Event log format specification
- `~/manager/observability/README.md` - Overview of observability system
- `~/brain/shared/ops/agent-fleet-ops.md` - Fleet model configuration and fallback chains