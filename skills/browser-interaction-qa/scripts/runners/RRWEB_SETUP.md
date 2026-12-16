# RRWeb setup and replay harness

This benchmark measures rrweb as a recorder/replayer. It does not claim that
rrweb can type, and rrweb is never used as the driver.

## Install

From the repository root:

```sh
npm i rrweb@2 --prefix bench/rrweb
```

The package is installed under `bench/rrweb/node_modules`. The runner uses the
browser bundle at:

```text
bench/rrweb/node_modules/rrweb/dist/rrweb.umd.cjs
```

If npm exits non-zero, `run_rrweb.py` writes a failed result with the command,
return code, stdout/stderr, and stops before opening a browser.

## Recording

`run_rrweb.py` starts the local app server and launches system Chrome through
Playwright with `channel="chrome"`. It injects the UMD bundle with
`page.add_script_tag`, then calls:

```js
window.rrweb.record({ emit, recordCanvas: false })
```

The source page is driven separately by the shared human model. Only the first
220 characters of the selected text are planned, so the run stays short while
preserving the model's delays, holds, corrections, and keydown/keyup pairs.

The raw rrweb event array is written to:

```text
bench/traces/rrweb__<profile>__<mode>.rrweb.json
```

The page's own DOM event snapshot is also written through
`common.dump_events()` as the result's `events_json` artifact. It is the source
measurement, not a substitute for the rrweb trace.

## Replay

The runner opens `about:blank`, injects the same UMD bundle, creates a replay
root, and constructs:

```js
new Replayer(events, { target: root, speed: 8 })
```

It listens for both `state-change` and `finish`, starts playback, and waits for
the finish event. It then reads the replayed `#txt-area` value and compares it
with:

1. the source page's final value; and
2. the expected final value from the 220-character plan prefix.

The result is `ok` only when all three values match exactly. Notes include the
recorded event count, replay duration, recorded mouse/wheel event count, and
the replay state events. rrweb does not produce a screenshot in this runner.

## Run

```sh
.venv/bin/python scripts/runners/run_rrweb.py \
  --profile careful --mode compose --target txt-area --seed 42
```

Everything is local to `127.0.0.1:8811`; no third-party site or concealment
logic is involved. The synthetic session is labelled in the result notes.
