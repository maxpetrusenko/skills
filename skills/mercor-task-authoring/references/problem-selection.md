# Problem selection and the calibration record

## What makes a candidate hard enough

Reviewers want a run where the model has to hold several invariants at once and still ends up
partial. Screen for:

- **One symptom, many hidden cases.** The author writes the symptom; the cases behind it are
  invisible unless someone enumerates them. A bug that shows itself in one assertion is a demo.
- **Cross-cutting invariants.** Storage plus scheduling, timezone/DST boundaries, ordering under
  delay, callback or reschedule accounting, data preserved across a rebuild. These need reading
  three modules and reasoning about interaction, which is exactly where a strong model thins out.
- **Date- or clock-dependent behaviour.** A case that only fails on a gap day or after a stall
  cannot be stumbled into; it has to be reasoned about.
- **A fix that touches more than one layer.** A patch confined to one function is a hint the
  problem is too small.

Reject:
- Behaviour spelled out in the docs or announced by a warning at runtime — the model just reads it.
- Single-file type errors, typos, off-by-one bugs with one failing assertion.
- Anything where the repo has no test infrastructure, so the author has to invent the whole
  verification story.

## Pristine-environment recipe

```bash
python3 -m venv .venv
.venv/bin/pip -q install <lib>              # or: pip install -e .
.venv/bin/python -c "import <lib>; print(<lib>.__version__)"
git clone --depth 1 <repo> pinned && cd pinned && git log -1 --format="%h %ci %s"
```

Keep the harness in the parent directory so the pinned checkout stays clean and the commit hash is
what the card will cite.

## Calibration record per candidate

Keep this table in a scratch file and add a row per candidate; it is the evidence for discarding or
keeping, and reviewers ask for the final one anyway.

| candidate | pristine cases failing | model run wall clock | after-run cases passing | verdict |
| --- | --- | --- | --- | --- |
| short slug | n of N (guards pass) | m:ss | n of N | dead / viable |

Discard rule: all cases green, or green within minutes of starting, is dead. Restore the checkout
and the venv to pristine before logging the discard.

## Repo screening that costs nothing

- The library must be installable and testable in under a minute (`pip install`, no service
  dependencies) — otherwise every calibration run is dominated by setup.
- Prefer libraries with an existing test suite: the harness can then mirror an idiom the repo
already uses instead of inventing one.
- Check the scale class before investing: a product with a pricing page or paying customers forces
  the enterprise type, so a personal-scale repo is the wrong pick for that slot even if the bug is
  better.
