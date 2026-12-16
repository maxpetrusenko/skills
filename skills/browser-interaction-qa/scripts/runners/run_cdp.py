"""Synthetic local typing runner using raw Chrome DevTools Protocol input."""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

import websocket

import common


_PUNCT = {
    " ": (" ", "Space", 32), "!": ("!", "Digit1", 49), '"': ('"', "Quote", 222),
    "#": ("#", "Digit3", 51), "$": ("$", "Digit4", 52), "%": ("%", "Digit5", 53),
    "&": ("&", "Digit7", 55), "'": ("'", "Quote", 222), "(": ("(", "Digit9", 57),
    ")": (")", "Digit0", 48), "*": ("*", "Digit8", 56), "+": ("+", "Equal", 187),
    ",": (",", "Comma", 188), "-": ("-", "Minus", 189), ".": (".", "Period", 190),
    "/": ("/", "Slash", 191), ":": (":", "Semicolon", 186), ";": (";", "Semicolon", 186),
    "<": ("<", "Comma", 188), "=": ("=", "Equal", 187), ">": (">", "Period", 190),
    "?": ("?", "Slash", 191), "@": ("@", "Digit2", 50), "[": ("[", "BracketLeft", 219),
    "\\": ("\\", "Backslash", 220), "]": ("]", "BracketRight", 221), "^": ("^", "Digit6", 54),
    "_": ("_", "Minus", 189), "`": ("`", "Backquote", 192), "{": ("{", "BracketLeft", 219),
    "|": ("|", "Backslash", 220), "}": ("}", "BracketRight", 221), "~": ("~", "Backquote", 192),
}
_NAMED = {
    "Enter": ("Enter", "Enter", 13), "Backspace": ("Backspace", "Backspace", 8),
    "Tab": ("Tab", "Tab", 9), "Escape": ("Escape", "Escape", 27),
    "ArrowLeft": ("ArrowLeft", "ArrowLeft", 37), "ArrowUp": ("ArrowUp", "ArrowUp", 38),
    "ArrowRight": ("ArrowRight", "ArrowRight", 39), "ArrowDown": ("ArrowDown", "ArrowDown", 40),
    "Delete": ("Delete", "Delete", 46), "Home": ("Home", "Home", 36), "End": ("End", "End", 35),
    "PageUp": ("PageUp", "PageUp", 33), "PageDown": ("PageDown", "PageDown", 34),
}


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

    return build_typing_plan(
        text, profile=args.profile, mode=args.mode, seed=args.seed,
        inject_errors=True, typing_target=args.target,
    )


def _planned(stats: dict[str, Any]) -> dict[str, Any]:
    keys = ("planned_wpm", "planned_duration_ms", "iki_mean_ms", "iki_sd_ms", "chars",
            "backspaces", "errors_injected", "corrections", "kspc")
    out = {key: stats.get(key, 0) for key in keys}
    out["pauses"] = dict(stats.get("pauses", {}))
    out["text_sha1"] = stats.get("text_sha1")
    out["effective_wpm"] = stats.get("effective_wpm", 0.0)
    return out


def _key_info(step: Any) -> tuple[str, str, int, str | None]:
    if step.kind == "char":
        char = step.char or ""
        if char in ("\n", "\r"):
            return "Enter", "Enter", 13, "\r"
        if char == "\t":
            return "Tab", "Tab", 9, "\t"
        if len(char) != 1:
            raise ValueError(f"character step is not one code point: {char!r}")
        if char in _PUNCT:
            key, code, vk = _PUNCT[char]
            return key, code, vk, char
        if char.isascii() and char.isalpha():
            return char, f"Key{char.upper()}", ord(char.upper()), char
        if char.isascii() and char.isdigit():
            return char, f"Digit{char}", ord(char), char
        return char, "", ord(char), char
    key = step.key or ""
    if key not in _NAMED:
        raise ValueError(f"unsupported key step: {key!r}")
    dom_key, code, vk = _NAMED[key]
    return dom_key, code, vk, "\r" if key == "Enter" else None


class _CDP:
    def __init__(self, url: str) -> None:
        self.ws = websocket.create_connection(url, timeout=30)
        self.next_id = 0

    def call(self, method: str, params: dict[str, Any] | None = None,
             session_id: str | None = None) -> dict[str, Any]:
        self.next_id += 1
        request: dict[str, Any] = {"id": self.next_id, "method": method}
        if params:
            request["params"] = params
        if session_id:
            request["sessionId"] = session_id
        self.ws.send(json.dumps(request))
        while True:
            response = json.loads(self.ws.recv())
            if response.get("id") != request["id"]:
                continue
            if "error" in response:
                raise RuntimeError(f"CDP {method} failed: {response['error']}")
            return response.get("result", {})

    def close(self) -> None:
        self.ws.close()


def _browser_ws(profile: Path, chrome: subprocess.Popen) -> str:
    active = profile / "DevToolsActivePort"
    deadline = time.time() + 20
    while time.time() < deadline:
        if chrome.poll() is not None:
            raise RuntimeError(f"Chrome exited before DevToolsActivePort (code {chrome.returncode})")
        if active.exists():
            lines = active.read_text().splitlines()
            if len(lines) >= 2 and lines[0].strip() and lines[1].strip():
                return f"ws://127.0.0.1:{lines[0].strip()}{lines[1].strip()}"
        time.sleep(0.1)
    raise TimeoutError("Chrome did not create DevToolsActivePort")


