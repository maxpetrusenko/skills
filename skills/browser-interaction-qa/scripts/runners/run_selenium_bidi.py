"""Selenium WebDriver BiDi input capability runner.

The runner never substitutes ActionChains for a missing BiDi input API.  If
the installed Selenium exposes only its CDP-backed ``bidi_connection``
compatibility layer, it records that limitation and performs a real script
evaluation through that channel as observed evidence.
"""

from __future__ import annotations

import argparse
import inspect
import tempfile
import time
from pathlib import Path
from typing import Any

import common


_SPECIAL_KEYS = {
    "Enter": "\ue007",
    "Backspace": "\ue003",
    "Tab": "\ue004",
    "Escape": "\ue00c",
    "ArrowLeft": "\ue012",
    "ArrowUp": "\ue013",
    "ArrowRight": "\ue014",
    "ArrowDown": "\ue015",
    "Delete": "\ue017",
    "Home": "\ue011",
    "End": "\ue010",
    "PageUp": "\ue00e",
    "PageDown": "\ue00f",
}


def _args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="careful")
    parser.add_argument("--mode", default="compose")
    parser.add_argument("--target", default="txt-area")
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument("--text-file")
    parser.add_argument("--headful", action="store_true")
    parser.add_argument("--out", default=None)
    return parser.parse_args()


def _text_for(args: argparse.Namespace) -> str:
    return Path(args.text_file).read_text() if args.text_file else common.TEXT_SAMPLE


def _make_plan(args: argparse.Namespace, text: str):
    import sys

    scripts_dir = str(common.ROOT / "scripts")
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from human_model import build_typing_plan

    return build_typing_plan(
        text,
        profile=args.profile,
        mode=args.mode,
        seed=args.seed,
        inject_errors=True,
        typing_target=args.target,
    )


def _planned(stats: dict[str, Any]) -> dict[str, Any]:
    keys = (
        "planned_wpm",
        "planned_duration_ms",
        "iki_mean_ms",
        "iki_sd_ms",
        "chars",
        "backspaces",
        "errors_injected",
        "corrections",
        "kspc",
    )
    result = {key: stats.get(key, 0) for key in keys}
    result["pauses"] = dict(stats.get("pauses", {}))
    result["text_sha1"] = stats.get("text_sha1")
    result["effective_wpm"] = stats.get("effective_wpm", 0.0)
    return result


def _bidi_key(step: Any) -> str:
    if step.kind == "char":
        char = step.char or ""
        if char in ("\n", "\r"):
            return _SPECIAL_KEYS["Enter"]
        if char == "\t":
            return _SPECIAL_KEYS["Tab"]
        if len(char) != 1:
            raise ValueError(f"character step is not one code point: {char!r}")
        return char
    named = step.key or ""
    if named not in _SPECIAL_KEYS:
        raise ValueError(f"unsupported key step: {named!r}")
    return _SPECIAL_KEYS[named]


def _empty_page() -> dict[str, Any]:
    return {
        "events": 0,
        "keydown": 0,
        "keyup": 0,
        "keypress": 0,
        "beforeinput": 0,
        "input": 0,
        "paste": 0,
        "isTrusted_true": 0,
        "isTrusted_false": 0,
        "paste_events": 0,
        "final_text": "",
        "exact_match": False,
        "levenshtein": 0,
        "value_len": 0,
    }


def _failed_measured() -> dict[str, Any]:
    return {
        "wall_s": 0.0,
        "achieved_wpm": 0.0,
        "iki_mean_ms": 0.0,
        "iki_sd_ms": 0.0,
        "iki_p95_ms": 0.0,
        "sched_vs_actual_ms": None,
        "steps": 0,
        "steps_per_s": 0.0,
    }


def _input_imports() -> tuple[Any, ...]:
    from selenium.webdriver.common.bidi.input import (
        Input,
        KeyDownAction,
        KeySourceActions,
        KeyUpAction,
        PauseAction,
    )
    from selenium.webdriver.common.bidi.session import Session

    return Input, KeyDownAction, KeySourceActions, KeyUpAction, PauseAction, Session


