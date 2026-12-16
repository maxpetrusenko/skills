# Walking skeleton recipe: Tantra Hermes reply agent

Session: 2026-08-11. Repo: `tantraStudio`. Task: Phase 0 design + walking skeleton for a Hermes-controlled WhatsApp reply agent.

## What the session produced

```
docs/plans/plan-hermes-controlled-reply-agent.md
scripts/hermes-reply-agent/agent.py
scripts/hermes-reply-agent/README.md
scripts/hermes-reply-agent/smoke_test.py
```

Commit: `479e4d0 feat(hermes-reply-agent): Phase 0 walking skeleton - design doc + dry-run harness + smoke test`

## Key patterns established

### 1. Python harness entry point (agent.py)

Follows the `src/concierge.js` + `src/agent.js` + `docs/evals/run_evals.py` pattern triplet.

**Core dataclasses:**
```python
@dataclass
class EvalResult:
    passed: bool
    scores: dict
    hard_fail_substrings: list = field(default_factory=list)
    must_contain_missing: list = field(default_factory=list)
    must_avoid_hit: list = field(default_factory=list)
    judge_error: Optional[str] = None

@dataclass
class PolicyDecision:
    action: str  # "silence" | "send" | "allow"
    reason: str
    reply: Optional[str] = None

@dataclass
class AgentResult:
    reply: str
    eval_pass: bool
    eval_scores: dict
    policy_decision: Optional[PolicyDecision]
    mode: str
    error: Optional[str] = None
```

**Entry function:**
```python
def hermes_reply_agent(input_text, thread_id=None, phone="", name="", mode="dry-run") -> AgentResult:
    thread_context = read_store_context(thread_id) if thread_id else {}
    policy = check_policy_gate(phone, name, input_text)
    if policy.action == "silence":
        return AgentResult(reply="", eval_pass=True, ...)
    if policy.action == "send":
        return surface_draft(policy.reply, EvalResult(passed=True, scores={"policy":"fixed_reply"}), policy, mode)
    reply = generate_reply(input_text, thread_context, sender={"phone":phone,"name":name})
    eval_result = run_eval_gate(reply, input_text=input_text)
    return surface_draft(reply, eval_result, policy, mode)
```

**Key conventions:**
- `DEEPSEEK_API_KEY` from `os.environ` only — never hardcoded
- `MODE=dry-run|approval|auto-send` env + CLI flag
- Policy gate: `silence`/`send` return early, no LLM call
- `generate_reply`: falls back to second call with "never empty" nudge if first fails; returns `"[no reply generated — provider unavailable]"` if both fail

### 2. Multi-line JSON from subprocess — forward accumulation

The main result JSON is multi-line formatted. Log-line JSON is single-line. Reverse scan fails because the first complete object found may be the log-line.

**Correct:**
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
                continue
    raise ValueError(...)
```

### 3. Policy gate Python port

```python
INDONESIAN_NAME_RE = r"(^|\s)(i\s+)?(wayan|made|putu|ketut|nyoman|...)"
BALINESE_MARKERS = ["kenken", "tiang", "suksma", "nyen", "dija", ...]
INDO_MARKERS = ["saya", "mau", "booking", "pijat", ...]
EXPAT_NO_BOOKING_REPLY = "Thanks for reaching out — we're not taking new bookings in Bali right now..."
BALINESE_REDIRECT_REPLY = "We're not able to help in Balinese..."

def detect_name_kind(name) -> str:
    return "indonesian" if re.search(INDONESIAN_NAME_RE, name or "", re.IGNORECASE) else "other"

def detect_language(text) -> str:
    bali = sum(1 for m in BALINESE_MARKERS if m in text.lower())
    indo = sum(1 for m in INDO_MARKERS if m in text.lower())
    if bali >= 2: return "balinese"
    if indo >= 2: return "indonesian"
    return "unknown"

def check_policy_gate(phone, name, text) -> PolicyDecision:
    is_plus62 = phone.startswith("+62") or (phone.startswith("62") and len(phone) > 2)
    name_kind = detect_name_kind(name)
    lang = detect_language(text)
    if lang == "balinese":
        if is_plus62 and name_kind == "indonesian": return PolicyDecision("silence", "bali_indonesian_balinese")
        return PolicyDecision("send", "balinese_redirect", BALINESE_REDIRECT_REPLY)
    if is_plus62:
        if name_kind == "indonesian": return PolicyDecision("silence", "bali_indonesian_hard_block")
        return PolicyDecision("send", "bali_expat_no_booking", EXPAT_NO_BOOKING_REPLY)
    return PolicyDecision("allow", "client_lane")
```

### 4. Eval gate

Mirrors `docs/evals/run_evals.py`:
- Hard-fail substrings: code fences, AI boilerplate (`"I'm an AI"`, `"As an AI"`)
- Must-contain / must-avoid checks
- LLM judge: `call_deepseek()` with rubric-prompt → JSON scores
- `passed = not hard_fails and not must_contain_missing and not must_avoid_hit and no judge_error`

### 5. Smoke test with FAKE key

```python
def run_agent(input_text, phone="", name="", extra_env=None):
    env = {**os.environ, "DEEPSEEK_API_KEY": "FAKE_KEY_FOR_SMOKE_TEST_12345", "AGENT_MODE": "dry-run"}
    if extra_env: env.update(extra_env)
    r = subprocess.run([sys.executable, str(AGENT_PY), "--input", input_text, "--phone", phone, "--name", name, "--mode", "dry-run"], capture_output=True, text=True, env=env)
    return r.stdout + r.stderr, r.returncode
```

Test order: silence → expat → Balinese → international → fake key → no golden → no secrets.

### 6. Stage only owned files

```bash
git add docs/plans/plan-hermes-controlled-reply-agent.md \
       scripts/hermes-reply-agent/agent.py \
       scripts/hermes-reply-agent/README.md \
       scripts/hermes-reply-agent/smoke_test.py
git commit -m "feat(hermes-reply-agent): Phase 0 walking skeleton..."
# git pull --rebase only if working tree clean
git push
```

### 7. Smoke test results (9/9 passed)

```
agent runs without crash         ✓
mode is 'dry-run'               ✓
eval gate with fake key         ✓ (provider_unavailable, eval_pass=False)
policy gate: silence            ✓ (+62 Indonesian name → action=silence)
policy gate: expat             ✓ (+62 → action=send, non-empty reply)
policy gate: Balinese          ✓ (English redirect)
policy gate: client lane        ✓ (action=allow)
eval gate missing golden        ✓ (graceful fallback)
no real sends / no secrets      ✓
```
