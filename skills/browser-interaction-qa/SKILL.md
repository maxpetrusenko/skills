---
name: browser-interaction-qa
description: "Use when testing how a UI handles realistic typing, edits, pauses, scrolling or mouse use. Seeded human-behaviour model plus measured tool comparison (Playwright, CDP, Selenium, Puppeteer, rrweb)."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [qa, browser-automation, typing, keystroke-dynamics, playwright, cdp, selenium, puppeteer, rrweb, accessibility-testing]
    related_skills: [dogfood, gstack-qa, requirements-ui-app-rater, logged-in-browser-automation]
---

# browser-interaction-qa

Test a browser surface the way a *human writing task* actually loads it: bursty cadence, thinking
pauses, typos that get corrected, caret jumps, scroll-and-read breaks, mouse travel. Then compare the
tools that can do it, with numbers instead of vibes.

Synthetic sessions produced by this skill are **labelled synthetic**. It is QA / accessibility /
agent-evaluation tooling — not a bot-detection-evasion kit and not a personality oracle.

## When to use

- "Test how this form handles slow and interrupted typing."
- "Evaluate our editor with multiple writing profiles." / "Does autosave survive pauses?"
- "Compare browser-interaction libraries for us." / "Which of Playwright/CDP/Selenium should drive this?"
- "Test typing corrections and autocomplete behaviour."
- "Evaluate navigation and scrolling under different task conditions."
- "Replay a consented usability-testing session." (rrweb lane)
- "Type this text like a human into a page we control." (annotator / form lanes)

Not for: defeating bot detection, spoofing activity on third-party platforms, monitoring evasion,
inferring a real person's emotional state from their typing.

## Fast path: "type this text"

When the job is simply *type this text into that field, like a person*, this is the command:

```bash
cd ~/.hermes/skills/software-development/browser-interaction-qa

# always look at the cost first (no browser launched)
.venv/bin/python scripts/type_text.py --text-file idea.txt --dry-run

# then type it, in a window you can watch
.venv/bin/python scripts/type_text.py \
    --url "https://example.test/annotator/task" --selector "#idea" \
    --text-file idea.txt --profile rushed --headful
```

Notes that save time:
- `--selector` optional: it types into whatever is focused, else the first visible field.
- `--profile rushed|careful|hesitant` sets the cadence; `--wpm N` overrides it; `--slow` x1.5.
- `--dry-run` prints chars, lines, wall-clock seconds and effective wpm before anything moves.
- Exit code 0 only when the field's final value equals the text exactly; otherwise 1 plus the first
  divergence. It never pastes and never uses `fill()`.
- Text can come from `--text`, `--text-file`, or stdin (pipe it in).
- Pointed at the bundled app (`127.0.0.1:8811`), it starts the server itself if nothing is listening.

## Layout

```
scripts/type_text.py       one-command "type this text into a page" lane (the fast path)
scripts/human_model.py     seeded behaviour model: profiles x activity modes -> step list
scripts/app/               local instrumented test app (inputs, textarea, contenteditable,
                           React-controlled field, autocomplete, long form, 6000px doc, page2)
scripts/runners/           one runner per candidate tool + common.py (metrics, results schema)
scripts/bench_matrix.sh    sequential matrix run (parallel runs distort timing fidelity)
scripts/bench_report.py    results -> comparison.csv, aggregates.json, tool-comparison.md
tests/                     unit tests (model) + real-Chrome integration tests
references/research.md     sources: CHI-18 keystroke numbers, pause research, tool docs
references/tool-comparison.md  AUTO-GENERATED measured matrix (never hand-edited)
bench/results/, bench/traces/  result jsons, event traces, screenshots, Playwright traces
CONTRACTS.md               the DOM/result contracts every runner implements
```

Python env: `.venv/bin/python` inside the skill dir (playwright, selenium, websocket-client, numpy, pytest).
Browsers: system Google Chrome via `channel="chrome"` / `executablePath`. Nothing is downloaded per run.

## Quick start

