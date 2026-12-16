#!/usr/bin/env python3
"""Playwright fallback lane that inserts text through page JavaScript."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright

from scripts.runners import common


INSERT_TEXT = """(c) => {
  const el = document.activeElement;
  if (!el) return false;
  const before = typeof el.value === 'string' ? el.value : (el.textContent || '');
  el.dispatchEvent(new InputEvent('beforeinput', {bubbles: true, cancelable: true, inputType: 'insertText', data: c}));
  const inserted = document.execCommand('insertText', false, c);
  const after = typeof el.value === 'string' ? el.value : (el.textContent || '');
  if (inserted && after !== before) return true;
  if (el.isContentEditable) {
    const selection = window.getSelection();
    if (!selection || !selection.rangeCount) return false;
    const range = selection.getRangeAt(0);
    range.deleteContents();
    range.insertNode(document.createTextNode(c));
    range.collapse(false);
    el.dispatchEvent(new InputEvent('input', {bubbles: true, inputType: 'insertText', data: c}));
    return true;
  }
  if (typeof el.value !== 'string') return false;
  const start = el.selectionStart ?? el.value.length;
  const end = el.selectionEnd ?? start;
  if (typeof el.setRangeText === 'function') {
    el.setRangeText(c, start, end, 'end');
  } else {
    el.value = el.value.slice(0, start) + c + el.value.slice(end);
  }
  el.dispatchEvent(new InputEvent('input', {bubbles: true, inputType: 'insertText', data: c}));
  return true;
}"""

DELETE_BACKWARD = """() => {
  const el = document.activeElement;
  if (!el) return false;
  el.dispatchEvent(new InputEvent('beforeinput', {bubbles: true, cancelable: true, inputType: 'deleteContentBackward', data: null}));
  const before = typeof el.value === 'string' ? el.value : (el.textContent || '');
  if (document.execCommand('delete', false)) {
    const after = typeof el.value === 'string' ? el.value : (el.textContent || '');
    if (after !== before) return true;
  }
  if (typeof el.value === 'string') {
    const start = el.selectionStart ?? el.value.length;
    const end = el.selectionEnd ?? start;
    const from = start === end ? Math.max(0, start - 1) : start;
    if (typeof el.setRangeText === 'function') el.setRangeText('', from, end, 'end');
    else el.value = el.value.slice(0, from) + el.value.slice(end);
    el.dispatchEvent(new InputEvent('input', {bubbles: true, inputType: 'deleteContentBackward', data: null}));
    return true;
  }
  return false;
}"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="careful")
    parser.add_argument("--mode", default="compose")
    parser.add_argument("--target", default="txt-area")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--text-file")
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--out", type=Path)
    return parser.parse_args()


def load_text(args: argparse.Namespace) -> str:
    return Path(args.text_file).read_text() if args.text_file else common.TEXT_SAMPLE


def planned_fields(stats: dict[str, Any]) -> dict[str, Any]:
    return {
        "planned_wpm": stats.get("planned_wpm", 0.0),
        "text_sha1": stats.get("text_sha1"),
        "effective_wpm": stats.get("effective_wpm", 0.0),
        "planned_duration_ms": stats.get("planned_duration_ms", 0.0),
        "iki_mean_ms": stats.get("iki_mean_ms", 0.0),
        "iki_sd_ms": stats.get("iki_sd_ms", 0.0),
        "chars": stats.get("chars", 0),
        "backspaces": stats.get("backspaces", 0),
        "errors_injected": stats.get("errors_injected", 0),
        "corrections": stats.get("corrections", 0),
        "kspc": stats.get("kspc", 0.0),
        "pauses": stats.get("pauses", {}),
    }


def schema_summary(summary: dict[str, Any]) -> dict[str, Any]:
    measured_keys = (
        "wall_s", "achieved_wpm", "iki_mean_ms", "iki_sd_ms", "iki_p95_ms",
        "sched_vs_actual_ms", "steps", "steps_per_s",
    )
    page_keys = (
        "events", "keydown", "keyup", "keypress", "beforeinput", "input", "paste",
        "isTrusted_true", "isTrusted_false", "paste_events", "final_text",
        "exact_match", "levenshtein", "value_len",
    )
    return {
        "measured": {key: summary["measured"].get(key) for key in measured_keys},
        "page": {key: summary["page"].get(key) for key in page_keys},
    }


