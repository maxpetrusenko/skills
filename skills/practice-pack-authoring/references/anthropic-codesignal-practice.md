# anthropic-codesignal-practice pack format

Location: `/Users/maxpetrusenko/Desktop/anthropic-codesignal-practice` (NOT a git repo).
Runbook: `source .venv/bin/activate` then `python -m pytest` from the pack root.

## Layout
- `pytest.ini`: `python_files = test_*.py`, `addopts = -q`
- Tasks: `task01_timestamp_kv_store`, `task02_bank_ledger`, `task03_log_aggregator`,
  `task04_document_index`, `task05_inventory_reports`, `task06_llm_eval_harness`,
  `task07_kv_engine_scheduler` (task07 also ships a shared `api.py`)
- Each task: `README.md`, `solution.py`, `reference_solution.py`, `test_*.py`
- Root `README.md` has an "Order" list that must be kept in sync when adding a task.

## Loader pattern
Single-file tasks use `load_class(class_name)`; multi-file tasks need a sys.path insert
so the shared module imports resolve:

```python
import os, sys, importlib.util
from pathlib import Path

_TASK_DIR = str(Path(__file__).parent)
if _TASK_DIR not in sys.path:
    sys.path.insert(0, _TASK_DIR)      # required BEFORE `from api import ...`

def load_callable(name):
    filename = "reference_solution.py" if os.getenv("PRACTICE_USE_REFERENCE") else "solution.py"
    path = Path(__file__).with_name(filename)
    spec = importlib.util.spec_from_file_location(f"{path.parent.name}_{filename}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, name)
```

Copy-and-modify version lives at templates/test_loader.py.

## Conventions
- READMEs are terse, progressive `## Level N` sections; Level 3b style = capstone detail.
- `solution.py` is intentionally buggy/incomplete; `reference_solution.py` is clean.
- Verification: `PRACTICE_USE_REFERENCE=1 pytest` -> all green; default `pytest` -> fails
  only on the intended gaps/bugs.
- Target pace in root README: 45-75 min per task.

## task07 example (KV engine scheduler)
- `api.py`: dataclasses `Request(id, prompt_len, prefill_remaining, kv=0)`,
  `PrefillOp(id, tokens)`, `StepPlan(preempt, decode, prefill)` (list fields with
  `field(default_factory=list)`), `KvEngineView(kv_capacity, max_work, admitted, waiting)`
  — non-default fields must precede defaulted ones.
- Two planted bugs: `victim = admitted.pop` (missing parens -> AttributeError
  "'builtin_function_or_method' object has no attribute 'id'") and duplicate
  `plan.decode` / `work_used` overwrites from stale `view.admitted` (includes victim).
- 15 tests trace the worked example (max_work=10, kv_capacity=6; A 2/2, B 4/2, C 2/2)
  plus edge cases: empty view, exact-fit at capacity, kv/work budget breaks, decode
  growth against both budgets, LIFO multi-victim preemption, victim-not-decoded,
  victim-skips-prefill, `prefill_remaining` semantics (resumed request: prompt_len=4,
  prefill_remaining=5).
- Whole-plan assertions work because StepPlan/PrefillOp are dataclasses:
  `assert plan_step(view) == StepPlan(preempt=["B"], decode=["A"], prefill=[PrefillOp(id="C", tokens=2)])`.
