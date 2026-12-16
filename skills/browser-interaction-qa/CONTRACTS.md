# CONTRACTS — browser-interaction-qa (shared spec for parallel builders)

Repo root: `/Users/maxpetrusenko/.hermes/skills/software-development/browser-interaction-qa`
Python: use the venv at `<root>/.venv/bin/python` (playwright, selenium, websocket-client, numpy, pytest installed).
Node: `node` (v26) + `npm` available. Do NOT install browsers; use the system Google Chrome via
`channel="chrome"` (Playwright) or `executablePath="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"` (Puppeteer/CDP).

Everything runs against a LOCAL test app on http://127.0.0.1:8811. Never drive third-party sites.

## 1. Test app (owned by builder APP)

`scripts/app/index.html`, `scripts/app/page2.html`, optional `scripts/app/vendor/react-umd.js` + `react-dom-umd.js`,
served by `scripts/app/serve.py` (`<venv>/python scripts/app/serve.py [--port 8811]`, prints `SERVING <url>`).

Required DOM ids on `index.html` (stable, used by every runner):

| id | element | purpose |
|---|---|---|
| `txt-plain` | `<input type=text>` | plain single-line |
| `txt-area` | `<textarea rows=10>` | multiline |
| `txt-rich` | `<div contenteditable=true>` | rich / contenteditable |
| `txt-react` | `<input>` | React-controlled (value bound to state; must reset DOM value from state on every input) |
| `txt-autocomplete` | `<input>` | typing shows a suggestion list `#ac-list li` filtered by prefix, click selects |
| `form-long` | `<form>` containing inputs `f1`..`f10` | long form |
| `doc` | `<div>` ~6000px tall scrollable content | long document for scrolling |
| `link-page2` | `<a href="/page2.html">` | navigation |

Instrumentation the app MUST provide (this is the measurement substrate):

```js
window.__events = [];        // every key/mouse/scroll/input event on the page
window.__reset();            // clears __events, all field values, and t0
window.__snapshot();         // returns {events, t0, values:{id:value,...}}
```

Each pushed event: `{t, type, key, data, target, isTrusted, value, x, y, dy}` where
`t = performance.now() - t0` (ms, float), `type` is the raw DOM type (`keydown`, `keyup`, `keypress`,
`beforeinput`, `input`, `paste`, `mousemove`, `wheel`, `scroll`, `click`), `target` = `id` or tag name,
`value` = current field value (only for input-ish events, truncated to 20k chars), `isTrusted` = `e.isTrusted`.
Listen in the CAPTURE phase on `document` so nothing is missed. Do NOT preventDefault anything.
`mousemove` must be throttled (record at most 1 per 16ms) to keep logs small.

Also expose on the page: `window.__setTarget(id)` (focus a field) and `window.__typeProbeOk` (true).

## 2. Human behaviour model (owned by builder MODEL)

`scripts/human_model.py` — pure Python, numpy only, seeded and deterministic.

```python
@dataclass
class Step:
    kind: str          # "char" | "backspace" | "pause" | "key"
    char: str | None   # character to insert (kind == "char")
    key: str | None    # named key for kind in {"backspace","key"} e.g. "Backspace", "ArrowLeft"
    delay_ms: float    # sleep BEFORE this step
    hold_ms: float     # keydown -> keyup duration for this step
    meta: dict         # free-form: {"error": bool, "boundary": "word|sentence|paragraph|think", "burst": int}

@dataclass
class TypingPlan:
    steps: list[Step]
    target_text: str      # text typed WITHOUT the induced errors (the intended text)
    expected_text: str    # text that must exist in the field at the end (== target_text)
    profile: str
    mode: str
    seed: int
    def stats(self) -> dict

PROFILES: dict[str, dict]     # "careful", "hesitant", "rushed", "emphatic"
MODES: dict[str, dict]        # "copy", "compose", "edit", "form", "code", "docs"
def build_typing_plan(text, profile="careful", mode="compose", seed=1234,
                      inject_errors=True, typing_target=None) -> TypingPlan
def build_mouse_path(x0, y0, x1, y1, seed=1234, steps=None) -> list[tuple[float,float,float]]  # (x,y,delay_ms)
def build_scroll_plan(doc_height, viewport_height, mode="compose", seed=1234) -> list[dict]     # {"dy":float,"delay_ms":float,"pause_ms":float}
```

