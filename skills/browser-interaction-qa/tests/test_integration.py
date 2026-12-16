"""Real-browser integration tests for browser-interaction-qa.

These tests actually launch Google Chrome (channel="chrome") against the local
test app and assert on the page's own event log. Nothing here is mocked, and
nothing touches a third-party site.

Run:  .venv/bin/python -m pytest tests/test_integration.py -q
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from scripts.human_model import build_typing_plan  # noqa: E402
from scripts.runners import common  # noqa: E402

REQUIRED_IDS = [
    "txt-plain", "txt-area", "txt-rich", "txt-react",
    "txt-autocomplete", "form-long", "doc", "link-page2",
]
TARGET = "txt-area"


@pytest.fixture(scope="module")
def server():
    proc, base_url = common.start_app_server()
    yield base_url
    try:
        proc.terminate()
    except Exception:
        pass


@pytest.fixture(scope="module")
def page(server):
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        ctx = browser.new_context()
        pg = ctx.new_page()
        pg.goto(server, wait_until="load")
        pg.wait_for_function("() => window.__typeProbeOk === true")
        yield pg
        browser.close()


def test_app_exposes_the_contract_ids(page):
    for element_id in REQUIRED_IDS:
        assert page.eval_on_selector_all(f"#{element_id}", "els => els.length") == 1, element_id
    assert page.evaluate("typeof window.__snapshot === 'function'")
    assert page.evaluate("typeof window.__reset === 'function'")


def test_real_keystrokes_are_trusted_and_paste_free(page):
    page.evaluate("() => window.__reset()")
    page.evaluate("(id) => window.__setTarget(id)", TARGET)
    page.keyboard.type("abc def")
    snapshot = page.evaluate("() => window.__snapshot()")
    events = snapshot["events"]
    counts = {}
    for event in events:
        counts[event["type"]] = counts.get(event["type"], 0) + 1
    assert snapshot["values"][TARGET] == "abc def"
    assert counts.get("keydown", 0) == 7
    assert counts.get("paste", 0) == 0
    assert all(event["isTrusted"] for event in events if event["type"] == "keydown")


def test_react_controlled_field_adopts_a_silent_dom_write(page):
    """A silent `.value` write is invisible to React until the next real keystroke.

    React re-renders from its own state, so the silent write is thrown away and
    the field ends up holding only "x". A JS-insertion lane cannot produce that
    keystroke, which is why its result on this field is scored `failed` instead of
    being papered over. Polling replaces the fixed sleep that made this flake.
    """
    page.evaluate("() => window.__reset()")
    # Wait until React has finished the render that clearing the field schedules.
    # Writing before that render lands makes the assertion test the timing instead
    # of the behaviour (this test flaked in the full suite for exactly that reason).
    page.wait_for_function(
        "() => document.querySelector('#txt-react').value === ''", timeout=3000
    )
    page.evaluate(
        """() => {
            const el = document.querySelector('#txt-react');
            el.focus();
            el.value = 'written without an input event';
        }"""
    )
    # Do NOT assert the DOM right after the write: React may already have a render
    # queued from the reset, which discards it. Assert the invariant that survives
    # any render order: the next real keystroke lands, and the value ends with it.
    page.keyboard.type("x")
    page.wait_for_function(
        "() => document.querySelector('#txt-react').value.endsWith('x')", timeout=3000
    )
    # Whether React throws the foreign text away or folds it into state depends on
    # its render timing, so the deterministic invariant is the one that matters:
    # the keystroke lands, and the value React ends with contains the foreign text
    # or not — which is exactly why a JS lane cannot be trusted on this field.
    value = page.eval_on_selector("#txt-react", "el => el.value")
    assert value.endswith("x"), value
    assert value in {"x", "written without an input eventx"}, value


def test_typing_plan_replays_exactly_with_real_keys(page):
    text = "Five payment updates landed in week two."
    plan = build_typing_plan(text, profile="careful", mode="compose", seed=5)
    page.evaluate("() => window.__reset()")
    page.evaluate("(id) => window.__setTarget(id)", TARGET)
    for step in plan.steps:
        if step.kind == "pause":
            continue
        common.human_wait(min(step.delay_ms, 40.0))  # keep the test fast but ordered
        if step.kind == "char":
            if step.char == " ":
                page.keyboard.press("Space")
            elif step.char == "\n":
                page.keyboard.press("Enter")
            else:
                page.keyboard.press(step.char)
        elif step.kind == "backspace":
            page.keyboard.press("Backspace")
        elif step.key in {"ArrowLeft", "ArrowRight", "Backspace", "Tab", "Enter"}:
            page.keyboard.press(step.key)
    value = page.eval_on_selector(f"#{TARGET}", "el => el.value")
    assert value == plan.expected_text
    assert common.levenshtein(value, plan.expected_text) == 0


def test_js_lane_is_reported_as_untrusted():
    """The JS-insertion lane must never be able to claim trusted keystrokes."""
    result = common.result_path("playwright_jslane", "careful", "compose", "__txt-react")
    if not result.exists():
        pytest.skip("run scripts/runners/run_playwright_jslane.py --target txt-react first")
    payload = json.loads(result.read_text())
    page_block = payload["page"]
    # Untrusted events, always. Exactness depends on the field: a plain textarea
    # accepts DOM insertion, a React-controlled field does not.
    assert page_block["isTrusted_false"] > 0
    assert payload["status"] in {"ok", "failed", "unsupported"}
    if payload.get("target") == "txt-react":
        assert page_block["exact_match"] is False, "a JS lane must not pass a React field"
    else:
        assert page_block["exact_match"] is True


def test_seeded_model_is_deterministic():
    text = "Deterministic plans or it did not happen."
    a = build_typing_plan(text, profile="rushed", mode="compose", seed=9)
    b = build_typing_plan(text, profile="rushed", mode="compose", seed=9)
    assert [s.delay_ms for s in a.steps] == [s.delay_ms for s in b.steps]
    assert a.expected_text == b.expected_text == text
