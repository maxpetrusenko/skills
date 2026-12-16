"""Shared helpers for browser-interaction-qa runners.

Do not change the public names here — every runner imports them.

Design notes
------------
* Everything is local: the test app is served from scripts/app on 127.0.0.1 only.
* Results are one JSON per (runner, profile, mode) run, schema fixed in CONTRACTS.md §4.
* The page itself records every DOM event (window.__events); runners never invent numbers.
"""

from __future__ import annotations

import contextlib
import json
import math
import os
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[2]          # .../browser-interaction-qa
APP_DIR = ROOT / "scripts" / "app"
BENCH = ROOT / "bench"
RESULTS = BENCH / "results"
TRACES = BENCH / "traces"
VENV_PY = ROOT / ".venv" / "bin" / "python"
CHROME = os.environ.get(
    "QA_CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
)

for _p in (RESULTS, TRACES):
    _p.mkdir(parents=True, exist_ok=True)

TEXT_SAMPLE = (
    "Week one of the workshop series closed with forty signups on the tracker. "
    "I imported the CSV into FileMaker and mapped every column by hand, then built a list layout "
    "sorted by signup date so the front desk could work from a single view.\n\n"
    "Week two arrived with the same forty people plus five new ones, and the payment column had "
    "changed for five attendees. The import script matches on email, updates the existing record, "
    "and creates a record only when the email is new. After the run I checked the totals in Numbers: "
    "forty five attendees, five payment updates, no duplicates.\n\n"
    "Next I want the PDF export to carry the same sort order as the layout, because the printed list "
    "is what the door volunteer actually uses on the night."
)


# --------------------------------------------------------------------------- app server
def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def app_responds(port: int, timeout_s: float = 2.0) -> bool:
    """Does the port actually answer HTTP? A wedged listener is not a server."""
    import urllib.error
    import urllib.request

    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=timeout_s) as response:
            return response.status < 500
    except (urllib.error.URLError, OSError, ValueError):
        return False


def reap_port(port: int) -> list[str]:
    """Kill whatever holds the port so a fresh server can bind. Returns what was killed."""
    killed: list[str] = []
    try:
        listing = subprocess.run(
            ["lsof", "-ti", f"tcp:{port}", "-sTCP:LISTEN"], capture_output=True, text=True, timeout=10
        )
    except (OSError, subprocess.SubprocessError):
        return killed
    mine = {str(os.getpid()), str(os.getppid())}
    for pid in [line.strip() for line in listing.stdout.splitlines() if line.strip()]:
        if pid in mine:
            # lsof lists whoever holds the socket, and that can be this process
            # (or its parent test runner). Never reap ourselves.
            continue
        killed.append(pid)
        for signal_name in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.kill(int(pid), signal_name)
            except (ProcessLookupError, PermissionError, ValueError):
                break
            time.sleep(0.2)
            if not _port_free(port):
                continue
            break
    deadline = time.time() + 5.0
    while time.time() < deadline and not _port_free(port):
        time.sleep(0.1)
    return killed


def start_app_server(port: int = 8811, timeout_s: float = 15.0) -> tuple[subprocess.Popen, str]:
    """Start scripts/app/serve.py (or plain http.server if absent). Returns (proc, base_url).

    A listener is reused only when it answers HTTP. A process that holds the port
    but never replies (seen here after a killed run) is reaped first: otherwise
    every run downstream fails with ERR_EMPTY_RESPONSE and looks like a driver bug.
    """
    url = f"http://127.0.0.1:{port}/"
    if not _port_free(port):
        if app_responds(port):
            return subprocess.Popen(["true"]), url
        reaped = reap_port(port)
        if reaped:
            print(f"reaped wedged listener on :{port} (pid {', '.join(reaped)})", file=sys.stderr)
    serve = APP_DIR / "serve.py"
    if serve.exists():
        cmd = [str(VENV_PY) if VENV_PY.exists() else sys.executable, str(serve), "--port", str(port)]
    else:
        cmd = [str(VENV_PY) if VENV_PY.exists() else sys.executable, "-m", "http.server",
               str(port), "--bind", "127.0.0.1", "--directory", str(APP_DIR)]
    # DEVNULL, not PIPE: a piped server nobody reads blocks on a full pipe buffer
    # after enough requests, which looks exactly like a dead server on the port.
    proc = subprocess.Popen(
        cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True
    )
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"app server exited with code {proc.returncode} before serving :{port}")
        if app_responds(port, timeout_s=1.0):
            return proc, url
        time.sleep(0.15)
    proc.terminate()
    raise RuntimeError(f"app server did not come up on port {port}")


