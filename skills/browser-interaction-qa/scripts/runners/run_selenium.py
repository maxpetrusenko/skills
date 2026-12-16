"""Synthetic local typing runner using Selenium 4 ActionChains."""

from __future__ import annotations

import argparse
import tempfile
import time
from pathlib import Path
from typing import Any

import common


def _args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", default="careful")
    p.add_argument("--mode", default="compose")
    p.add_argument("--target", default="txt-area")
    p.add_argument("--seed", type=int, default=1234)
    p.add_argument("--text-file")
    p.add_argument("--headful", action="store_true")
    p.add_argument("--out", default=None)
    return p.parse_args()


def _plan(args: argparse.Namespace, text: str):
    import sys

    scripts = str(common.ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    from human_model import build_typing_plan

    return build_typing_plan(text, profile=args.profile, mode=args.mode, seed=args.seed,
                             inject_errors=True, typing_target=args.target)


def _planned(stats: dict[str, Any]) -> dict[str, Any]:
    keys = ("planned_wpm", "planned_duration_ms", "iki_mean_ms", "iki_sd_ms", "chars",
            "backspaces", "errors_injected", "corrections", "kspc")
    out = {key: stats.get(key, 0) for key in keys}
    out["pauses"] = dict(stats.get("pauses", {}))
    out["text_sha1"] = stats.get("text_sha1")
    out["effective_wpm"] = stats.get("effective_wpm", 0.0)
    return out


def _key(step: Any, keys: Any) -> str:
    if step.kind == "char":
        char = step.char or ""
        if char in ("\n", "\r"):
            return keys.ENTER
        if char == "\t":
            return keys.TAB
        if len(char) != 1:
            raise ValueError(f"character step is not one code point: {char!r}")
        return char
    named = {"Enter": keys.ENTER, "Backspace": keys.BACKSPACE, "Tab": keys.TAB,
             "Escape": keys.ESCAPE, "ArrowLeft": keys.ARROW_LEFT, "ArrowUp": keys.ARROW_UP,
             "ArrowRight": keys.ARROW_RIGHT, "ArrowDown": keys.ARROW_DOWN,
             "Delete": keys.DELETE, "Home": keys.HOME, "End": keys.END,
             "PageUp": keys.PAGE_UP, "PageDown": keys.PAGE_DOWN}
    if (step.key or "") not in named:
        raise ValueError(f"unsupported key step: {step.key!r}")
    return named[step.key]


def _empty_page() -> dict[str, Any]:
    return {"events": 0, "keydown": 0, "keyup": 0, "keypress": 0, "beforeinput": 0,
            "input": 0, "paste": 0, "isTrusted_true": 0, "isTrusted_false": 0,
            "paste_events": 0, "final_text": "", "exact_match": False,
            "levenshtein": 0, "value_len": 0}


def _failed_measured() -> dict[str, Any]:
    return {"wall_s": 0.0, "achieved_wpm": 0.0, "iki_mean_ms": 0.0, "iki_sd_ms": 0.0,
            "iki_p95_ms": 0.0, "sched_vs_actual_ms": None, "steps": 0, "steps_per_s": 0.0}


def main() -> int:
    args = _args()
    out_dir = Path(args.out) if args.out else common.RESULTS
    out_dir.mkdir(parents=True, exist_ok=True)
    screenshot = out_dir / f"selenium_actions__{args.profile}__{args.mode}.png"
    artifacts: dict[str, str | None] = {"screenshot": str(screenshot), "trace": "", "events_json": None}
    notes = ["synthetic local-app session; Selenium 4 ActionChains"]
    plan = None
    planned = _planned({})
    events: list[dict[str, Any]] = []
    final_text = ""
    wall_s = 0.0
    server = driver = None
    try:
        text = Path(args.text_file).read_text() if args.text_file else common.TEXT_SAMPLE
        plan = _plan(args, text)
        planned = _planned(plan.stats())
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.common.action_chains import ActionChains
        from selenium.webdriver.common.keys import Keys

        server, base_url = common.start_app_server()
        options = Options()
        options.binary_location = common.CHROME
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")
        if not args.headful:
            options.add_argument("--headless=new")
        with common.temp_profile("qa-selenium-") as profile_dir:
            options.add_argument(f"--user-data-dir={profile_dir}")
            driver = webdriver.Chrome(options=options)
            driver.set_page_load_timeout(30)
            driver.get(base_url)
            common.wait_for_page_ready(lambda: bool(driver.execute_script(
                "return Boolean(window.__typeProbeOk && window.__snapshot);")))
            driver.execute_script("window.__reset(); window.__setTarget(arguments[0]);", args.target)
            started = time.perf_counter()
            for step in plan.steps:
                common.human_wait(step.delay_ms)
                if step.kind == "pause":
                    continue
                ActionChains(driver).key_down(_key(step, Keys)).pause(
                    step.hold_ms / 1000.0
                ).key_up(_key(step, Keys)).perform()
            wall_s = time.perf_counter() - started
            snapshot = driver.execute_script("return window.__snapshot();") or {}
            events = snapshot.get("events", [])
            final_text = (snapshot.get("values", {}) or {}).get(args.target, "")
            driver.save_screenshot(str(screenshot))
        summary = common.summarize(events, plan.expected_text, wall_s, final_text, planned)
        trace = common.dump_events("selenium_actions", args.profile, args.mode, events)
        artifacts["events_json"] = str(trace)
        notes.append(f"timing planned_ms={planned['planned_duration_ms']} measured_wall_ms={round(wall_s * 1000, 1)}")
        status = "ok" if summary["page"]["exact_match"] and summary["page"]["levenshtein"] == 0 else "failed"
        payload = {"target": args.target, "seed": args.seed, "status": status, "planned": planned,
                   **summary, "artifacts": artifacts, "notes": notes}
        common.write_result("selenium_actions", args.profile, args.mode, payload, args.out)
        print(f"runner=selenium_actions status={status} planned_ms={planned['planned_duration_ms']} "
              f"measured_wall_ms={round(wall_s * 1000, 1)} exact_match={summary['page']['exact_match']} "
              f"levenshtein={summary['page']['levenshtein']}")
        return 0
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        notes.append(error)
        payload = {"target": args.target, "seed": args.seed, "status": "failed", "planned": planned,
                   "measured": _failed_measured(), "page": _empty_page(), "artifacts": artifacts,
                   "notes": notes}
        common.write_result("selenium_actions", args.profile, args.mode, payload, args.out)
        print(f"runner=selenium_actions status=failed error={error}")
        return 1
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                pass
        if server is not None and server.poll() is None:
            server.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