```bash
cd ~/.hermes/skills/software-development/browser-interaction-qa
.venv/bin/python scripts/app/serve.py --port 8811 &        # local instrumented app

# one realistic session: careful writer composing a paragraph into a textarea
.venv/bin/python scripts/runners/run_playwright.py \
  --profile careful --mode compose --target txt-area --seed 42 \
  --text-file scripts/app/bench_text.txt

# the same plan, judgement-free comparison across tools
bash scripts/bench_matrix.sh                               # ~20 min, sequential on purpose
.venv/bin/python scripts/bench_report.py                   # matrix + weighted scores
open references/tool-comparison.md
```

Visual monitoring (Max's preference): append `--headful` to any runner to watch the window type.

## Model: profiles x modes

Profiles are *writing scenarios*, calibrated to Dhakal et al., CHI 2018 (136M keystrokes;
`references/research.md` §2): 51.56 WPM mean, mean IKI 238.66 ms (SD 111.60, right-skewed), keypress
hold 116 ms, uncorrected error 1.17 %, correction keystrokes 6.31 %, KSPC 1.17, rollover 25 % of bigrams.

| Profile | Target WPM | Character |
|---|---:|---|
| `careful` | ~52 | consistent pace, few typos, word-local corrections, deliberate punctuation |
| `hesitant` | ~35 | short bursts, most thinking pauses, most revisions |
| `rushed` | ~92 | high variance, shorter pauses, more typos, more corrections |
| `emphatic` | ~78 | abrupt bursts, harder holds, irregular rhythm (a *style*, not an emotion reading) |

Modes change the *activity*, which is the part people skip and then wonder why the test feels fake:

| Mode | Behaviour |
|---|---|
| `copy` | near-zero thinking pauses, very regular, cheap errors |
| `compose` | highest thinking-pause rate, longest sentence/paragraph pauses, "searching for the next key" stalls |
| `edit` | caret navigation (arrows), clustered revisions, long-range fixes (8-40 chars back) |
| `form` | short fields, tabbing, no paragraph pauses |
| `code` | indent/punctuation pauses, low typo rate |
| `docs` | pairs with `build_scroll_plan` for read-then-write rhythm |

`build_typing_plan(text, profile, mode, seed)` returns a deterministic step list
(`char` / `backspace` / `key` / `pause`, each with `delay_ms` and `hold_ms`) plus
`expected_text == target_text` — injected typos are transient, so accuracy stays measurable.
`build_mouse_path()` gives Fitts-law Bezier travel with overshoot/jitter; `build_scroll_plan()` gives
wheel bursts with reading pauses and occasional scroll-back.

Every result records planned vs achieved: `planned_wpm`, `iki_mean_ms`, `sched_vs_actual_ms`, so a
driver that drifts badly shows up as a number, not a complaint.

## Decision rules (which tool for which job)

Measured numbers live in `references/tool-comparison.md`; these rules are the short version.

1. **Need real keystrokes on a page you control, with full timing control** → raw CDP
   (`Input.dispatchKeyEvent`). Most control, Chrome-only, you own session management.
2. **Need real keystrokes plus ergonomics (waits, tracing, screenshots, multi-browser)** → Playwright.
   Caveat: `delay` is the gap between keydown and keyup, not between keys — own the cadence yourself.
3. **Node shop** → Puppeteer (`puppeteer-core` + system Chrome).
4. **Cross-browser matrix or existing Selenium suite** → Selenium 4 Actions. Accept coarser timing;
   measure `sched_vs_actual_ms` before trusting cadence.
5. **Standardised async input over WebSocket** → WebDriver BiDi via
   `driver.input.perform_actions(actions=[KeySourceActions(...)])` with `options.enable_bidi = True`.
   It works on Selenium 4.52 (measured: 1499 trusted events, exact text, 6.4 s over a 94 s plan) and
   sits with the other real-keystroke lanes; only Selenium *Actions* drifts badly (+55 s). Do not probe `driver.bidi_connection().input` — that object is
   the CDP bridge and has no input module; probing it is how a working lane gets mislabelled unsupported.
6. **Need to observe or replay a real consented session** → rrweb (record/replay only; it cannot type).
7. **LLM-driven exploratory agent** → Browser Use, for navigation and interpretation. Its typing is not
   a fidelity instrument; use a driver above when keystroke timing matters.
8. **Need the value in the field and nothing else** (JS insertion lane) → accept it *only* when you
   also report `isTrusted:false`. That lane is fine for content checks, useless for input-handler QA.

Field-type rules: plain inputs and textareas take any driver; **React/controlled inputs** punish
silent `.value` writes — React either folds the foreign text into its state on the next `input` event
or discards it, depending on render timing, so the `.value` you read back proves nothing about what
the app thinks the field holds. Use key events, and never assert a fixed outcome; assert only what
both orderings satisfy (see `tests/test_integration.py`);
**contenteditable** needs real key events for `beforeinput` semantics; **autocomplete** needs real
keys plus mouse click on the suggestion list; **long forms** want the `form` mode.

Reproducibility: always pass `--seed`. Same seed → identical step list → comparable runs.
For variability studies, run several seeds and report the spread, not one number.

## Operating constraints

- Local/authorized targets only. The bundled app is local; point runners at your own staging URL
  deliberately, never at third-party production.
- Label synthetic sessions as synthetic (every result JSON already carries
  `"synthetic local benchmark session"` in `notes`).
- Never claim a tool was tested unless a result file exists for it.
- Never infer emotion or identity from cadence. The `emphatic` profile is a style knob.
- Do not add stealth/anti-detection patches. If a task needs them, it is out of scope.

## Annotator / web-form lane (non-OS-keystroke fallback)

When the target is a logged-in browser you must not restart (a real Chrome/Brave profile with an
active session), OS-level input may be blocked (no Accessibility/Automation grant). The honest
fallback is page-level insertion that still *types* rather than pastes:

```js
// one character at a time, human cadence, no paste event, no bulk value write
const el = document.activeElement;
document.execCommand('insertText', false, ch);   // real input/beforeinput events, isTrusted:false
```

Drive it with the same `build_typing_plan` cadence (40-120 ms per char, longer on line breaks) from a
JXA/AppleScript or CDP `Runtime.evaluate` loop. `run_playwright_jslane.py` is the reference
implementation and the benchmark quantifies exactly what it costs you: `isTrusted_false > 0`,
no `keydown`/`keyup`, everything else identical. Report that difference — never present the JS lane as
hardware typing.

For a logged-in Brave/Chrome on macOS, the working pattern is: enumerate tabs by AppleScript, open the
target URL in the front window, focus the field, run the typing loop, snapshot the DOM to verify the
text landed, then click the submit control and read the resulting state back from the page.

## Native app typing lane (no browser)

When the field lives in an AppKit/SwiftUI window instead of a page, the rule does not change:
character key events, never a paste and never a structural value write. Max rejects pasted or
`set value` text in anything recorded or graded — the recording shows the paste and the
action log has no keystrokes to match against.

```bash
cua-driver call type_text '{"pid":P,"window_id":W,"text":"...","delivery_mode":"foreground"}'
```

- Front the window first (`bring_to_front`, require `activated: true`): keystrokes go to the
  frontmost window of an app, so an unfocused window swallows the whole string silently.
- Verify by screenshot, not readback — native text areas often report an empty AX `value`
  whether or not the text landed.
- The driver types fast. When the take must look human, send it in phrase-sized chunks with
  200-600 ms gaps and a couple of deliberate corrections instead of one long string.
- Mechanics, coordinate derivation and capture: the `macos-computer-use` skill's
  native-window-ax-and-capture reference.

## Benchmark hygiene (each of these silently corrupted a result table once)

- **One result file per (runner, profile, mode, target).** Same runner/profile/mode run against two
targets overwrites one row and the report averages or drops the survivor. Pass the target as a filename
suffix (`common.write_result(..., suffix=f"__{target}")`).
- **`--out` means only there.** A runner that also writes into `bench/results` lets a test run replace
the matrix row it was meant to leave alone.
- **Every runner keeps its own `planned_fields` whitelist.** Add a new model field (`text_sha1`,
`effective_wpm`) to *all* of them in the same edit, or the report loses it and the comparability gate
falls back to character count.
- **Never truncate a lane's own text** to keep a run short: the row becomes permanently incomparable
and drops out of every table. Type the full text or say the lane is a prefix.
- **Capability claims need a threshold, not a trickle.** Keydowns qualify as typing only at
`keydown >= 0.5 x chars`; two navigation keys must not earn "real keystrokes: YES".
- **Test the runner, not only the model.** Key-layout and non-ASCII bugs pass a green unit suite
because they live in the driver layer — `tests/test_runners.py` executes real runners and reads their
JSON.
- **A busy port is not a working server.** `start_app_server` probes `http://127.0.0.1:<port>/` and
  reuses a listener only when it answers; otherwise it reaps the holder (skipping its own pid and its
  parent's) and starts fresh. Root cause of the silent versions of this: a server spawned with
  `stdout=PIPE` that nobody reads blocks once the pipe buffer fills, keeps the port, and answers
  nothing — every run then dies with `ERR_EMPTY_RESPONSE`, which reads exactly like a driver bug.
  Servers are therefore spawned with `DEVNULL` + `start_new_session=True`, and only killed when this
  process started them. `tests/test_app_server.py` proves both halves.
- **`clean_matrix.sh` is destructive**: it moves every result and trace into `bench/_archive_<STAMP>/`
  and truncates `matrix.log` before the ~22-minute run. Never fire it while another lane or a manual
  verification run is writing, or those rows are archived mid-flight and the table loses them.
- **A short-text ad-hoc run silently replaces a benchmark row.** Verify with `--out DIR` or on a
  throwaway port; if a row does get replaced, the report excludes it and (since this fix) lists it
  under "Excluded from the averages" in `references/tool-comparison.md`, not only on stdout.
- **Every runner prints one summary line on success**: runner, planned ms, measured ms, exact,
  levenshtein, result path. A lane that writes a correct JSON and prints nothing reads as "the run did
  nothing" — it wastes a debugging turn on a lane that worked.
- **Report achieved WPM from the typing, not the process.** Start the clock after the page is loaded
  and focused; browser launch is 1-3 s and turns a 25-character run into a fake "35 wpm" that looks
  like a model defect.

## Verification

```bash
.venv/bin/python -m pytest tests/ -q          # model, fast-path, runner and real-Chrome integration tests
                                              # (42 tests, ~70 s; run it twice before trusting a green)
.venv/bin/python scripts/bench_report.py      # regenerates the measured comparison
```

Background-matrix completion notices arrive out of order and can be minutes stale. Before reacting
to one — re-running a lane, re-reporting a table, or "fixing" a failure it mentions — read the
artefacts: `ls -l bench/matrix.log`, each result file's mtime and its `planned.chars` / `seed` /
`status`. A notice often describes a run whose rows were already superseded; the check costs one
command and prevents re-running a 20-minute matrix against a healthy tree.

Known limitations (measured, not guessed):
- Characters outside the printable-ASCII US layout (curly quotes, em dash, accented letters, emoji) have
  no key entry in Playwright or Puppeteer. Both lanes now fall back to `insert_text` / `sendCharacter`,
  which puts the character in the field **without key events**, and the result notes say so.
- Playwright and Puppeteer need the *shifted* layout name (`"T"`, not `"t"`) next to a held `Shift`;
  the lowercase name silently inserts lowercase. Raw CDP does not have this problem because it carries
  an explicit `text` field.
- Scheduler drift is the real fidelity metric: a lane that types the right text two minutes late is not
  a typing-fidelity instrument. Compare `measured.wall_s` with `planned.planned_duration_ms`, and read
  `iki_mean_ms` (burst-only) against `planned.iki_mean_ms` — never the pause-inclusive
  `iki_all_mean_ms`.
- The JS-insertion lane produces `isTrusted:false` events and, on a single-line `<input>`, silently
  drops newlines. It is a content-check lane, not a typing lane.
- rrweb records and replays; it cannot drive input, and replay rebuilds the DOM inside an iframe.
- Nothing here reproduces true OS-level rollover for modifier chords (real browsers deliver it; these
  APIs approximate it with overlapping key holds).
- `time.sleep()` on this host returns 45-70 ms late on every call. Any lane that sleeps naively reports
  its own clock as a driver defect. Use `common.human_wait` (sleep with a 70 ms margin, then spin);
  measured error after the fix is ≤2 ms.
- A result file left behind by an earlier, different text is excluded rather than averaged:
  `bench_report.py` compares each row's text sha1, character count and seed against its group and
  reports what it dropped.