# --------------------------------------------------------------------------- metrics
def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def iki_stats(times_ms: Iterable[float], burst_gap_ms: float = 1000.0) -> dict[str, float]:
    """Inter-keystroke intervals (ms) -> mean/sd/p95. Needs >= 2 events.

    Two views are reported because they answer different questions:
    `mean`/`sd`/`p95`/`n` cover every gap including thinking pauses, while
    `burst_mean`/`burst_sd`/`burst_n` keep only gaps inside a typing burst
    (<= burst_gap_ms). The behaviour model plans burst IKIs, so only the burst
    view is comparable with `planned.iki_mean_ms`; comparing the raw mean
    against the plan is what makes naive benchmarks look like the tool is slow.
    """
    ts = sorted(times_ms)
    if len(ts) < 2:
        return {"mean": 0.0, "sd": 0.0, "p95": 0.0, "n": len(ts),
                "burst_mean": 0.0, "burst_sd": 0.0, "burst_n": 0}
    ikis = [b - a for a, b in zip(ts, ts[1:]) if b >= a]
    if not ikis:
        return {"mean": 0.0, "sd": 0.0, "p95": 0.0, "n": 0,
                "burst_mean": 0.0, "burst_sd": 0.0, "burst_n": 0}
    ikis_sorted = sorted(ikis)
    p95 = ikis_sorted[min(len(ikis_sorted) - 1, int(round(0.95 * (len(ikis_sorted) - 1))))]
    burst = [gap for gap in ikis if gap <= burst_gap_ms]
    return {
        "mean": round(statistics.fmean(ikis), 2),
        "sd": round(statistics.pstdev(ikis), 2) if len(ikis) > 1 else 0.0,
        "p95": round(p95, 2),
        "n": len(ikis),
        "burst_mean": round(statistics.fmean(burst), 2) if burst else 0.0,
        "burst_sd": round(statistics.pstdev(burst), 2) if len(burst) > 1 else 0.0,
        "burst_n": len(burst),
    }