def key_for(value: str | None) -> str:
    if value is None:
        raise ValueError("keyboard step has no key or character")
    return {
        " ": "Space",
        "\n": "Enter",
        "\r": "Enter",
        "\b": "Backspace",
        "\t": "Tab",
    }.get(value, value)


def _release_due(page, held: list[dict[str, Any]]) -> None:
    due = [entry for entry in held if entry["remaining_ms"] <= 0.0]
    for entry in due:
        page.evaluate(
            """(name) => {
              const el = document.activeElement;
              if (el) el.dispatchEvent(new KeyboardEvent('keyup', {bubbles: true, key: name}));
            }""",
            entry["key"],
        )
        held.remove(entry)


def advance_delay(page, held: list[dict[str, Any]], delay_ms: float) -> None:
    remaining = max(0.0, float(delay_ms or 0.0))
    _release_due(page, held)
    while remaining > 0.0 and held:
        earliest = min(entry["remaining_ms"] for entry in held)
        if earliest <= remaining:
            common.human_wait(earliest)
            remaining -= earliest
            for entry in held:
                entry["remaining_ms"] -= earliest
            _release_due(page, held)
        else:
            common.human_wait(remaining)
            for entry in held:
                entry["remaining_ms"] -= remaining
            remaining = 0.0
            _release_due(page, held)
    if remaining > 0.0:
        common.human_wait(remaining)


def drain_keys(page, held: list[dict[str, Any]]) -> None:
    while held:
        advance_delay(page, held, min(entry["remaining_ms"] for entry in held))


def delete_or_move(page, key: str) -> None:
    if key == "Backspace":
        page.evaluate(
            """() => {
              const el = document.activeElement;
              if (el) el.dispatchEvent(new KeyboardEvent('keydown', {bubbles: true, key: 'Backspace'}));
            }"""
        )
        if not page.evaluate(DELETE_BACKWARD):
            raise RuntimeError("JS lane could not delete backward")
        return
    if key in {"ArrowLeft", "ArrowRight", "Home", "End"}:
        page.evaluate(
    """(name) => {
              const el = document.activeElement;
              if (!el || typeof el.selectionStart !== 'number') return false;
              el.dispatchEvent(new KeyboardEvent('keydown', {bubbles: true, key: name}));
              const start = el.selectionStart;
              const end = el.selectionEnd;
              const length = el.value.length;
              let pos = start;
              if (name === 'ArrowLeft') pos = Math.max(0, start - 1);
              if (name === 'ArrowRight') pos = Math.min(length, end + 1);
              if (name === 'Home') pos = 0;
              if (name === 'End') pos = length;
              el.setSelectionRange(pos, pos);
              return true;
            }""",
            key,
        )
        return
    # Named non-text keys are represented in the event stream without asking
    # the OS driver to type. The plan's text-changing steps use insertText.
    page.evaluate(
        """(name) => {
          const el = document.activeElement;
          if (!el) return false;
          el.dispatchEvent(new KeyboardEvent('keydown', {bubbles: true, key: name}));
          return true;
        }""",
        key,
    )


def press_step(page, step: Any, held: list[dict[str, Any]]) -> None:
    kind = getattr(step, "kind", None)
    if kind == "pause":
        return
    if kind == "char":
        char = getattr(step, "char", None)
        if not isinstance(char, str) or not char:
            raise ValueError("char step has no character")
        if not page.evaluate(INSERT_TEXT, char):
            raise RuntimeError("JS lane could not insert text")
        return
    key = key_for(getattr(step, "key", None))
    hold_ms = max(0.0, float(getattr(step, "hold_ms", 0.0) or 0.0))
    delete_or_move(page, key)
    # No OS key is held in this lane. Keep the plan's keyup timing with an
    # untrusted DOM event so rollover remains representable without a driver.
    if hold_ms > 0.0:
        held.append({"key": key, "remaining_ms": hold_ms})
    else:
        page.evaluate(
            """(name) => {
              const el = document.activeElement;
              if (el) el.dispatchEvent(new KeyboardEvent('keyup', {bubbles: true, key: name}));
            }""",
            key,
        )


def execute_plan(page, plan: Any) -> None:
    held: list[dict[str, Any]] = []
    for step in plan.steps:
        advance_delay(page, held, float(getattr(step, "delay_ms", 0.0) or 0.0))
        press_step(page, step, held)
    drain_keys(page, held)


def artifact_path(out_dir: Path | None, default: Path, name: str) -> Path:
    if out_dir is None:
        return default / name
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir / name