`stats()` must return at least: `{"planned_duration_ms", "planned_wpm", "iki_mean_ms", "iki_sd_ms",
"chars", "backspaces", "errors_injected", "corrections", "pauses": {"think":n,"sentence":n,"word":n,"paragraph":n}, "kspc"}`.

Grounding (from Dhakal et al., CHI 2018, 136M keystrokes; put the numbers in the docstring, no magic constants):
average 51.56 WPM (SD 20.20), mean inter-key interval 238.66 ms (SD 111.60, right-skewed, CV .47),
keypress hold 116.25 ms (SD 23.88), uncorrected error 1.17 %, error-correction keystrokes 6.31 % of all
keystrokes, KSPC 1.17, rollover (next keydown before previous keyup) 25 % of bigrams for the whole sample,
fast typists 89.56 WPM / IKI 121.70 ms / 3.40 % correction, slow typists ~26 WPM / IKI > 480 ms.
Model IKI as lognormal (mu from WPM, sigma from CV), add word/sentence/paragraph and "thinking" pauses,
inject adjacent-key substitution typos then backspace corrections, occasionally leave an error and fix it
many characters later, and support rollover by emitting `hold_ms` long enough to overlap the next step.

## 3. Runners (owned by DRIVER builders)

`scripts/runners/run_<tool>.py` (or `.mjs`). Each runner:
- CLI: `--profile careful --mode compose --target txt-area --seed 42 --text-file <path> [--headful] [--out DIR]`
- types `text` into the target using the plan from `human_model.build_typing_plan(...)`
- captures `window.__snapshot()` afterwards
- writes ONE result JSON to `bench/results/<runner>__<profile>__<mode>[__<target>].json` using
  `scripts/runners/common.py::write_result(...)` and returns exit code 0 only on a completed run.
- must ALSO produce a screenshot `<same-name>.png` when the tool supports screenshots (CDP/Playwright/
  Puppeteer/Selenium do; rrweb does not — it writes a replay trace instead).
- Never raise on a tool limitation: record `"status": "unsupported"` + `"notes": [...]`, exit 0.

`scripts/runners/common.py` (already written, do not modify) provides: `start_app_server`, `CHROME`,
`levenshtein`, `iki_stats`, `summarize(events, expected_text, t0_perf, wall_s)`, `write_result`,
`result_path`, `TEXT_SAMPLE` loading, `aggregate_events`.

## 4. Result schema (exact)

```json
{"runner":"playwright","profile":"careful","mode":"compose","target":"txt-area","seed":42,
 "status":"ok|unsupported|failed",
 "planned":{"planned_wpm":..,"planned_duration_ms":..,"iki_mean_ms":..,"iki_sd_ms":..,"chars":..,
            "backspaces":..,"errors_injected":..,"corrections":..,"kspc":..,"pauses":{...}},
 "measured":{"wall_s":..,"achieved_wpm":..,"iki_mean_ms":..,"iki_sd_ms":..,"iki_p95_ms":..,
             "sched_vs_actual_ms":..,"steps":..,"steps_per_s":..},
 "page":{"events":..,"keydown":..,"keyup":..,"keypress":..,"beforeinput":..,"input":..,"paste":..,
         "isTrusted_true":..,"isTrusted_false":..,"paste_events":..,"final_text":"...",
         "exact_match":true,"levenshtein":0,"value_len":..},
 "artifacts":{"screenshot":"..","trace":"..","events_json":".."},
 "notes":["..."]}
```

## 5. Report (owned by builder REPORT)

`scripts/bench_report.py` reads all `bench/results/*.json` and writes
`bench/results/COMPARISON.md` (markdown matrix: runner × criterion with the raw numbers) and
`bench/results/comparison.csv`. Weighted scoring per the user's matrix: reliability 25, writing
scenarios 20, browser/UI compatibility 15, navigation+mouse 10, agent integration 10,
reproducibility 10, maintenance 10. Any criterion not exercised must be marked `UNTESTED` — never
invent a score for it.

## 6. Rules

- No third-party sites. No "hide from detection" logic of any kind — this is QA/eval tooling; the
  skill must state it explicitly.
- Everything reproducible from a seed. Synthetic sessions must be labelled as synthetic in output.
- Verify by running. A claim without pasted tool output is not a result.