def aggregate_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Counters + keydown timeline from the page-side event log."""
    counts: dict[str, int] = {}
    trusted_true = trusted_false = 0
    keydowns: list[float] = []
    for e in events:
        t = e.get("type", "?")
        counts[t] = counts.get(t, 0) + 1
        if e.get("isTrusted") is True:
            trusted_true += 1
        elif e.get("isTrusted") is False:
            trusted_false += 1
        if t == "keydown":
            keydowns.append(float(e.get("t", 0.0)))
    return {
        "counts": counts,
        "keydowns": keydowns,
        "isTrusted_true": trusted_true,
        "isTrusted_false": trusted_false,
        "events": len(events),
    }


def summarize(events: list[dict[str, Any]], expected_text: str, wall_s: float,
              final_text: str, planned: dict[str, Any] | None = None) -> dict[str, Any]:
    agg = aggregate_events(events)
    counts = agg["counts"]
    iki = iki_stats(agg["keydowns"])
    chars = max(1, len(expected_text))
    measured = {
        "wall_s": round(wall_s, 3),
        "achieved_wpm": round(len(final_text) / 5.0 / (wall_s / 60.0), 2) if wall_s > 0 else 0.0,
        # burst IKI is the number comparable with planned.iki_mean_ms; the
        # all-gaps view is reported separately so nobody compares the wrong pair.
        "iki_mean_ms": iki["burst_mean"] or iki["mean"],
        "iki_sd_ms": iki["burst_sd"] if iki["burst_mean"] else iki["sd"],
        "iki_p95_ms": iki["p95"],
        "iki_n": iki["burst_n"],
        "iki_all_mean_ms": iki["mean"],
        "iki_all_sd_ms": iki["sd"],
        "keystrokes": counts.get("keydown", 0),
        "keystrokes_per_char": round(counts.get("keydown", 0) / chars, 3),
        "sched_vs_actual_ms": None,
        "steps": counts.get("keydown", 0) + counts.get("input", 0),
        "steps_per_s": round((counts.get("keydown", 0) + counts.get("input", 0)) / wall_s, 2) if wall_s else 0.0,
    }
    if planned and planned.get("planned_duration_ms") and wall_s:
        measured["sched_vs_actual_ms"] = round(wall_s * 1000 - planned["planned_duration_ms"], 1)
    page = {
        "events": agg["events"],
        "keydown": counts.get("keydown", 0),
        "keyup": counts.get("keyup", 0),
        "keypress": counts.get("keypress", 0),
        "beforeinput": counts.get("beforeinput", 0),
        "input": counts.get("input", 0),
        "paste": counts.get("paste", 0),
        "paste_events": counts.get("paste", 0),
        "isTrusted_true": agg["isTrusted_true"],
        "isTrusted_false": agg["isTrusted_false"],
        "final_text": final_text,
        "value_len": len(final_text),
        "exact_match": final_text == expected_text,
        "levenshtein": levenshtein(expected_text, final_text),
    }
    return {"measured": measured, "page": page}


# --------------------------------------------------------------------------- results
def result_path(runner: str, profile: str, mode: str, suffix: str = "") -> Path:
    return RESULTS / f"{runner}__{profile}__{mode}{suffix}.json"


@contextlib.contextmanager
def temp_profile(prefix: str):
    """Throwaway Chrome profile dir whose cleanup can never fail a run.

    `tempfile.TemporaryDirectory` raises OSError(66, 'Directory not empty') when
    Chrome is still flushing files at exit, which turned a perfectly good typing
    run into a "failed" row. Cleanup here is best effort: a leftover directory in
    TMPDIR costs nothing, a lost measurement costs a whole matrix row.
    """
    path = Path(tempfile.mkdtemp(prefix=prefix))
    try:
        yield str(path)
    finally:
        shutil.rmtree(path, ignore_errors=True)


def write_result(
    runner: str,
    profile: str,
    mode: str,
    payload: dict[str, Any],
    out_dir: str | Path | None = None,
    suffix: str = "",
) -> Path:
    """Write the result JSON, honouring --out so tests and one-off runs stay isolated."""
    path = result_path(runner, profile, mode, suffix)
    if out_dir:
        target = Path(out_dir).expanduser().resolve()
        target.mkdir(parents=True, exist_ok=True)
        path = target / path.name
    payload = {"runner": runner, "profile": profile, "mode": mode, **payload}
    path.write_text(json.dumps(payload, indent=2))
    return path


def dump_events(runner: str, profile: str, mode: str, events: list[dict[str, Any]]) -> Path:
    path = TRACES / f"{runner}__{profile}__{mode}.events.json"
    # final_text can be huge; keep it but trimmed
    slim = []
    for e in events:
        e2 = dict(e)
        if isinstance(e2.get("value"), str) and len(e2["value"]) > 20000:
            e2["value"] = e2["value"][:20000]
        slim.append(e2)
    path.write_text(json.dumps(slim))
    return path


def wait_for_page_ready(page_eval, timeout_s: float = 20.0) -> None:
    """Poll a driver-supplied zero-arg callable that returns a truthy page state."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            if page_eval():
                return
        except Exception:
            pass
        time.sleep(0.2)
    raise TimeoutError("page never became ready")


_SLEEP_OVERHEAD_MS: float | None = None


def _calibrate_sleep() -> float:
    """Measure how late `time.sleep` actually returns on this machine.

    On this host every `time.sleep()` returns ~65 ms late (App Nap / Darwin
    timer granularity under a terminal). With ~110 waits per run that is 7-8 s of
    pure phantom drift, which made Playwright look like it could not hold a
    schedule while Puppeteer (node timers) looked perfect. The offset is measured
    once per process and subtracted, then the last ~2 ms are spun.
    """
    global _SLEEP_OVERHEAD_MS
    if _SLEEP_OVERHEAD_MS is not None:
        return _SLEEP_OVERHEAD_MS
    probe_ms = 10.0
    rounds = 10
    started = time.perf_counter()
    for _ in range(rounds):
        time.sleep(probe_ms / 1000.0)
    actual_ms = (time.perf_counter() - started) * 1000.0 / rounds
    _SLEEP_OVERHEAD_MS = max(0.0, min(250.0, actual_ms - probe_ms))
    return _SLEEP_OVERHEAD_MS


def human_wait(ms: float) -> None:
    """Wait `ms` accurately despite this machine's sleep overshoot.

    Measured on macOS 26: `time.sleep()` returns ~45-70 ms late, every call, and
    the offset is not constant enough to subtract once. A run of a few hundred
    keys therefore drifts by many seconds and the tool that "cannot hold a
    schedule" is the clock, not the driver. So: sleep only while more than 150 ms
    remain (leaving a 70 ms margin for the overshoot), then yield-spin to the
    deadline. Error lands in the low single-digit ms; the spin is negligible
    because the average keystroke interval is ~240 ms.
    """
    if not ms or ms <= 0:
        return
    target = time.perf_counter() + ms / 1000.0
    while True:
        left = target - time.perf_counter()
        if left <= 0.0:
            return
        if left > 0.15:
            time.sleep(left - 0.07)
        else:
            time.sleep(0)
