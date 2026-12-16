"""Tests for the fast path: scripts/type_text.py.

The dry run is pure model (no browser). The real run drives Chrome through the
same keystroke loop the benchmark measures, so a regression in the fast path is
caught here rather than discovered on a live page.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.runners import common  # noqa: E402

PY = ROOT / ".venv" / "bin" / "python"
SCRIPT = ROOT / "scripts" / "type_text.py"


def run_cli(*args: str, timeout: float = 300.0) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(PY), str(SCRIPT), *args], cwd=ROOT, capture_output=True, text=True, timeout=timeout
    )


def test_dry_run_prints_a_schedule_without_launching_a_browser(tmp_path):
    body = "Forty signups in week one, forty-five in week two.\n"
    text_file = tmp_path / "idea.txt"
    text_file.write_text(body, encoding="utf-8")
    completed = run_cli("--text-file", str(text_file), "--dry-run", "--profile", "rushed")
    assert completed.returncode == 0, completed.stderr
    plan = json.loads(completed.stdout)
    assert plan["chars"] == len(body)
    assert plan["lines"] == body.count("\n") + 1
    assert 0 < plan["duration_s"] < 120
    assert plan["keystrokes"] >= plan["chars"]
    assert plan["wpm_effective"] <= plan["wpm_target"] + 20


def test_stdin_text_is_accepted():
    completed = subprocess.run(
        [str(PY), str(SCRIPT), "--dry-run"],
        cwd=ROOT, input="piped in, not pasted\n", capture_output=True, text=True, timeout=120,
    )
    assert completed.returncode == 0, completed.stderr
    assert json.loads(completed.stdout)["chars"] == 21


@pytest.fixture(scope="module")
def server():
    proc, base_url = common.start_app_server()
    yield base_url
    try:
        proc.terminate()
    except Exception:
        pass


def test_real_run_types_the_exact_text(server, tmp_path):
    target_text = "Week two: 45 attendees, 5 payment updates."
    text_file = tmp_path / "short.txt"
    text_file.write_text(target_text, encoding="utf-8")
    completed = run_cli(
        "--url", server, "--selector", "#txt-area",
        "--text-file", str(text_file), "--profile", "rushed",
    )
    assert completed.returncode == 0, completed.stderr
    summary = json.loads(completed.stdout)
    assert summary["status"] == "ok"
    assert summary["exact_match"] is True
    assert summary["levenshtein"] == 0
    assert summary["value_len"] == len(target_text)
    # the point of the lane: it takes real time, it does not paste
    assert summary["wall_s"] > 1.0
