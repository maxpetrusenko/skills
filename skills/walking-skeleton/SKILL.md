---
name: walking-skeleton
description: "Phase 0 walking skeleton with design doc and smoke test."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [design, implementation, testing, dry-run, commit-conventions]
    related_skills: [software-development/writing-plans, software-development/proactive-skill-creation]
---

# Walking Skeleton Skill

## Overview

A walking skeleton is a minimal end-to-end implementation of a system — it proves the architecture works without building features. For a Hermes-controlled agent: Phase 0 = design doc + dry-run harness + passing smoke test.

## When to Use

Use when Max asks to "design Phase 0" or "build a walking skeleton" for a new system or agent that will be controlled by Hermes.

## Session Workflow

### Step 1: Read existing architecture first

Before designing anything, read the existing patterns in the repo:

```
src/concierge.js        — DeepSeek callDeepSeek() pattern
src/agent.js           — generateDraft() + provider fallback pattern
docs/evals/run_evals.py — call_model() + judge_reply() pattern
docs/evals/tantra-policy-gate.mjs — deterministic gate logic
docs/tantra-wa-auto-reply-draft.md — locked decisions
server.js              — api() handler route mirror rule
src/store.js           — Store class, context loading
docs/plans/*.md        — existing plan style (cite before writing new)
```

**Cite prior art explicitly in the design doc** — "mirrors X pattern from src/Y" rather than re-inventing.

### Step 2: Write Phase 0 design doc

Save to `docs/plans/plan-<name>.md`. Structure:

```markdown
## Source Input         — what was asked, constraints
## Prior Art (cite before reinventing)  ← always
## Problem Statement
## JTBD                 — who writes, who replies, what Hermes controls
## UX/Workflow Sketch   — with approval points table
## Risks & Open Questions
## Scoped Implementation Plan (Phase 0 only)
## File Inventory
```

**Key risks to call out:**
- Key handling: read from env only, never hardcode
- Rate limits: unknown, plan for backoff
- Where Hermes runs vs Contabo backend
- `server.js` api() mirror rule for any new routes

### Step 3: Build walking skeleton

Create `scripts/<name>/`:

```
scripts/<name>/
  agent.py         — core harness with 4-5 tool functions
  README.md       — Hermes tool contract + deploy guide
  smoke_test.py   — dry-run smoke test with FAKE key
```

**Harness conventions (Python):**
- Entry: `def hermes_<name>(input_text, thread_id=None, phone="", name="", mode="dry-run") -> Result`
- `DEEPSEEK_API_KEY` from `os.environ` only
- `MODE=dry-run|approval|auto-send` env + CLI flag
- Policy gate shortcut: `silence`/`send` actions return early, no LLM call
- Always return a result even with fake key (never crash)

**Key function pattern (mirrors src/concierge.js + src/agent.js):**
```python
@dataclass
class EvalResult:
    passed: bool
    scores: dict
    hard_fail_substrings: list = field(default_factory=list)
    ...

def hermes_reply_agent(input_text, thread_id=None, phone="", name="", mode="dry-run") -> AgentResult:
    thread_context = read_store_context(thread_id)   # Tool 1
    policy = check_policy_gate(phone, name, text)   # Tool 2
    if policy.action in ("silence", "send"):
        return surface_draft(policy.reply, eval_result, policy, mode)
    reply = generate_reply(input_text, ...)          # Tool 3
    eval_result = run_eval_gate(reply, ...)          # Tool 4
    return surface_draft(reply, eval_result, policy, mode)
```

### Step 4: Write smoke test

**Critical pattern — multi-line JSON from subprocess output:**

The `agent.py --main--` emits a formatted multi-line JSON object. `smoke_test.py` runs it via `subprocess.run(capture_output=True)` and parses the result.

**Multi-line JSON parsing — forward accumulation (correct):**
```python
def load_json_output(stdout: str) -> dict:
    lines = stdout.strip().split("\n")
    for start in range(len(lines)):
        if not lines[start].strip().startswith("{"):
            continue
        for end in range(start + 1, len(lines) + 1):
            candidate = "\n".join(lines[start:end])
            try:
                obj = json.loads(candidate)
                if isinstance(obj, dict) and "eval_pass" in obj and "mode" in obj:
                    return obj
            except json.JSONDecodeError:
                continue  # extend range
    raise ValueError("No AgentResult JSON found...")
```

**Why reverse-scan fails:** reversing splits the JSON across lines and the first complete object found may be a log-line rather than the main result. Forward accumulation from each `{` start is correct.

**Smoke test categories:**
1. Agent runs without crash (`returncode == 0`)
2. Mode is `dry-run`
3. Policy gate: `silence` (+62 Indonesian name) → `action == "silence"`, empty reply
4. Policy gate: expat (+62 non-Indonesian) → `action == "send"`, non-empty reply
5. Policy gate: Balinese → English redirect
6. Policy gate: international → `action == "allow"` (LLM)
7. Eval gate graceful with fake key (`provider_unavailable`, `eval_pass=False`)
8. No golden.json → graceful fallback
9. No secrets/leaks in stdout

**FAKE key env:**
```python
env = {**os.environ, "DEEPSEEK_API_KEY": "FAKE_KEY_FOR_SMOKE_TEST_12345", "AGENT_MODE": "dry-run"}
r = subprocess.run([sys.executable, str(AGENT_PY), "--input", "hi", ...], capture_output=True, text=True, env=env)
```

### Step 5: Stage only owned files

```bash
git add docs/plans/plan-<name>.md \
       scripts/<name>/agent.py \
       scripts/<name>/README.md \
       scripts/<name>/smoke_test.py
git commit -m "feat(<name>): Phase 0 walking skeleton..."
git pull --rebase  # only if working tree clean
git push
```

**Never `git add -A`** — stage only the files this skeleton creates.

## Common Pitfalls

1. **Re-inventing existing patterns** — always read the prior art files before designing
2. **Multi-line JSON parsing with reverse scan** — use forward accumulation from `{` start
3. **Hardcoding secrets** — `DEEPSEEK_API_KEY` must come from `os.environ`
4. **`git add -A`** — stage only the 3-4 files this skeleton creates
5. **No smoke test** — always include a passing dry-run test with FAKE key before calling it done
6. **Forgetting `server.js` mirror rule** — any new `/api/*` route must be mirrored in `server.js` AND `app/api/*`