def _eval(cdp: _CDP, session: str, expression: str) -> Any:
    result = cdp.call("Runtime.evaluate", {
        "expression": expression, "returnByValue": True, "awaitPromise": True,
    }, session)
    if result.get("exceptionDetails"):
        raise RuntimeError(f"Runtime.evaluate failed: {result['exceptionDetails']}")
    return result.get("result", {}).get("value")


def _dispatch(cdp: _CDP, session: str, step: Any, kind: str) -> None:
    key, code, vk, text = _key_info(step)
    params: dict[str, Any] = {
        "type": kind, "key": key, "code": code,
        "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk,
    }
    if kind == "keyDown" and text is not None:
        params["text"] = text
        params["unmodifiedText"] = text
    cdp.call("Input.dispatchKeyEvent", params, session)


def _run(cdp: _CDP, session: str, plan: Any) -> None:
    """Type the plan, letting key holds overlap the next keydown (rollover).

    Earlier this slept the full hold inside every interval, doubling the wall
    clock and destroying the cadence the model asked for. Holds are now queued
    and released on their own deadline, exactly like the Playwright lane.
    """
    pending: list[tuple[float, Any]] = []

    def release_due(now: float) -> None:
        while pending and pending[0][0] <= now:
            _, held_step = pending.pop(0)
            _dispatch(cdp, session, held_step, "keyUp")

    for step in plan.steps:
        target = time.monotonic() + max(0.0, float(step.delay_ms)) / 1000.0
        while True:
            now = time.monotonic()
            release_due(now)
            remaining = target - now
            if remaining <= 0:
                break
            time.sleep(min(0.005, remaining))
        if step.kind == "pause":
            continue
        _dispatch(cdp, session, step, "keyDown")
        pending.append((time.monotonic() + max(0.0, float(step.hold_ms)) / 1000.0, step))
        pending.sort(key=lambda item: item[0])
    release_due(float("inf"))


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
    screenshot = out_dir / f"cdp__{args.profile}__{args.mode}.png"
    artifacts: dict[str, str | None] = {"screenshot": str(screenshot), "trace": "", "events_json": None}
    notes = ["synthetic local-app session; raw CDP Input.dispatchKeyEvent"]
    plan = None
    planned = _planned({})
    events: list[dict[str, Any]] = []
    final_text = ""
    wall_s = 0.0
    server = chrome = None
    cdp: _CDP | None = None
    try:
        text = Path(args.text_file).read_text() if args.text_file else common.TEXT_SAMPLE
        plan = _plan(args, text)
        planned = _planned(plan.stats())
        server, base_url = common.start_app_server()
        with common.temp_profile("qa-cdp-") as profile_dir:
            command = [common.CHROME, f"--user-data-dir={profile_dir}", "--remote-debugging-port=0",
                       "--no-first-run", "--no-default-browser-check"]
            if not args.headful:
                command.append("--headless=new")
            command.append("about:blank")
            chrome = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            cdp = _CDP(_browser_ws(Path(profile_dir), chrome))
            target_id = cdp.call("Target.createTarget", {"url": "about:blank"})["targetId"]
            session = cdp.call("Target.attachToTarget", {"targetId": target_id, "flatten": True})["sessionId"]
            cdp.call("Page.enable", session_id=session)
            cdp.call("Runtime.enable", session_id=session)
            cdp.call("Page.navigate", {"url": base_url}, session)
            common.wait_for_page_ready(lambda: bool(_eval(cdp, session,
                "Boolean(window.__typeProbeOk && window.__snapshot)")))
            _eval(cdp, session, f"window.__reset(); window.__setTarget({json.dumps(args.target)}); true")
            started = time.perf_counter()
            _run(cdp, session, plan)
            wall_s = time.perf_counter() - started
            snapshot = _eval(cdp, session, "window.__snapshot()") or {}
            events = snapshot.get("events", [])
            final_text = (snapshot.get("values", {}) or {}).get(args.target, "")
            image = cdp.call("Page.captureScreenshot", {"format": "png"}, session).get("data")
            if image:
                screenshot.write_bytes(base64.b64decode(image))
            cdp.call("Target.closeTarget", {"targetId": target_id})
        summary = common.summarize(events, plan.expected_text, wall_s, final_text, planned)
        trace = common.dump_events("cdp", args.profile, args.mode, events)
        artifacts["events_json"] = str(trace)
        notes.append(f"timing planned_ms={planned['planned_duration_ms']} measured_wall_ms={round(wall_s * 1000, 1)}")
        status = "ok" if summary["page"]["exact_match"] and summary["page"]["levenshtein"] == 0 else "failed"
        payload = {"target": args.target, "seed": args.seed, "status": status, "planned": planned,
                   **summary, "artifacts": artifacts, "notes": notes}
        common.write_result("cdp", args.profile, args.mode, payload, args.out)
        print(f"runner=cdp status={status} planned_ms={planned['planned_duration_ms']} "
              f"measured_wall_ms={round(wall_s * 1000, 1)} exact_match={summary['page']['exact_match']} "
              f"levenshtein={summary['page']['levenshtein']}")
        return 0
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        notes.append(error)
        payload = {"target": args.target, "seed": args.seed, "status": "failed", "planned": planned,
                   "measured": _failed_measured(), "page": _empty_page(), "artifacts": artifacts,
                   "notes": notes}
        common.write_result("cdp", args.profile, args.mode, payload, args.out)
        print(f"runner=cdp status=failed error={error}")
        return 1
    finally:
        if cdp is not None:
            try:
                cdp.close()
            except Exception:
                pass
        if chrome is not None and chrome.poll() is None:
            chrome.terminate()
            try:
                chrome.wait(timeout=5)
            except subprocess.TimeoutExpired:
                chrome.kill()
        if server is not None and server.poll() is None:
            server.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
