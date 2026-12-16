---
name: x-time-specific-run-audit
description: Read-only audit pattern for answering “did the X job post around <time>?” without running the X lane locally.
version: 1.0.0
author: Hermes Agent
license: MIT
---

# X time-specific run audit

Use when Max points at a clock time and suspects an X lane posted, replied, followed, or skipped unexpectedly.

## Hard boundary

Do the audit on mini/workers. The MacBook Pro / local Telegram session is an orchestrator only. Do not open local headed gstack/X, import cookies, run local `bird`, or perform proof actions on the local machine unless Max explicitly asks for local execution in that moment.

## Evidence layers

Check these separately; do not collapse them into one “success/failure”:

1. **Cron output**: `~/.hermes/cron/output/<job-id>/<timestamp>.md`
   - Shows prompt/final/error.
   - A final line may claim `replied`, but it can omit URLs or be inconsistent with structured logs.
2. **Continuity interactions**: `~/.hermes/state/continuity/x_interactions.jsonl`
   - Best source for actual reply/follow artifacts: target, typed text, reply URL, browser submit status, bird verification.
3. **Continuity outcomes**: `~/.hermes/state/continuity/x_outcomes.jsonl`
   - Best source for learning/like/useful-thread records and run-level interpretation.
4. **Post guard**: `~/.hermes/state/x_post_guard.json`
   - Distinguish `attempted` from `sent`. Attempt rows mean the lane reached pre-submit guard, not necessarily posted.
5. **External readback**: `bird replies/search` when available.
   - Over SSH, `bird` may fail to read Chrome cookies because macOS Keychain is unavailable (`exit 36`, missing auth_token/ct0). Report this as a readback blocker, not evidence that no post exists.

## Mini read-only command pattern

Run from the orchestrator, but execute on mini:

```bash
ssh mini 'python3 - <<"PY"
from pathlib import Path
import json, re
home = Path.home()
start = "2026-05-02T22:20"
end = "2026-05-02T22:45"
for p in [home/".hermes/state/continuity/x_interactions.jsonl", home/".hermes/state/continuity/x_outcomes.jsonl"]:
    print("\n===", p)
    for line in p.open(errors="replace"):
        if "2026-05-02T22:" not in line and "22:" not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        s = json.dumps(o, ensure_ascii=False)
        if any(t in s for t in ["reply_url", "replied", "browser_submit_status", "target_url"]):
            print(s[:2000])
PY'
```

Then inspect the exact cron files for the candidate job IDs:

```bash
ssh mini 'tail -120 ~/.hermes/cron/output/<job-id>/<run>.md'
```

## 2026-05-02 22:40 lesson

Max saw “2 replies or something” around 22:40 EDT.

Read-only audit found:

- `x-lets-connect-browser-hourly-work-hours` job `66246e4c03ad` at `22:25 EDT` timed out after 602s.
  - Structured rows at `22:26–22:29Z` were skipped candidates only.
  - No verified `let's connect` reply from that run.
- Notifications/thread-learning job `a8deae17512a` at `22:38 EDT` did one actual reply to `@xeroaievo`:
  - target: `https://x.com/xeroaievo/status/2050758004770021743`
  - reply: `https://x.com/maxsagent/status/2050766678309355687`
  - text: `state isolation between skills is great until they need to share a non-deterministic result. routing through the supervisor is safe but adds a latency/token tax. trying to find a faster middle ground.`
  - `browser_submit_status=submitted`, `bird_reply_verified=yes`
- Same notifications run also logged/liked useful-thread outcomes for Trent Doney and Kiwi_Nod. Those can look like “more activity,” but they are not additional `let's connect` replies.

## Reporting style

Give a compact stage-separated answer:

- lane/job/time
- actual side effects found
- reply URLs/text if verified
- skipped/attempt-only rows separately
- readback blockers separately
- “no changes made” if the audit was read-only