def _installed_input_attribute_error() -> str | None:
    """Return the exact missing-input error exposed by Selenium 4.52."""
    try:
        from selenium.webdriver.remote.bidi_connection import BidiConnection

        getattr(BidiConnection, "input")
    except AttributeError as exc:
        return f"{type(exc).__name__}: {exc}"
    except Exception:
        return None
    return None


def _record_probe(driver: Any, notes: list[str]) -> float:
    """Collect one real script-evaluation observation after input is unsupported."""
    import time as _time

    started = _time.perf_counter()
    try:
        probe = _script_probe(driver)
        notes.append(f"BiDi-equivalent script evaluation observed: {probe}")
    except Exception as probe_exc:
        probe_error = f"{type(probe_exc).__name__}: {probe_exc}"
        notes.append(f"BiDi-equivalent script evaluation failed: {probe_error}")
        # This remains a real browser-side script measurement when the
        # Selenium compatibility channel itself cannot be opened.
        try:
            observed = driver.execute_script(
                "return {typeProbeOk:Boolean(window.__typeProbeOk), events:window.__events.length};"
            )
            notes.append(f"WebDriver script evaluation fallback observed: {observed!r}")
        except Exception as fallback_exc:
            notes.append(
                f"WebDriver script evaluation fallback failed: "
                f"{type(fallback_exc).__name__}: {fallback_exc}"
            )
    return _time.perf_counter() - started


def _input_actions(driver: Any, plan: Any) -> float:
    """Type the plan through Selenium's BiDi input module.

    The previous version probed `driver.bidi_connection().input`, which is the
    CDP-backed connection and has no input module, so every run was recorded
    "unsupported" from the wrong object. Selenium 4.52 exposes real BiDi input
    at `driver.input.perform_actions`; that is what is measured here. Key holds
    are overlapped with the next interval, as in the other lanes.
    """
    from selenium.webdriver.common.bidi.input import KeyDownAction, KeySourceActions, KeyUpAction

    started = time.perf_counter()
    pending: list[tuple[float, Any]] = []

    def press(direction: str, step: Any) -> None:
        action = KeyDownAction if direction == "down" else KeyUpAction
        driver.input.perform_actions(
            context=driver.current_window_handle,
            actions=[KeySourceActions(id="kbd", actions=[action(value=_bidi_key(step))])],
        )

    for step in plan.steps:
        target = time.monotonic() + max(0.0, float(step.delay_ms)) / 1000.0
        while True:
            now = time.monotonic()
            while pending and pending[0][0] <= now:
                _, held = pending.pop(0)
                press("up", held)
            if now >= target:
                break
            time.sleep(min(0.005, target - now))
        if step.kind == "pause":
            continue
        press("down", step)
        pending.append((time.monotonic() + max(0.0, float(step.hold_ms)) / 1000.0, step))
        pending.sort(key=lambda item: item[0])
    while pending:
        _, held = pending.pop(0)
        press("up", held)
    return time.perf_counter() - started


def _script_probe(driver: Any) -> str:
    """Perform a real evaluation through Selenium's BiDi connection layer."""
    import trio

    async def run() -> str:
        async with driver.bidi_connection() as connection:
            runtime = connection.devtools.runtime
            command = runtime.evaluate(
                expression="JSON.stringify({typeProbeOk:Boolean(window.__typeProbeOk), events:window.__events.length})",
                return_by_value=True,
            )
            value = await connection.session.execute(command)
            return repr(value)

    return trio.run(run)


def _snapshot(driver: Any, target: str) -> tuple[list[dict[str, Any]], str]:
    snapshot = driver.execute_script("return window.__snapshot();") or {}
    events = snapshot.get("events", [])
    final_text = (snapshot.get("values", {}) or {}).get(target, "")
    return events, final_text


