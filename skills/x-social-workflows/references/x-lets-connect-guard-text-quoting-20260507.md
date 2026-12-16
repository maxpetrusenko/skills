# X lets-connect guard text quoting pitfall (2026-05-07)

## Context

In the scheduled `@maxsagent` lets-connect one-target browser lane, the agent selected a fresh target and drafted:

> ERA wallet signing clarity is a sharp angle. Let's connect.

The mandatory guard commands were hand-built in shell. A quoting mistake corrupted the reply text passed to the guards into `Let\u001fs connect.`. The guards returned `allowed: true` for the malformed string and `x_post_guard.py attempt` recorded an attempted guard row. The agent correctly stopped before browser typing/submission, logged continuity rows, and cleaned up the browser.

## Reusable lesson

For public-write X lanes, never rely on ad-hoc shell quoting for reply text that contains apostrophes, smart quotes, emojis, or other punctuation. Build guard invocations from Python `subprocess` argument lists or JSON-safe env vars, then compare the exact candidate reply string before any guard or `x_post_guard.py attempt`.

## Safer pattern

```python
import json, subprocess

reply_text = "ERA wallet signing clarity is a sharp angle. Let's connect."
assert reply_text.endswith("Let's connect.")
assert "\x1f" not in reply_text

cmd = [
    "python3", f"{HOME}/.hermes/scripts/x_reply_preflight.py",
    "--target-url", target_url,
    "--reply-text", reply_text,
    "--lane", "lets-connect",
    "--max-age-hours", "2",
    "--check-live-replies",
    "--allow-networking-copy",
]
out = subprocess.check_output(cmd, text=True)
data = json.loads(out)
assert data.get("allowed") is True
```

## Stop condition

If the exact reply text differs between draft, guard command, visible composer, and intended final copy, stop. Do not type, submit, follow, or continue to another target in the same run. Log `blocker_layer=pre_submit_guard_reply_text_mismatch` or `pre_submit_guard_reply_text_malformed` with `x_continuity.py`.
