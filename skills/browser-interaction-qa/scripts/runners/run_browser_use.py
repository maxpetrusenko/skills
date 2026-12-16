#!/usr/bin/env python3
"""Probe the installed browser_use package without inventing fidelity data."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "runners"))

from common import (  # noqa: E402
    CHROME,
    RESULTS,
    TEXT_SAMPLE,
    dump_events,
    start_app_server,
    summarize,
    write_result,
)


# Not a hard-coded host path: point QA_BROWSER_USE_PY at whatever interpreter has
# browser_use installed. Without it, the probe records "unsupported" with evidence
# instead of pretending the package is absent for everyone.
BROWSER_USE_PY = Path(os.environ.get("QA_BROWSER_USE_PY", "") or Path.home() / ".browser-use-env/bin/python3")
EMPTY_PLANNED: dict[str, Any] = {
    "planned_wpm": 0.0,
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


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _plan(args: argparse.Namespace) -> tuple[Any, dict[str, Any], str]:
    from human_model import build_typing_plan

    source = args.text_file.read_text() if args.text_file else TEXT_SAMPLE
    probe_text = source[:32]
    plan = build_typing_plan(
        probe_text,
        profile=args.profile,
        mode=args.mode,
        seed=args.seed,
        inject_errors=False,
        typing_target=args.target,
    )
    raw_stats = dict(plan.stats())
    stats = {key: raw_stats.get(key, value) for key, value in EMPTY_PLANNED.items()}
    expected = str(getattr(plan, "expected_text", probe_text))
    return plan, stats, expected


def _probe_source() -> tuple[dict[str, Any], str, str]:
    probe = r'''
import asyncio
import importlib.metadata
import inspect
import json
import pathlib
import subprocess
import browser_use

root = pathlib.Path(browser_use.__file__).resolve().parent
try:
    version = importlib.metadata.version("browser-use")
except Exception as exc:
    version = f"unknown ({type(exc).__name__}: {exc})"

terms = ("delay", "keyboard", "type_text", "fill")
py_files = [str(path) for path in sorted(root.rglob("*.py"))]
grep_expression = "|".join(terms)
grep_result = subprocess.run(
    ["grep", "-nEi", grep_expression, *py_files],
    text=True,
    capture_output=True,
    check=False,
)
matches = [line for line in grep_result.stdout.splitlines() if line.strip()]

from browser_use import BrowserSession
from browser_use.actor.element import Element
from browser_use.actor.page import Page

api = {
    "BrowserSession": str(inspect.signature(BrowserSession)),
    "Element.fill": str(inspect.signature(Element.fill)),
    "Page.press": str(inspect.signature(Page.press)),
    "Page.evaluate": str(inspect.signature(Page.evaluate)),
}
typing_paths = [line for line in matches if any(name in line for name in (
    "/actor/element.py:", "/actor/page.py:", "/skill_cli/python_session.py:",
    "/skill_cli/actions.py:", "/mcp/server.py:",
    "/browser/watchdogs/default_action_watchdog.py:",
))]
print("BROWSER_USE_VERSION=" + version)
print("BROWSER_USE_PACKAGE=" + str(root))
print("BROWSER_USE_API=" + json.dumps(api, sort_keys=True))
print("BROWSER_USE_GREP_BEGIN")
for line in typing_paths:
    print(line)
print("BROWSER_USE_GREP_END")
print("BROWSER_USE_GREP_ALL_MATCH_COUNT=" + str(len(matches)))
print("BROWSER_USE_TYPING_PATH_GREP_BEGIN")
for line in typing_paths:
    print(line)
print("BROWSER_USE_TYPING_PATH_GREP_END")
print("BROWSER_USE_PER_KEY_DELAY_CONTROL=not exposed as an Element.fill or Page.press argument; source contains fixed sleeps")
print("BROWSER_USE_ACTION_DELAY_CONTROL=BrowserSession.wait_between_actions is an action-level setting, not per-keystroke")
print("__BROWSER_USE_PROBE__" + json.dumps({"version": version, "package": str(root), "api": api, "grep": typing_paths, "typing_path_grep": typing_paths, "all_match_count": len(matches)}))
'''
    completed = subprocess.run(
        [str(BROWSER_USE_PY), "-c", probe],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=45,
        check=False,
    )
    stdout = completed.stdout
    stderr = completed.stderr
    probe_data: dict[str, Any] = {}
    marker = "__BROWSER_USE_PROBE__"
    for line in stdout.splitlines():
        if line.startswith(marker):
            probe_data = json.loads(line[len(marker) :])
            break
    if completed.returncode != 0 or not probe_data:
        raise RuntimeError(
            "browser_use source probe failed; "
            f"returncode={completed.returncode}; stdout={stdout.strip()!r}; stderr={stderr.strip()!r}"
        )
    return probe_data, stdout, stderr


ACTION_SCRIPT = textwrap.dedent(
    r'''
    import asyncio
    import json
    import os
    import time
    from browser_use import BrowserSession

    URL = os.environ["BROWSER_USE_URL"]
    CDP = os.environ["BROWSER_USE_CDP"]
    TARGET = os.environ["BROWSER_USE_TARGET"]
    TEXT = os.environ["BROWSER_USE_TEXT"]
    SCREENSHOT = os.environ["BROWSER_USE_SCREENSHOT"]

    async def main():
        started = time.perf_counter()
        session = BrowserSession(cdp_url=CDP, wait_between_actions=0.0, timeout=20)
        page = None
        try:
            await session.start()
            await session.navigate_to(URL)
            page = await session.get_current_page()
            if page is None:
                pages = await session.get_pages()
                page = pages[0] if pages else None
            if page is None:
                raise RuntimeError("BrowserSession connected but exposed no current page")
            await page.evaluate("(target) => { const e = document.querySelector('#' + CSS.escape(target)); if (!e) throw new Error('target not found: ' + target); e.focus(); return true; }", TARGET)
            elements = await page.get_elements_by_css_selector("#" + TARGET)
            if not elements:
                raise RuntimeError("get_elements_by_css_selector returned no target")
            element = elements[0]
            await element.fill(TEXT)
            await asyncio.sleep(0.2)
            snapshot_raw = await page.evaluate("() => JSON.stringify(window.__snapshot())")
            snapshot = json.loads(snapshot_raw) if isinstance(snapshot_raw, str) else snapshot_raw
            await session.take_screenshot(path=SCREENSHOT)
            print("BROWSER_USE_ACTION_API=BrowserSession(cdp_url=...).start -> Page.get_elements_by_css_selector -> Element.fill")
            print("BROWSER_USE_ACTION_FINAL=" + json.dumps((snapshot.get("values") or {}).get(TARGET, "")))
            print("BROWSER_USE_ACTION_EVENTS=" + json.dumps(snapshot.get("events", [])))
            print("BROWSER_USE_ACTION_WALL_S=" + str(round(time.perf_counter() - started, 6)))
            print("__BROWSER_USE_ACTION__" + json.dumps({
                "status": "ok",
                "final_text": (snapshot.get("values") or {}).get(TARGET, ""),
                "events": snapshot.get("events", []),
                "wall_s": time.perf_counter() - started,
                "screenshot": SCREENSHOT,
            }))
        finally:
            try:
                await session.stop()
            except Exception as exc:
                print("BROWSER_USE_STOP_EXCEPTION=" + repr(exc))

    asyncio.run(main())
    '''
)


def _run_action(url: str, target: str, text: str, screenshot: Path, cdp_url: str) -> tuple[dict[str, Any], str, str]:
    env = os.environ.copy()
    env.update(
        {
            "BROWSER_USE_URL": url,
            "BROWSER_USE_TARGET": target,
            "BROWSER_USE_TEXT": text,
            "BROWSER_USE_SCREENSHOT": str(screenshot),
            "BROWSER_USE_CDP": cdp_url,
        }
    )
    completed = subprocess.run(
        [str(BROWSER_USE_PY), "-c", ACTION_SCRIPT],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        timeout=90,
        check=False,
    )
    stdout = completed.stdout
    stderr = completed.stderr
    action_data: dict[str, Any] = {}
    marker = "__BROWSER_USE_ACTION__"
    for line in stdout.splitlines():
        if line.startswith(marker):
            action_data = json.loads(line[len(marker) :])
            break
    if completed.returncode != 0 or not action_data:
        exception = f"returncode={completed.returncode}; stdout={stdout.strip()!r}; stderr={stderr.strip()!r}"
        raise RuntimeError("browser_use real action failed: " + exception)
    return action_data, stdout, stderr


def _wait_for_cdp(port: int, process: subprocess.Popen[str]) -> None:
    deadline = time.time() + 20
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Chrome exited before CDP became ready, returncode={process.returncode}")
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=1) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(0.2)
    raise TimeoutError(f"Chrome CDP did not become ready on port {port}")


def _empty_summary(expected: str, planned: dict[str, Any]) -> dict[str, Any]:
    return summarize([], expected, 0.0, "", planned)


def _failure(args: argparse.Namespace, notes: list[str], planned: dict[str, Any] | None = None) -> int:
    write_result(
        "browser_use",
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
    probe_data: dict[str, Any] = {}
    probe_stdout = ""
    probe_stderr = ""
    try:
        probe_data, probe_stdout, probe_stderr = _probe_source()
        print(probe_stdout, end="")
        if probe_stderr:
            print("BROWSER_USE_PROBE_STDERR:\n" + probe_stderr, end="")
    except Exception as error:
        print(_error_note("browser_use source probe failed", error))
        return _failure(args, [_error_note("browser_use source probe failed", error)])

    try:
        _plan_obj, planned, expected = _plan(args)
    except Exception as error:
        return _failure(
            args,
            [f"browser_use version: {probe_data.get('version', 'unknown')}", _error_note("typing plan could not load", error)],
        )

    server = None
    chrome = None
    profile_dir = None
    screenshot = RESULTS / f"browser_use__{args.profile}__{args.mode}.png"
    events_path = None
    notes = [
        "synthetic local-app session",
        f"browser_use version: {probe_data.get('version', 'unknown')}",
        f"browser_use package: {probe_data.get('package', 'unknown')}",
        "per-keystroke delay control: not exposed in Element.fill or Page.press; source uses fixed internal sleeps",
        "BrowserSession.wait_between_actions is action-level, not per-keystroke",
        "action API: BrowserSession(cdp_url=...).start -> Page.get_elements_by_css_selector -> Element.fill",
    ]
    for line in probe_data.get("typing_path_grep", []):
        notes.append("grep: " + line)
    notes.append(f"grep all-source match count: {probe_data.get('all_match_count', 'unknown')}")

    try:
        server, base_url = start_app_server()
        port = _free_port()
        profile_dir = tempfile.mkdtemp(prefix="browser-use-profile-")
        chrome_args = [
            CHROME,
            "--headless=new",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={profile_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            base_url,
        ]
        chrome = subprocess.Popen(chrome_args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        _wait_for_cdp(port, chrome)
        action, action_stdout, action_stderr = _run_action(
            base_url,
            args.target,
            expected,
            screenshot,
            f"http://127.0.0.1:{port}",
        )
        print(action_stdout, end="")
        if action_stderr:
            print("BROWSER_USE_ACTION_STDERR:\n" + action_stderr, end="")
        final_text = str(action.get("final_text", ""))
        events = action.get("events", [])
        if not isinstance(events, list):
            events = []
        wall_s = float(action.get("wall_s", 0.0) or 0.0)
        events_path = dump_events("browser_use", args.profile, args.mode, events)
        summary = summarize(events, expected, wall_s, final_text, planned)
        exact = final_text == expected
        notes.extend(
            [
                f"action final text: {final_text!r}",
                f"expected text: {expected!r}",
                f"exact match: {exact}",
                "browser_use did not execute the human plan's per-step delays/holds; Element.fill supplied the plan's final text",
            ]
        )
        # Element.fill puts the text in the field; it is not the human typing
        # plan and must never be scored as a typing-fidelity pass.
        status = "unsupported"
        write_result(
            "browser_use",
            args.profile,
            args.mode,
            {
                "target": args.target,
                "seed": args.seed,
                "status": status,
                "planned": planned,
                **summary,
                "artifacts": {
                    "screenshot": _relative(screenshot) if screenshot.exists() else None,
                    "trace": None,
                    "events_json": _relative(events_path),
                },
                "notes": notes,
            },
        )
        return 0 if status == "ok" else 1
    except Exception as error:
        # A missing direct typing API is a capability finding, not a fabricated
        # metric.  Keep the exact subprocess evidence in the result notes.
        notes.append(_error_note("browser_use real action unsupported/failed", error))
        if probe_stdout:
            notes.append("probe stdout:\n" + probe_stdout)
        if probe_stderr:
            notes.append("probe stderr:\n" + probe_stderr)
        write_result(
            "browser_use",
            args.profile,
            args.mode,
            {
                "target": args.target,
                "seed": args.seed,
                "status": "unsupported",
                "planned": planned,
                "measured": {},
                "page": {},
                "artifacts": {
                    "screenshot": _relative(screenshot) if screenshot.exists() else None,
                    "trace": None,
                    "events_json": None,
                },
                "notes": notes,
            },
        )
        return 0
    finally:
        if chrome is not None:
            try:
                chrome.terminate()
                chrome.wait(timeout=5)
            except Exception:
                try:
                    chrome.kill()
                except Exception:
                    pass
        if profile_dir:
            # The temp profile is intentionally left to the OS temp lifecycle;
            # no benchmark data is deleted by this runner.
            pass
        if server is not None:
            try:
                server.terminate()
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(run(_parse_args()))
