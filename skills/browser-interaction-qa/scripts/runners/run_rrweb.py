#!/usr/bin/env python3
"""Measure rrweb as a recorder/replayer, never as a browser driver.

The source page is driven by Playwright so that rrweb only records the DOM
events.  The recorded event stream is then replayed in a blank page and the
replayed field value is compared with both the source value and the expected
plan prefix.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "runners"))

from common import (  # noqa: E402
    BENCH,
    CHROME,
    TEXT_SAMPLE,
    TRACES,
    dump_events,
    start_app_server,
    summarize,
    write_result,
)


EMPTY_PLANNED: dict[str, Any] = {
    "planned_wpm": 0.0,
    "text_sha1": None,
    "effective_wpm": 0.0,
    "planned_duration_ms": 0.0,
    "iki_mean_ms": 0.0,
    "iki_sd_ms": 0.0,
    "chars": 0,
    "backspaces": 0,
    "errors_injected": 0,
    "corrections": 0,
    "kspc": 0.0,
    "pauses": {},
}

SHIFTED_KEYS = {
    "~": "`", "!": "1", "@": "2", "#": "3", "$": "4", "%": "5",
    "^": "6", "&": "7", "*": "8", "(": "9", ")": "0", "_": "-",
    "+": "=", "{": "[", "}": "]", "|": "\\", ":": ";", '"': "'",
    "<": ",", ">": ".", "?": "/",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="careful")
    parser.add_argument("--mode", default="compose")
    parser.add_argument("--target", default="txt-area")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--text-file", type=Path)
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--out", type=Path, help="Accepted for runner CLI compatibility.")
    return parser.parse_args()


def _relative(path: Path | None) -> str | None:
    if path is None:
        return None
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _error_note(prefix: str, error: BaseException) -> str:
    return f"{prefix}: {type(error).__name__}: {error}"


def _npm_install() -> tuple[bool, list[str]]:
    """Ensure rrweb is present locally; do not install during a run.

    A benchmark that reaches npm mid-run needs the network, floats its own
    dependency version and breaks offline. rrweb is pinned in package.json, so
    this only reports what is installed, and installs only when explicitly told
    to with QA_ALLOW_INSTALL=1.
    """
    local = ROOT / "node_modules" / "rrweb"
    if local.exists():
        return True, [f"rrweb already installed at {local}"]
    if os.environ.get("QA_ALLOW_INSTALL") != "1":
        return False, [
            "rrweb is not installed; run `npm i` in the skill root or set QA_ALLOW_INSTALL=1"
        ]
    command = ["npm", "i", "rrweb@2", "--prefix", "bench/rrweb"]
    try:
        completed = subprocess.run(
            command,
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=180,
            check=False,
        )
    except Exception as error:
        return False, [_error_note("npm install could not start", error)]

    notes = [f"npm command: {' '.join(command)}", f"npm return code: {completed.returncode}"]
    if completed.stdout.strip():
        notes.append("npm stdout:\n" + completed.stdout.strip())
    if completed.stderr.strip():
        notes.append("npm stderr:\n" + completed.stderr.strip())
    return completed.returncode == 0, notes


def _load_plan(args: argparse.Namespace) -> tuple[Any, dict[str, Any], str]:
    # Record the whole text: truncating to a prefix made every rrweb row
    # incomparable with the other lanes, so it was excluded from every table.
    text = args.text_file.read_text() if args.text_file else TEXT_SAMPLE
    prefix = text
    from human_model import build_typing_plan  # this runner puts scripts/ on sys.path

    plan = build_typing_plan(
        prefix,
        profile=args.profile,
        mode=args.mode,
        seed=args.seed,
        inject_errors=True,
        typing_target=args.target,
    )
    raw_stats = dict(plan.stats())
    stats = {key: raw_stats.get(key, value) for key, value in EMPTY_PLANNED.items()}
    return plan, stats, str(getattr(plan, "expected_text", prefix))


def _key_for_step(step: Any) -> str | None:
    if getattr(step, "kind", None) == "char":
        char = getattr(step, "char", None)
        if char == "\n":
            return "Enter"
        if char == "\t":
            return "Tab"
        return char
    return getattr(step, "key", None)


def _key_parts(value: str) -> list[str]:
    aliases = {" ": "Space", "\n": "Enter", "\r": "Enter", "\b": "Backspace", "\t": "Tab"}
    key = aliases.get(value, value)
    if key in {
        "Space", "Enter", "Backspace", "Delete", "Tab", "ArrowLeft", "ArrowRight",
        "ArrowUp", "ArrowDown", "Home", "End", "PageUp", "PageDown", "Escape",
        "Shift", "Control", "Alt", "Meta",
    }:
        return [key]
    if len(key) == 1 and key.isalpha() and key.isupper():
        # Playwright applies the held modifier to the key's requested value;
        # passing the lowercase value would emit lowercase text in Chrome.
        return ["Shift", key]
    if key in SHIFTED_KEYS:
        return ["Shift", SHIFTED_KEYS[key]]
    return [key]


def _release_due(page: Any, held: list[dict[str, Any]]) -> None:
    due = [entry for entry in held if entry["remaining_ms"] <= 0.0]
    for entry in sorted(due, key=lambda item: item["order"], reverse=True):
        page.keyboard.up(entry["key"])
        held.remove(entry)


def _advance_delay(page: Any, held: list[dict[str, Any]], delay_ms: float) -> None:
    remaining = max(0.0, delay_ms)
    while remaining > 0.0 and held:
        earliest = min(entry["remaining_ms"] for entry in held)
        if earliest <= remaining:
            page.wait_for_timeout(earliest)
            remaining -= earliest
            for entry in held:
                entry["remaining_ms"] -= earliest
            _release_due(page, held)
        else:
            page.wait_for_timeout(remaining)
            for entry in held:
                entry["remaining_ms"] -= remaining
            remaining = 0.0
    if remaining > 0.0:
        page.wait_for_timeout(remaining)


def _drive_plan(page: Any, plan: Any) -> None:
    held: list[dict[str, Any]] = []
    order = 0
    for step in plan.steps:
        delay_ms = float(getattr(step, "delay_ms", 0.0) or 0.0)
        _advance_delay(page, held, delay_ms)

        kind = getattr(step, "kind", None)
        if kind == "pause":
            continue

        key = _key_for_step(step)
        if not key:
            continue
        hold_ms = float(getattr(step, "hold_ms", 0.0) or 0.0)
        for part in _key_parts(key):
            page.keyboard.down(part)
            if hold_ms <= 0.0:
                page.keyboard.up(part)
            else:
                held.append({"key": part, "remaining_ms": hold_ms, "order": order})
                order += 1
    while held:
        _advance_delay(page, held, min(entry["remaining_ms"] for entry in held))


def _field_value(page: Any, target: str) -> str:
    return str(
        page.evaluate(
            """
            (target) => {
              const element = document.querySelector(`#${CSS.escape(target)}`);
              if (!element) throw new Error(`target not found: ${target}`);
              if ("value" in element) return element.value;
              return element.innerText ?? element.textContent ?? "";
            }
            """,
            target,
        )
    )


def _source_snapshot(page: Any) -> dict[str, Any]:
    snapshot = page.evaluate("() => window.__snapshot()")
    if not isinstance(snapshot, dict):
        raise RuntimeError("window.__snapshot() did not return an object")
    return snapshot


def _rrweb_mouse_wheel_count(events: list[dict[str, Any]]) -> int:
    """Count recorded mouse positions/interactions and scroll (wheel) events."""
    count = 0
    for event in events:
        if event.get("type") != 3:
            continue
        data = event.get("data") or {}
        source = data.get("source")
        # rrweb v2 uses numeric IncrementalSource values.  Keep string names
        # too so the measurement remains readable across bundle revisions.
        if source in (1, 2, 3, "MouseMove", "MouseInteraction", "Scroll"):
            positions = data.get("positions")
            count += len(positions) if source in (1, "MouseMove") and isinstance(positions, list) else 1
    return count


def _replay(page: Any, events: list[dict[str, Any]], target: str) -> tuple[str, float, list[str]]:
    page.goto("about:blank")
    umd = ROOT / "bench" / "rrweb" / "node_modules" / "rrweb" / "dist" / "rrweb.umd.cjs"
    page.add_script_tag(path=str(umd))
    if not events:
        raise RuntimeError("rrweb emitted no events")

    timestamps = [float(event.get("timestamp", 0.0) or 0.0) for event in events]
    # rrweb v2 stores epoch-millisecond timestamps.  Replay duration is the
    # relative span, not the absolute epoch value.
    last_timestamp = max(timestamps) - min(timestamps)
    page.evaluate(
        """
        (events) => {
          const root = document.createElement('div');
          root.id = 'rrweb-replay-root';
          document.body.appendChild(root);
          const Replayer = window.rrweb?.Replayer || window.Replayer;
          if (!Replayer) throw new Error('rrweb Replayer export not found');
          window.__rrwebReplay = {finished: false, states: [], startedAt: performance.now(), finishedAt: null};
          const replayer = new Replayer(events, {target: root, speed: 8});
          replayer.on('state-change', (state) => {
            const label = state?.player?.value || state?.value || state?.type || String(state);
            window.__rrwebReplay.states.push(String(label));
          });
          replayer.on('finish', () => {
            window.__rrwebReplay.finished = true;
            window.__rrwebReplay.finishedAt = performance.now();
          });
          window.__rrwebReplay.replayer = replayer;
          replayer.play();
        }
        """,
        events,
    )
    timeout_ms = max(30_000, int(last_timestamp / 8.0 + 30_000))
    page.wait_for_function("() => window.__rrwebReplay?.finished === true", timeout=timeout_ms)
    replay_info = page.evaluate(
        """
        (target) => {
          const frame = document.querySelector('.replayer-wrapper iframe');
          const replayDocument = frame?.contentDocument;
          const element = replayDocument?.querySelector(`#${CSS.escape(target)}`);
          if (!element) throw new Error(`replayed #${target} not found`);
          return {
            value: 'value' in element ? element.value : (element.innerText ?? element.textContent ?? ''),
            duration_ms: window.__rrwebReplay.finishedAt - window.__rrwebReplay.startedAt,
            states: window.__rrwebReplay.states,
          };
        }
        """,
        target,
    )
    return (
        str(replay_info.get("value", "")),
        float(replay_info.get("duration_ms", 0.0) or 0.0),
        [str(state) for state in replay_info.get("states", [])],
    )


def _failure(args: argparse.Namespace, notes: list[str], planned: dict[str, Any] | None = None) -> int:
    write_result(
        "rrweb",
        args.profile,
        args.mode,
        {
            "target": args.target,
            "seed": args.seed,
            "status": "failed",
            "planned": planned or dict(EMPTY_PLANNED),
            "measured": {},
            "page": {},
            "artifacts": {"screenshot": None, "trace": None, "events_json": None},
            "notes": notes,
        },
    )
    return 1


def run(args: argparse.Namespace) -> int:
    installed, npm_notes = _npm_install()
    if not installed:
        return _failure(args, npm_notes + ["rrweb setup failed; recording/replay stopped"])

    try:
        plan, planned, expected_text = _load_plan(args)
    except Exception as error:
        return _failure(args, npm_notes + [_error_note("typing plan could not load", error)])

    server = None
    browser = None
    source_page = None
    replay_page = None
    trace_path = TRACES / f"rrweb__{args.profile}__{args.mode}.rrweb.json"
    events_path = None
    notes = npm_notes + [
        "synthetic local-app session",
        "rrweb is a recorder/replayer, not a typing driver",
        "recordCanvas: false",
        "recorded plan uses the selected text in full",
    ]
    try:
        from playwright.sync_api import sync_playwright

        server, base_url = start_app_server()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=not args.headful, executable_path=None)
            context = browser.new_context()
            source_page = context.new_page()
            source_page.goto(base_url, wait_until="domcontentloaded")
            source_page.wait_for_function("() => window.__typeProbeOk === true")
            source_page.locator(f"#{args.target}").focus()
            source_page.evaluate("() => window.__reset()")
            source_page.locator(f"#{args.target}").focus()
            umd = ROOT / "bench" / "rrweb" / "node_modules" / "rrweb" / "dist" / "rrweb.umd.cjs"
            source_page.add_script_tag(path=str(umd))
            source_page.evaluate(
                """
                () => {
                  if (!window.rrweb?.record) throw new Error('rrweb record export not found');
                  window.__rrwebEvents = [];
                  window.__rrwebStop = window.rrweb.record({
                    emit: (event) => window.__rrwebEvents.push(event),
                    recordCanvas: false,
                  });
                }
                """
            )
            source_page.wait_for_timeout(50)
            started = time.perf_counter()
            _drive_plan(source_page, plan)
            wall_s = time.perf_counter() - started
            snapshot = _source_snapshot(source_page)
            source_page.evaluate("() => window.__rrwebStop && window.__rrwebStop()")
            events = source_page.evaluate("() => window.__rrwebEvents || []")
            if not isinstance(events, list):
                raise RuntimeError("rrweb event buffer was not a list")
            trace_path.write_text(json.dumps(events, indent=2))
            source_events = snapshot.get("events", [])
            if not isinstance(source_events, list):
                source_events = []
            events_path = dump_events("rrweb", args.profile, args.mode, source_events)
            source_value = str((snapshot.get("values") or {}).get(args.target, _field_value(source_page, args.target)))
            replay_page = context.new_page()
            replay_value, replay_duration_ms, replay_states = _replay(replay_page, events, args.target)

        summary = summarize(source_events, expected_text, wall_s, source_value, planned)
        mouse_wheel = _rrweb_mouse_wheel_count(events)
        source_match = source_value == expected_text
        replay_source_match = replay_value == source_value
        replay_expected_match = replay_value == expected_text
        notes.extend(
            [
                f"recorded event count: {len(events)}",
                f"replay duration: {replay_duration_ms:.2f} ms at speed 8",
                f"recorded mouse/wheel events: {mouse_wheel}",
                f"source final text matches expected prefix: {source_match}",
                f"replay matches source final text: {replay_source_match}",
                f"replay matches expected prefix: {replay_expected_match}",
                "replay state event types: "
                + ", ".join(sorted({str(s.get("type", s)) if isinstance(s, dict) else str(s) for s in replay_states}))
                + f" (n={len(replay_states)})",
            ]
        )
        status = "ok" if source_match and replay_source_match and replay_expected_match else "failed"
        write_result(
            "rrweb",
            args.profile,
            args.mode,
            {
                "target": args.target,
                "seed": args.seed,
                "status": status,
                "planned": planned,
                **summary,
                "artifacts": {
                    "screenshot": None,
                    "trace": _relative(trace_path),
                    "events_json": _relative(events_path),
                },
                "notes": notes,
            },
        )
        return 0 if status == "ok" else 1
    except Exception as error:
        notes.append(_error_note("rrweb run failed", error))
        return _failure(args, notes, planned)
    finally:
        if replay_page is not None:
            try:
                replay_page.close()
            except Exception:
                pass
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        if server is not None:
            try:
                server.terminate()
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(run(_parse_args()))
