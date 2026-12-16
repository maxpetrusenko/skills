from __future__ import annotations

import math

import pytest

from scripts.human_model import (
    MODES,
    PROFILES,
    build_mouse_path,
    build_scroll_plan,
    build_typing_plan,
)


TEXT = (
    "A careful workshop note has twenty words, and every sentence ends cleanly. "
    "The second paragraph preserves indentation and punctuation.\n"
    "Reviewers can compare the same deterministic plan across every mode."
)


def _serialise(plan):
    return [
        (step.kind, step.char, step.key, round(step.delay_ms, 6), round(step.hold_ms, 6), tuple(sorted(step.meta.items())))
        for step in plan.steps
    ]


def test_equal_seed_is_deterministic_and_different_seed_changes_output():
    first = build_typing_plan(TEXT, profile="careful", mode="compose", seed=17)
    same = build_typing_plan(TEXT, profile="careful", mode="compose", seed=17)
    other = build_typing_plan(TEXT, profile="careful", mode="compose", seed=18)
    assert _serialise(first) == _serialise(same)
    assert _serialise(first) != _serialise(other)


@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("mode", MODES)
def test_all_profiles_and_modes_have_valid_text_and_metrics(profile, mode):
    plan = build_typing_plan(TEXT, profile=profile, mode=mode, seed=42)
    stats = plan.stats()
    # form mode advances fields with Tab instead of typing newlines, so the
    # newline characters are deliberately absent from what must land in the DOM.
    wanted = TEXT.replace("\n", "") if mode == "form" else TEXT
    assert plan.expected_text == wanted, (mode, plan.expected_text[:60])
    assert plan.target_text == wanted
    target_wpm = PROFILES[profile]["wpm"]
    assert stats["planned_wpm"] == pytest.approx(target_wpm, rel=0.20)
    expected_iki = 60000.0 / (target_wpm * 5.0)
    assert stats["iki_mean_ms"] == pytest.approx(expected_iki, rel=0.35)
    assert stats["backspaces"] > 0
    assert 1.0 <= stats["kspc"] <= 1.35
    assert all(45.0 <= step.hold_ms <= 240.0 for step in plan.steps)


def test_compose_has_thinking_pause_and_corrections_are_transient():
    plan = build_typing_plan(TEXT, profile="hesitant", mode="compose", seed=4)
    assert plan.stats()["pauses"]["think"] > 0
    assert any(step.meta.get("error") for step in plan.steps)
    assert any(step.meta.get("correction") for step in plan.steps)


def test_mouse_path_is_bounded_and_roughly_monotone():
    path = build_mouse_path(10, 20, 300, 220, seed=7)
    assert path[0][:2] == (10.0, 20.0)
    assert path[-1][:2] == (300.0, 220.0)
    xs = [point[0] for point in path]
    ys = [point[1] for point in path]
    assert all(10.0 <= x <= 300.0 and 20.0 <= y <= 220.0 for x, y in zip(xs, ys))
    assert sum(b >= a - 3.0 for a, b in zip(xs, xs[1:])) >= len(xs) * 0.75
    assert sum(b >= a - 3.0 for a, b in zip(ys, ys[1:])) >= len(ys) * 0.75
    assert any(delay > 100.0 for _, _, delay in path)


def test_scroll_plan_reaches_bottom_and_modes_change_reading_pauses():
    distance = 6000.0 - 800.0
    copy = build_scroll_plan(6000, 800, mode="copy", seed=8)
    docs = build_scroll_plan(6000, 800, mode="docs", seed=8)
    assert math.isclose(sum(item["dy"] for item in copy), distance, abs_tol=1.0)
    assert all(80.0 <= item["dy"] <= 400.0 or item["dy"] < 0 for item in copy)
    assert sum(item["pause_ms"] for item in docs) > sum(item["pause_ms"] for item in copy)