def main() -> int:
    args = _args()
    out_dir = Path(args.out) if args.out else common.RESULTS
    out_dir.mkdir(parents=True, exist_ok=True)
    screenshot_path = out_dir / f"selenium_bidi__{args.profile}__{args.mode}.png"
    artifacts: dict[str, str | None] = {
        "screenshot": str(screenshot_path),
        "trace": "",
        "events_json": None,
    }
    notes = ["synthetic local-app session; Selenium WebDriver BiDi capability probe"]
    plan = None
    planned = _planned({})
    events: list[dict[str, Any]] = []
    final_text = ""
    wall_s = 0.0
    app_proc = None
    driver = None
    try:
        text = _text_for(args)
        plan = _make_plan(args, text)
        planned = _planned(plan.stats())
        import selenium
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options

        selenium_version = selenium.__version__
        app_proc, base_url = common.start_app_server()
        options = Options()
        options.enable_bidi = True   # real BiDi input needs the websocket session
        options.binary_location = common.CHROME
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")
        if not args.headful:
            options.add_argument("--headless=new")
        with common.temp_profile("qa-selenium-bidi-") as profile_dir:
            options.add_argument(f"--user-data-dir={profile_dir}")
            driver = webdriver.Chrome(options=options)
            driver.set_page_load_timeout(30)
            driver.get(base_url)
            common.wait_for_page_ready(
                lambda: bool(
                    driver.execute_script(
                        "return Boolean(window.__typeProbeOk && window.__snapshot);"
                    )
                )
            )
            driver.execute_script(
                "window.__reset(); window.__setTarget(arguments[0]);",
                args.target,
            )

            try:
                wall_s = _input_actions(driver, plan)
                notes.append("BiDi input.performActions completed")
                status = "ok"
            except (ImportError, AttributeError) as exc:
                capability_error = f"{type(exc).__name__}: {exc}"
                notes.append(
                    f"BiDi input unsupported: {capability_error}; selenium_version={selenium_version}"
                )
                wall_s = _record_probe(driver, notes)
                status = "unsupported"
            except Exception as exc:
                capability_error = f"{type(exc).__name__}: {exc}"
                notes.append(
                    f"BiDi input attempt failed: {capability_error}; selenium_version={selenium_version}"
                )
                attribute_error = _installed_input_attribute_error()
                if attribute_error:
                    notes.append(
                        f"BiDi input unsupported: {attribute_error}; selenium_version={selenium_version}"
                    )
                wall_s = _record_probe(driver, notes)
                status = "failed"

            events, final_text = _snapshot(driver, args.target)
            driver.save_screenshot(str(screenshot_path))
        result = common.summarize(events, plan.expected_text, wall_s, final_text, planned)
        # "ok" may only mean the actions did not raise; the text decides.
        if status == "ok" and not (
            result["page"]["exact_match"] and result["page"]["levenshtein"] == 0
        ):
            status = "mismatch"
            notes.append(
                f"typed text differs: levenshtein={result['page']['levenshtein']} "
                f"value_len={result['page']['value_len']}"
            )
        trace_path = common.dump_events("selenium_bidi", args.profile, args.mode, events)
        artifacts["events_json"] = str(trace_path)
        if status == "unsupported":
            notes.append(
                f"timing capability_probe_wall_ms={round(wall_s * 1000, 1)} "
                f"planned_ms={planned['planned_duration_ms']} (typing not performed)"
            )
        else:
            notes.append(
                f"timing planned_ms={planned['planned_duration_ms']} measured_wall_ms={round(wall_s * 1000, 1)}"
            )
        payload = {
            "target": args.target,
            "seed": args.seed,
            "status": status,
            "planned": planned,
            **result,
            "artifacts": artifacts,
            "notes": notes,
        }
        common.write_result("selenium_bidi", args.profile, args.mode, payload)
        print(
            f"runner=selenium_bidi status={status} planned_ms={planned['planned_duration_ms']} "
            f"measured_wall_ms={round(wall_s * 1000, 1)} "
            f"exact_match={result['page']['exact_match']} levenshtein={result['page']['levenshtein']}"
        )
        return 0
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        notes.append(error)
        if events:
            trace_path = common.dump_events("selenium_bidi", args.profile, args.mode, events)
            artifacts["events_json"] = str(trace_path)
        payload = {
            "target": args.target,
            "seed": args.seed,
            "status": "failed",
            "planned": planned,
            "measured": _failed_measured(),
            "page": _empty_page(),
            "artifacts": artifacts,
            "notes": notes,
        }
        common.write_result("selenium_bidi", args.profile, args.mode, payload)
        print(f"runner=selenium_bidi status=failed error={error}")
        return 1
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                pass
        if app_proc is not None and app_proc.poll() is None:
            app_proc.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
