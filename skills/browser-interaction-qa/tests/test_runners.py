"""Runner-level tests: execute the real runners, not just the model.

Every earlier test exercised `human_model` and trusted the runners to translate
it correctly — which is how a Shift/layout bug that lowercased every capital
survived a green suite. These tests run the actual runners against the local app
and read the JSON they write.

Slow-ish by design (two real browser sessions, ~60 s). Run with:
    .venv/bin/python -m pytest tests/test_runners.py -q
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PY = ROOT / ".venv" / "bin" / "python"
PYTHON_RUNNERS = {
    "playwright": "scripts/runners/run_playwright.py",
    "cdp": "scripts/runners/run_cdp.py",
}
TEXT = 'Shift keys matter: "Quotes" — and capitals too.'


@pytest.fixture(scope="module")
def text_file(tmp_path_factory):
    path = tmp_path_factory.mktemp("texts") / "runner_text.txt"
    path.write_text(TEXT, encoding="utf-8")
    return path


@pytest.fixture(scope="module")
def out_dir(tmp_path_factory):
    return tmp_path_factory.mktemp("runner_results")


@pytest.mark.parametrize("runner", sorted(PYTHON_RUNNERS))
def test_runner_types_the_text_exactly(runner, text_file, out_dir):
    cmd = [
        str(PY), str(ROOT / PYTHON_RUNNERS[runner]),
        "--profile", "careful", "--mode", "compose", "--target", "txt-area",
        "--seed", "11", "--text-file", str(text_file), "--out", str(out_dir),
    ]
    completed = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=420)
    result = out_dir / f"{runner}__careful__compose.json"
    assert result.exists(), f"{runner} wrote no result file\n{completed.stdout}\n{completed.stderr}"
    payload = json.loads(result.read_text())

    page = payload["page"]
    assert page["final_text"] == TEXT, f"{runner} mangled the text: {page['final_text']!r}"
    assert page["exact_match"] is True
    assert page["levenshtein"] == 0
    assert page["paste"] == 0, "a keystroke lane must never emit a paste event"
    assert page["isTrusted_true"] > 0
    # capitals and curly quotes must not crash or silently lowercase the run
    assert payload["status"] == "ok"
    assert completed.returncode == 0


def test_shifted_capitals_and_curly_quotes_are_disclosed(text_file, out_dir):
    """Non-US-layout characters are typed without key events — and said so."""
    result = out_dir / "playwright__careful__compose.json"
    if not result.exists():
        pytest.skip("playwright runner result not available")
    notes = " ".join(json.loads(result.read_text())["notes"])
    assert "outside the US layout" in notes
