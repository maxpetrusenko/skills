"""Hidden-case harness skeleton for a pre-work task.

Shape that works: ONE user-visible symptom, several hidden cases that all fail for that same
reason, and guards that must already pass on the pristine checkout. Every case prints PASS/FAIL so
a partial model run is visible at a glance, and the script exits non-zero until all cases hold.

Rules:
- Never edit this file to make a run look better; the cases are the task's definition.
- Guards prove the harness is honest: if a guard fails on pristine code, the harness is broken,
  not the library.
- Force the code path you are testing to actually execute (a code path the library handles
  natively passes without testing anything).
"""
import sys
import traceback

results = []


def check(name, fn):
    try:
        ok, detail = fn()
    except Exception as exc:  # a crash is a failed case, not a broken harness
        ok, detail = False, f"raised {type(exc).__name__}: {exc}"
        traceback.print_exc(limit=2)
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    return ok


def main() -> int:
    # --- arrange: fresh fixture, pinned dependency versions -------------------
    # arrange_fixture()

    # --- act: the single operation under test --------------------------------
    # run_subject()

    # --- hidden cases: all fail for the same symptom on pristine code --------
    check("case_1", lambda: (True, "detail"))
    check("case_2", lambda: (True, "detail"))

    # --- guards: must pass on the pristine checkout --------------------------
    check("[guard] control_path", lambda: (True, "detail"))

    hidden = [n for n, ok, _ in results if not ok and not n.startswith("[guard]")]
    broken_guards = [n for n, ok, _ in results if not ok and n.startswith("[guard]")]
    total = len([n for n, _, _ in results if not n.startswith("[guard]")])
    print(f"\n{total - len(hidden)}/{total} hidden cases hold; guards broken: {broken_guards}")
    return 0 if not hidden and not broken_guards else 1


if __name__ == "__main__":
    sys.exit(main())
