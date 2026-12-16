# No-API SkillOpt Eval + Review Dashboard Harness

Session-derived pattern for turning a bare SkillOpt install into something reviewable before real datasets/API credentials exist.

## When to use

Use this when SkillOpt is installed but `skillopt-eval` “should work” and does not, or Max asks for evals/validations plus a clickable review URL.

## Durable lesson

SkillOpt install success is not evaluation readiness. The public repo can load and run, but default eval configs may point at non-shipped dataset paths, and non-empty evals call a target model backend. Build a no-API harness first so the user can inspect proof and templates without waiting on credentials/data.

## Minimal harness components

Create a harness root such as `~/.hermes/skillopt-evals/` with:

- `datasets/empty_split/{train,val,test}/items.json` containing `[]`
- `datasets/searchqa_template/{train,val,test}/items.json` with one or more tiny SearchQA-shaped fixtures
- `skills/smoke_skill.md`
- `scripts/run_validations.py`
- `reports/latest.json`
- `app/index.html`, `app/report.json`, and optionally `app/report-inline.js`

## Validations worth running

1. File/path existence for source, venv, wrappers, config, harness fixtures.
2. Repo HEAD readback.
3. Python import probes for `skillopt`, the target adapter, and `skillopt.evaluation.gate`.
4. `skillopt-train --help` and `skillopt-eval --help` wrapper probes.
5. Empty `skillopt-eval` using `--split_dir` pointed at the empty split. This exercises CLI/config/adapter/output without model calls.
6. Mocked non-empty adapter eval in-process by monkeypatching the imported rollout module's `chat_target` and clearing the output directory first so resume state cannot hide stale predictions.
7. `evaluate_gate(...)` deterministic validation-gate probe.
8. Expected-failure probe for the repo default dataset path, recorded as a passing diagnostic if the failure proves the missing split path.
9. WebUI dependency/status probe: the repo web UI may be Gradio, not React, and may require optional extras.

## SearchQA split/schema reminder

Split directory must be:

```text
split_dir/
  train/items.json
  val/items.json
  test/items.json
```

Item shape:

```json
{
  "id": "unique-id",
  "question": "question text",
  "context": "[DOC] relevant passage",
  "answers": ["expected answer"]
}
```

CLI split aliases:

- `train` -> `train/`
- `valid_seen` -> `val/`
- `valid_unseen` -> `test/`
- `all` -> train + val + test

## Dashboard pattern

A static React-style dashboard is usually enough and easier to expose than the repo WebUI:

- Serve `app/` with `python3 -m http.server --bind 127.0.0.1 <port>`.
- Include links to raw report, README, validation runner, and template JSONs.
- Prefer embedding `window.SKILLOPT_REPORT` via `report-inline.js` as a fallback, then fetch `report.json`; this avoids review pages stuck on “Loading report.json…” when browser/CORS/cache behavior is weird.
- Verify the public URL in a browser and by fetching exact artifact paths, not just `/`.

## Pitfalls

- Do not mark a default eval failure as install failure until the exact layer is probed: wrappers, imports, config, split path, backend credentials.
- Clear mocked eval output directories before reruns; SkillOpt rollout can resume from existing `results.jsonl`, which may preserve stale predictions and make a fixed mock still appear wrong.
- Avoid claiming the repo has a React dashboard if it only ships a Gradio WebUI. Build a small static review app when Max asks for a clickable URL.
- The actionable artifact is the validation report plus templates, not a story about what would work later.
