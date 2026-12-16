#!/usr/bin/env python3
"""Synchronous Playwright driver for the local browser-interaction benchmark."""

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


SMALL_HOLD_MS = 35.0
# Characters the US layout can actually press. Everything else goes through
# insert_text (no key events) instead of crashing the run.
USTYPABLE = set(chr(code) for code in range(32, 127))
INSERTED_CHARS: list[str] = []
SHIFTED_KEYS = {
    "~": "`", "!": "1", "@": "2", "#": "3", "$": "4", "%": "5",
    "^": "6", "&": "7", "*": "8", "(": "9", ")": "0", "_": "-",
    "+": "=", "{": "[", "}": "]", "|": "\\", ":": ";", '"': "'",
    "<": ",", ">": ".", "?": "/",
}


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


def key_for(value: str | None) -> str:
    """Map model names and text controls to Playwright US keyboard names."""
    if value is None:
        raise ValueError("keyboard step has no key or character")
    aliases = {
        " ": "Space",
        "\n": "Enter",
        "\r": "Enter",
        "\b": "Backspace",
        "\t": "Tab",
    }
    return aliases.get(value, value)


def key_parts(value: str | None) -> list[str]:
    """Map text to the physical Playwright keys needed on a US keyboard."""
    key = key_for(value)
    if key == "Space":
        return ["Space"]
    if key in {"Enter", "Backspace", "Delete", "Tab", "ArrowLeft", "ArrowRight",
               "ArrowUp", "ArrowDown", "Home", "End", "PageUp", "PageDown",
               "Escape", "Shift", "Control", "Alt", "Meta"}:
        return [key]
    if len(key) == 1 and key.isalpha() and key.isupper():
        # Playwright's US layout has shifted entries under the *shifted* name
        # ("T" not "t"): pressing Shift plus the lowercase name inserts a
        # lowercase letter. Keep the real Shift keydown for event fidelity but
        # send the shifted layout name so the character is correct.
        return ["Shift", key]
    if key in SHIFTED_KEYS:
        return ["Shift", key]
    return [key]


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


def _release_due(page, held: list[dict[str, Any]]) -> None:
    due = [entry for entry in held if entry["remaining_ms"] <= 0.0]
    for entry in sorted(due, key=lambda item: item.get("order", 0), reverse=True):
        page.keyboard.up(entry["key"])
        held.remove(entry)


def advance_delay(page, held: list[dict[str, Any]], delay_ms: float) -> None:
    """Advance time while releasing due keys, preserving rollover when needed."""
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


def press_step(page, step: Any, held: list[dict[str, Any]]) -> None:
    kind = getattr(step, "kind", None)
    if kind == "pause":
        return
    if kind == "char":
        char = getattr(step, "char", None)
        if not isinstance(char, str) or not char:
            raise ValueError("char step has no character")
        hold_ms = max(0.0, float(getattr(step, "hold_ms", 0.0) or 0.0))
        # Anything outside the printable-ASCII US layout (curly quotes, em dash,
        # accented letters, emoji) has no key entry: keyboard.down() raises
        # "Unknown key" and the whole run dies on ordinary prose. insert_text
        # still puts the character in the field, but it emits no keydown, so it
        # is recorded rather than pretended to be a keystroke.
        if char not in USTYPABLE:
            page.keyboard.insert_text(char)
            INSERTED_CHARS.append(char)
            return
        # Playwright.type is intentionally limited to short holds. Controls and
        # longer holds go through the mapped key path so Enter/Space are real keys.
        if hold_ms <= SMALL_HOLD_MS and char not in {"\n", "\r", "\b", "\t", " "}:
            page.keyboard.type(char, delay=0)
            return
        raw_key = char
    else:
        raw_key = getattr(step, "key", None)
        if not raw_key:
            raise ValueError(f"{kind} step has no key")
        hold_ms = max(0.0, float(getattr(step, "hold_ms", 0.0) or 0.0))

    parts = key_parts(raw_key)
    for key in parts:
        page.keyboard.down(key)
    if hold_ms <= 0.0:
        for key in reversed(parts):
            page.keyboard.up(key)
    else:
        for index, key in enumerate(parts):
            held.append({"key": key, "remaining_ms": hold_ms, "order": len(held) + index})


def execute_plan(page, plan: Any) -> None:
    held: list[dict[str, Any]] = []
    for step in plan.steps:
        delay_ms = max(0.0, float(getattr(step, "delay_ms", 0.0) or 0.0))
        # If the previous hold exceeds this delay, the next down happens first;
        # its remaining hold is released only after the rollover interval.
        advance_delay(page, held, delay_ms)
        press_step(page, step, held)
    drain_keys(page, held)


def artifact_path(out_dir: Path | None, default: Path, name: str) -> Path:
    if out_dir is None:
        return default / name
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir / name


def write_payload(args: argparse.Namespace, payload: dict[str, Any]) -> Path:
    # With --out, the run writes there and ONLY there: a test or a one-off must
    # not overwrite the matrix row it was meant to leave alone.
    path = common.write_result("playwright", args.profile, args.mode, payload, args.out)
    return path


def main() -> int:
    args = parse_args()
    text = load_text(args)
    # Keep this import inside main so the runner remains importable while the
    # concurrent MODEL lane is still landing its file.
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
    stem = f"playwright__{args.profile}__{args.mode}"
    screenshot = artifact_path(args.out, common.RESULTS, f"{stem}.png")
    trace = artifact_path(args.out, common.TRACES, f"{stem}.zip")

    server = None
    browser = None
    context = None
    page = None
    trace_started = False
    events: list[dict[str, Any]] = []
    summary: dict[str, Any] | None = None
    notes = ["synthetic local benchmark session"]
    status = "failed"
    wall_s = 0.0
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
            if INSERTED_CHARS:
                notes.append(
                    f"{len(INSERTED_CHARS)} character(s) outside the US layout were inserted with "
                    f"insert_text and produced no keydown: {''.join(sorted(set(INSERTED_CHARS)))[:40]!r}"
                )
            common.dump_events("playwright", args.profile, args.mode, events)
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
        common.dump_events("playwright", args.profile, args.mode, events)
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
        f"runner=playwright status={status} planned_ms={round(planned['planned_duration_ms'], 1)} "
        f"measured_wall_ms={round(summary['measured']['wall_s'] * 1000, 1)} "
        f"exact_match={summary['page']['exact_match']} "
        f"levenshtein={summary['page']['levenshtein']} result={path}"
    )
    return 0 if status in {"ok", "unsupported"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
