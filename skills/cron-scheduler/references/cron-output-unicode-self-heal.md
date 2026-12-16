# Cron output Unicode self-heal

Use when a cron job is blocked before agent execution with an injection-scanner message like:

- `Blocked: prompt contains invisible unicode U+200B (possible injection)`

## Pattern

1. Treat it as an assembled-prompt/content hygiene failure, not necessarily a malicious prompt.
2. Check both the static job prompt/skills and the pre-run script output. If static JSON has no invisible chars, the culprit is usually fetched/runtime content from RSS, social feeds, HTML, or CLI output.
3. Patch the pre-run script at the boundary where external text enters or where final text is printed. Prefer a small sanitizer for Unicode format characters:

```python
import unicodedata

def clean_text(text: str) -> str:
    if not text:
        return ""
    return "".join(ch for ch in str(text) if unicodedata.category(ch) != "Cf")
```

Apply it to fetched page/feed text, CLI output, error summaries, and final printed fields that become cron context.

## Verification

Run three checks before declaring the repair done:

```bash
python3 -m py_compile ~/.hermes/scripts/<script>.py
python3 - <<'PY'
import importlib.util, pathlib, unicodedata
p = pathlib.Path.home()/'.hermes/scripts/<script>.py'
spec = importlib.util.spec_from_file_location('mod', p)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print(any(unicodedata.category(ch) == 'Cf' for ch in m.clean_text('safe\u200btext\ufeff')))
PY
python3 ~/.hermes/scripts/<script>.py | python3 -c 'import sys,unicodedata; s=sys.stdin.read(); print("has_cf", any(unicodedata.category(ch)=="Cf" for ch in s)); print(s[:800])'
```

## State-ledger pitfall

Some digest scripts update their `seen`/dedupe ledger while generating context. A manual diagnostic run can therefore mark missed items as seen before the repaired cron runs. If that happened:

1. Back up the ledger first.
2. Remove only the IDs from the failed window that were marked seen by the diagnostic/manual run.
3. Re-simulate output without mutating state and confirm `has_cf=False` plus nonzero new items when expected.

## Scheduler pitfall

`hermes cron run <id>` queues the job for the next scheduler tick; it may not execute while the current cron job is still running. If status still shows the old `last_error` immediately after queueing, report it as queued/pending, not as a failed repair. Verify the next output file after the current sweep exits.