def write_payload(args: argparse.Namespace, payload: dict[str, Any]) -> Path:
    # include the target in the filename: the plain textarea and the React field
    # are different experiments and must not overwrite each other's row
    path = common.write_result(
        "playwright_jslane", args.profile, args.mode, payload, None, f"__{args.target}"
    )
    if args.out:
        output = args.out / path.name
        output.write_text(path.read_text())
        return output
    return path


def main() -> int:
    args = parse_args()
    text = load_text(args)
    from scripts.human_model import build_typing_plan

    plan = build_typing_plan(
        text,
        profile=args.profile,
        mode=args.mode,
        seed=args.seed,
        inject_errors=True,
        typing_target=args.target,
    )
    planned = planned_fields(plan.stats())
    stem = f"playwright_jslane__{args.profile}__{args.mode}"
    screenshot = artifact_path(args.out, common.RESULTS, f"{stem}.png")
    trace = artifact_path(args.out, common.TRACES, f"{stem}.zip")

    server = None
    browser = None
    context = None
    trace_started = False
    summary: dict[str, Any] | None = None
    events: list[dict[str, Any]] = []
    wall_s = 0.0
    notes = ["synthetic local benchmark session", "all text insertion uses page JavaScript"]
    status = "failed"
    try:
        server, base_url = common.start_app_server()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=not args.headful)
            context = browser.new_context()
            context.tracing.start(screenshots=True, snapshots=True, sources=True)
            trace_started = True
            page = context.new_page()
            page.goto(base_url, wait_until="domcontentloaded")
            page.wait_for_function("() => window.__typeProbeOk === true")
            page.evaluate("() => window.__reset()")
            page.evaluate("(id) => window.__setTarget(id)", args.target)
            wall_start = time.perf_counter()
            execute_plan(page, plan)
            wall_s = time.perf_counter() - wall_start
            snapshot = page.evaluate("() => window.__snapshot()")
            events = snapshot.get("events", [])
            final_text = snapshot.get("values", {}).get(args.target, "")
            summary = schema_summary(common.summarize(events, plan.expected_text, wall_s, final_text, planned))
            page.screenshot(path=str(screenshot), full_page=False)
            status = "ok" if summary["page"]["exact_match"] and summary["page"]["levenshtein"] == 0 else "failed"
            common.dump_events("playwright_jslane", args.profile, args.mode, events)
            if args.out:
                events_out = args.out / f"{stem}.events.json"
                events_out.write_text((common.TRACES / f"{stem}.events.json").read_text())
            context.tracing.stop(path=str(trace))
            trace_started = False
    except Exception as exc:
        notes.append(f"{type(exc).__name__}: {exc}")
        if "BrowserType.launch" in str(exc) or "Target page, context or browser has been closed" in str(exc):
            status = "unsupported"
        summary = schema_summary(common.summarize([], plan.expected_text, wall_s, "", planned))
    finally:
        if trace_started and context is not None:
            try:
                context.tracing.stop(path=str(trace))
            except Exception:
                pass
        if context is not None:
            try:
                context.close()
            except Exception:
                pass
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        if server is not None and server.poll() is None:
            server.terminate()
            server.wait(timeout=5)

    if summary is None:
        summary = schema_summary(common.summarize([], plan.expected_text, wall_s, "", planned))
    event_path = common.TRACES / f"{stem}.events.json"
    if not event_path.exists():
        common.dump_events("playwright_jslane", args.profile, args.mode, events)
    if args.out:
        event_path = args.out / event_path.name
    payload = {
        "target": args.target,
        "seed": args.seed,
        "status": status,
        "planned": planned,
        "measured": summary["measured"],
        "page": summary["page"],
        "artifacts": {
            "screenshot": str(screenshot),
            "trace": str(trace),
            "events_json": str(event_path),
        },
        "notes": notes,
    }
    path = write_payload(args, payload)
    print(
        f"runner=playwright_jslane status={status} target={args.target} "
        f"planned_ms={round(planned['planned_duration_ms'], 1)} "
        f"measured_wall_ms={round(summary['measured']['wall_s'] * 1000, 1)} "
        f"exact_match={summary['page']['exact_match']} "
        f"levenshtein={summary['page']['levenshtein']} "
        f"untrusted={summary['page']['isTrusted_false']} result={path}"
    )
    return 0 if status in {"ok", "unsupported"} else 1


if __name__ == "__main__":
    raise SystemExit(main())