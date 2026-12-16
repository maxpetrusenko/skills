"""Copy-and-modify test loader for anthropic-codesignal-practice tasks.

Drop into a new task's test_*.py before the task's own tests. It loads
plan_step (or any callable) from solution.py by default, or from
reference_solution.py when PRACTICE_USE_REFERENCE=1 is set.

For single-file tasks, `load_class` returning getattr(module, class_name)
is the older pack convention; load_callable works for both.
"""

import os
import sys
import importlib.util
from pathlib import Path

_TASK_DIR = str(Path(__file__).parent)
if _TASK_DIR not in sys.path:
    sys.path.insert(0, _TASK_DIR)      # required BEFORE importing shared modules

# from api import KvEngineView, PrefillOp, Request, StepPlan  # uncomment if the task ships api.py


def load_callable(name):
    filename = "reference_solution.py" if os.getenv("PRACTICE_USE_REFERENCE") else "solution.py"
    path = Path(__file__).with_name(filename)
    spec = importlib.util.spec_from_file_location(f"{path.parent.name}_{filename}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, name)


plan_step = load_callable("plan_step")
