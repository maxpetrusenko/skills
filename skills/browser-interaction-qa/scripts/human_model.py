"""Seeded synthetic human typing, mouse, and scroll plans.

The empirical anchors in this module come from Dhakal et al., CHI 2018,
"Observations on Typing from 136 Million Keystrokes":
https://userinterfaces.aalto.fi/136Mkeystrokes/

Reported sample values used here are mean 51.56 WPM (SD 20.20), mean IKI
238.66 ms (SD 111.60), coefficient of variation 0.47, keypress hold mean
116.25 ms (SD 23.88), uncorrected error rate 1.17%, correction keystroke
share 6.31%, KSPC 1.17, and rollover in 25% of bigrams.  The paper also
reports fast typists at 89.56 WPM with 121.70 ms IKI and 3.40% correction,
and slow typists near 26 WPM with IKI above 480 ms.  IKI is therefore sampled
from a lognormal distribution whose sigma is derived from CV 0.47 and whose
mean is calibrated from 60000 / (WPM * 5) ms per character.

The four profile targets are deliberately useful synthetic anchors: careful
52 WPM, hesitant 35 WPM, rushed 92 WPM, and emphatic 78 WPM.  Error and
correction multipliers are relative to the paper's 1.17% and 6.31% rates:
careful 0.55x/0.75x (fewer errors and conservative correction), hesitant
1.35x/1.35x (frequent revision), rushed 1.80x/1.20x (speed-related errors),
and emphatic 1.40x/1.10x (abrupt, forceful bursts).  These are explicit
modelling choices, not additional measurements from the paper.

Pause ranges, QWERTY-neighbour substitutions, AR(1) burstiness, fatigue,
mouse jitter, Fitts-law movement, and scroll reading pauses are synthetic
QA heuristics.  In particular, the contract's synthetic ranges are hold
45-240 ms, correction delay/hold 90-160 ms, thinking 1.2-6.0 s, mid-word
searching 600-1500 ms, paragraph pauses 300-1500 ms, and hesitation bursts
2-6 characters.  The 25% rollover anchor is the paper measurement; the
profile-specific rollover probabilities are modelling choices.  These values
model observable interaction timing; this module is not anti-detection logic
and does not contact a browser or any third-party site.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

import numpy as np


# Dhakal et al. (CHI 2018), values copied in the module docstring.
_PAPER_MEAN_IKI_MS = 238.66
_PAPER_SD_IKI_MS = 111.60
_PAPER_CV = _PAPER_SD_IKI_MS / _PAPER_MEAN_IKI_MS
_PAPER_HOLD_MEAN_MS = 116.25
_PAPER_HOLD_SD_MS = 23.88
_PAPER_ERROR_RATE = 0.0117
_PAPER_CORRECTION_SHARE = 0.0631
_PAPER_ROLLOVER_RATE = 0.25

_HOLD_MIN_MS = 45.0
_HOLD_MAX_MS = 240.0
_BACKSPACE_DELAY_MIN_MS = 90.0
_BACKSPACE_DELAY_MAX_MS = 160.0
_THINK_MIN_MS = 1200.0
_THINK_MAX_MS = 6000.0
_SEARCH_MIN_MS = 600.0
_SEARCH_MAX_MS = 1500.0
_PARAGRAPH_MIN_MS = 300.0
_PARAGRAPH_MAX_MS = 1500.0


PROFILES: dict[str, dict[str, float]] = {
    "careful": {
        "wpm": 52.0,
        "target_wpm": 52.0,
        "error_multiplier": 0.55,
        "correction_multiplier": 0.75,
        "iki_variance": 0.72,
        "pause_multiplier": 0.85,
        "think_multiplier": 0.85,
        "burst_sd": 0.035,
        "rollover_probability": 0.18,
        "hold_multiplier": 1.00,
        "fatigue": 0.035,
        "delayed_fix_share": 0.08,
    },
    "hesitant": {
        "wpm": 35.0,
        "target_wpm": 35.0,
        "error_multiplier": 1.35,
        "correction_multiplier": 1.35,
        "iki_variance": 1.18,
        "pause_multiplier": 1.30,
        "think_multiplier": 1.35,
        "burst_sd": 0.065,
        "rollover_probability": 0.10,
        "hold_multiplier": 1.04,
        "fatigue": 0.075,
        "delayed_fix_share": 0.22,
    },
    "rushed": {
        "wpm": 92.0,
        "target_wpm": 92.0,
        "error_multiplier": 1.80,
        "correction_multiplier": 1.20,
        "iki_variance": 1.30,
        "pause_multiplier": 0.55,
        "think_multiplier": 0.55,
        "burst_sd": 0.095,
        "rollover_probability": 0.31,
        "hold_multiplier": 0.95,
        "fatigue": 0.045,
        "delayed_fix_share": 0.12,
    },
    "emphatic": {
        "wpm": 78.0,
        "target_wpm": 78.0,
        "error_multiplier": 1.40,
        "correction_multiplier": 1.10,
        "iki_variance": 1.08,
        "pause_multiplier": 0.75,
        "think_multiplier": 0.80,
        "burst_sd": 0.14,
        "rollover_probability": 0.28,
        "hold_multiplier": 1.10,
        "fatigue": 0.055,
        "delayed_fix_share": 0.15,
    },
}


MODES: dict[str, dict[str, float | str]] = {
    "copy": {
        "iki_multiplier": 0.98,
        "think_rate": 0.002,
        "search_rate": 0.008,
        "pause_multiplier": 0.55,
        "scroll_pause_multiplier": 0.55,
        "description": "near-zero thinking pauses and regular transcription",
    },
    "compose": {
        "iki_multiplier": 1.03,
        "think_rate": 0.060,
        "search_rate": 0.035,
        "pause_multiplier": 1.10,
        "scroll_pause_multiplier": 1.30,
        "description": "highest thinking-pause rate",
    },
    "edit": {
        "iki_multiplier": 1.00,
        "think_rate": 0.025,
        "search_rate": 0.025,
        "pause_multiplier": 1.00,
        "scroll_pause_multiplier": 1.05,
        "description": "cursor navigation and revision",
    },
    "form": {
        "iki_multiplier": 0.98,
        "think_rate": 0.012,
        "search_rate": 0.018,
        "pause_multiplier": 0.78,
        "scroll_pause_multiplier": 0.75,
        "description": "short fields with field-boundary pauses",
    },
    "code": {
        "iki_multiplier": 1.02,
        "think_rate": 0.001,
        "search_rate": 0.022,
        "pause_multiplier": 0.92,
        "scroll_pause_multiplier": 0.70,
        "description": "indentation preserved and punctuation pauses",
    },
    "docs": {
        "iki_multiplier": 1.08,
        "think_rate": 0.040,
        "search_rate": 0.030,
        "pause_multiplier": 1.20,
        "scroll_pause_multiplier": 1.45,
        "description": "slower typing and reading pauses",
    },
}


@dataclass
class Step:
    kind: str
    char: str | None
    key: str | None
    delay_ms: float
    hold_ms: float
    meta: dict[str, Any]


@dataclass
class TypingPlan:
    steps: list[Step]
    target_text: str
    expected_text: str
    profile: str
    mode: str
    seed: int

    def stats(self) -> dict[str, Any]:
        """Return planned timing and correction metrics for this plan."""
        target_chars = len(self.target_text)
        ordinary_chars = [
            step for step in self.steps
            if step.kind == "char" and not step.meta.get("correction")
        ]
        iki_values = [float(step.delay_ms) for step in ordinary_chars]
        # The first sampled delay is intentional: it represents time spent
        # orienting before the first key, and keeps short plans deterministic.
        iki_mean = float(np.mean(iki_values)) if iki_values else 0.0
        iki_sd = float(np.std(iki_values)) if iki_values else 0.0
        profile_wpm = PROFILES[self.profile]["wpm"]
        planned_wpm = 60000.0 / (max(iki_mean, 1.0) * 5.0) if iki_mean else profile_wpm

        backspaces = sum(
            step.kind == "backspace" or step.key == "Backspace" for step in self.steps
        )
        errors = sum(bool(step.meta.get("error")) for step in self.steps)
        correction_events = {
            step.meta.get("error_for")
            for step in self.steps
            if step.meta.get("correction") and step.meta.get("error_for") is not None
        }
        corrections = len(correction_events)
        pauses = {"think": 0, "sentence": 0, "word": 0, "paragraph": 0}
        for step in self.steps:
            boundary = step.meta.get("boundary")
            if boundary in pauses:
                pauses[boundary] += 1

        # KSPC counts text-producing keys and corrective backspaces. Cursor
        # navigation is excluded from `kspc` (it changes position, not the
        # characters entered, and otherwise makes edit plans incomparable);
        # `kspc_all` reports the physical keystroke load including navigation.
        productive_keys = sum(step.kind == "char" for step in self.steps)
        navigation_keys = sum(
            1 for step in self.steps
            if step.kind == "key" and step.meta.get("navigation")
        )
        kspc = (productive_keys + backspaces) / max(target_chars, 1)
        kspc_all = (productive_keys + backspaces + navigation_keys) / max(target_chars, 1)
        # Wall-clock schedule: delays are inter-key intervals, and the runners
        # overlap each hold with the following delay (rollover). Adding every
        # hold on top of every delay double-counted them and inverted the tool
        # ranking, so the schedule is the sum of delays plus the last hold only.
        delays = sum(max(0.0, step.delay_ms) for step in self.steps)
        last_hold = 0.0
        for step in reversed(self.steps):
            if step.kind != "pause":
                last_hold = max(0.0, step.hold_ms)
                break
        duration = delays + last_hold
        import hashlib
        text_sha1 = hashlib.sha1(self.target_text.encode("utf-8")).hexdigest()
        return {
            "planned_duration_ms": round(float(duration), 2),
            "planned_wpm": round(float(planned_wpm), 2),
            # What the schedule actually delivers once thinking pauses are
            # included — this is the number to compare a runner's wall clock to.
            "effective_wpm": round(float(target_chars) / 5.0 / (duration / 60000.0), 2) if duration else 0.0,
            "text_sha1": text_sha1,
            "iki_mean_ms": round(iki_mean, 2),
            "iki_sd_ms": round(iki_sd, 2),
            "chars": target_chars,
            "backspaces": int(backspaces),
            "errors_injected": int(errors),
            "corrections": int(corrections),
            "pauses": pauses,
            "kspc": round(float(kspc), 3),
            "kspc_all": round(float(kspc_all), 3),
        }


_QWERTY_NEIGHBOURS: dict[str, str] = {
    "q": "wa", "w": "qase", "e": "wrsd", "r": "edft", "t": "rfgy",
    "y": "tghu", "u": "yhji", "i": "ujko", "o": "iklp", "p": "ol",
    "a": "qwsz", "s": "awedx", "d": "serfcx", "f": "drtgvc",
    "g": "ftyhbv", "h": "gyujnb", "j": "huiknm", "k": "jiolm",
    "l": "kop", "z": "asx", "x": "zsdc", "c": "xdfv", "v": "cfgb",
    "b": "vghn", "n": "bhjm", "m": "njk",
}


def _validate_profile_mode(profile: str, mode: str) -> None:
    if profile not in PROFILES:
        raise ValueError(f"unknown profile: {profile!r}; choose from {sorted(PROFILES)}")
    if mode not in MODES:
        raise ValueError(f"unknown mode: {mode!r}; choose from {sorted(MODES)}")


def _neighbour(char: str, rng: np.random.Generator) -> str:
    lower = char.lower()
    choices = _QWERTY_NEIGHBOURS.get(lower)
    if not choices:
        return char
    replacement = choices[int(rng.integers(0, len(choices)))]
    return replacement.upper() if char.isupper() else replacement


def _hold_ms(rng: np.random.Generator, profile: dict[str, float]) -> float:
    value = rng.normal(_PAPER_HOLD_MEAN_MS, _PAPER_HOLD_SD_MS) * profile["hold_multiplier"]
    return float(np.clip(value, _HOLD_MIN_MS, _HOLD_MAX_MS))


def _pause_step(
    rng: np.random.Generator,
    delay_min: float,
    delay_max: float,
    boundary: str,
    multiplier: float = 1.0,
) -> Step:
    delay = float(rng.uniform(delay_min, delay_max) * multiplier)
    # Keep the public hold range valid on every Step. Pause steps do not
    # contribute this nominal hold to planned duration (see stats()).
    return Step("pause", None, None, delay, _HOLD_MIN_MS, {"boundary": boundary})


def build_typing_plan(
    text: str,
    profile: str = "careful",
    mode: str = "compose",
    seed: int = 1234,
    inject_errors: bool = True,
    typing_target: str | None = None,
) -> TypingPlan:
    """Build a deterministic plan whose transient errors resolve to ``text``.

    ``typing_target`` is accepted for runner compatibility and recorded in
    step metadata when supplied; it does not alter the intended text.
    """
    _validate_profile_mode(profile, mode)
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    rng = np.random.default_rng(seed)
    profile_cfg = PROFILES[profile]
    mode_cfg = MODES[mode]
    steps: list[Step] = []
    ordinary_char_steps: list[Step] = []
    ordinary_raw_delays: list[float] = []
    pending_delayed: tuple[int, int] | None = None
    last_was_word_boundary = True
    word_index = 0
    burst_remaining = 0
    burst_factor = 1.0
    ar_state = 0.0
    eligible_error_indices = [
        index for index, char in enumerate(text)
        if char.isalpha() and bool(_QWERTY_NEIGHBOURS.get(char.lower()))
    ]
    forced_error_index = (
        eligible_error_indices[int(rng.integers(0, len(eligible_error_indices)))]
        if inject_errors and eligible_error_indices
        else None
    )

    def add_char(char: str, meta: dict[str, Any] | None = None, delay: float | None = None) -> Step:
        nonlocal ar_state
        metadata = dict(meta or {})
        if typing_target:
            metadata["typing_target"] = typing_target
        hold = _hold_ms(rng, profile_cfg)
        if delay is None:
            delay = float(rng.lognormal(math.log(150.0), 0.35))
        step = Step("char", char, None, float(delay), hold, metadata)
        steps.append(step)
        return step

    def add_key(
        key: str,
        *,
        delay: float | None = None,
        hold: float | None = None,
        meta: dict[str, Any] | None = None,
    ) -> None:
        metadata = dict(meta or {})
        if typing_target:
            metadata["typing_target"] = typing_target
        steps.append(
            Step(
                "backspace" if key == "Backspace" else "key",
                None,
                key,
                float(delay if delay is not None else rng.uniform(65.0, 145.0)),
                float(hold if hold is not None else _hold_ms(rng, profile_cfg)),
                metadata,
            )
        )

    # Generate each intended character in order. Delayed corrections use
    # cursor moves plus one backspace/retype, so the final browser value stays
    # exactly equal to expected_text without deleting the intervening text.
    for index, intended in enumerate(text):
        at_word_start = last_was_word_boundary
        if intended == " " or intended == "\n":
            last_was_word_boundary = True
            if intended == "\n":
                word_index += 1
        elif intended.isalnum():
            if last_was_word_boundary:
                word_index += 1
            last_was_word_boundary = False

        ar_state = 0.84 * ar_state + float(rng.normal(0.0, 0.055 * profile_cfg["iki_variance"]))
        if at_word_start:
            word_factor = float(rng.lognormal(0.0, profile_cfg["burst_sd"]))
        else:
            word_factor = 1.0
        progress = index / max(len(text) - 1, 1)
        fatigue_factor = 1.0 + profile_cfg["fatigue"] * progress

        if burst_remaining <= 0 and rng.random() < 0.008 * profile_cfg["iki_variance"]:
            burst_remaining = int(rng.integers(2, 7))
            burst_factor = float(rng.uniform(1.8, 2.8))
        if burst_remaining > 0:
            burst_remaining -= 1
            current_burst = burst_factor
        else:
            current_burst = 1.0

        target_iki = 60000.0 / (profile_cfg["wpm"] * 5.0)
        raw_delay = float(
            rng.lognormal(math.log(target_iki), math.sqrt(math.log1p(_PAPER_CV**2)))
            * mode_cfg["iki_multiplier"]
            * (1.0 + ar_state)
            * word_factor
            * fatigue_factor
            * current_burst
        )
        raw_delay = max(20.0, raw_delay)
        ordinary_raw_delays.append(raw_delay)

        is_letter = intended.isalpha()
        error_probability = _PAPER_ERROR_RATE * profile_cfg["error_multiplier"]
        should_error = (
            inject_errors
            and is_letter
            and (index == forced_error_index or rng.random() < error_probability)
            and bool(_QWERTY_NEIGHBOURS.get(intended.lower()))
        )
        if should_error:
            wrong = _neighbour(intended, rng)
            error_step = add_char(wrong, {"error": True, "intended": intended})
            ordinary_char_steps.append(error_step)
            delayed_possible = index + (8 if mode == "edit" else 4) < len(text) and pending_delayed is None
            correction_rate = _PAPER_CORRECTION_SHARE * profile_cfg["correction_multiplier"]
            delayed_probability = min(
                0.50,
                profile_cfg["delayed_fix_share"] * correction_rate / _PAPER_CORRECTION_SHARE,
            )
            delayed = delayed_possible and rng.random() < delayed_probability
            if delayed:
                # Compose/copy/form/code writers usually fix a typo within the
                # current word; long-range cursor trips are an "edit" mode
                # behaviour (the 8-40 character lag from the model contract).
                max_lag = 41 if mode == "edit" else 13
                lower = 8 if mode == "edit" else 4
                upper = min(max_lag, len(text) - index)
                lag = int(rng.integers(lower, upper)) if upper > lower else lower
                pending_delayed = (index, index + lag)
                error_step.meta["delayed_fix"] = lag
            else:
                add_key(
                    "Backspace",
                    delay=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
                    hold=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
                    meta={"correction": True, "error_for": index},
                )
                corrected = add_char(
                    intended,
                    {"correction": True, "error_for": index},
                    delay=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
                )
                # Correction retypes do not belong to the base IKI sample.
                corrected.meta["retyped"] = True
        else:
            ordinary_char_steps.append(add_char(intended, {"intended": intended}))

        if pending_delayed is not None and index >= pending_delayed[1]:
            typo_at = pending_delayed[0]
            chars_since_typo = index - typo_at
            # At the end of the current suffix: move to the typo, replace it,
            # then restore the cursor at the end. No text is lost or reordered.
            for _ in range(chars_since_typo):
                add_key("ArrowLeft", delay=float(rng.uniform(35.0, 95.0)), meta={"navigation": True})
            add_key(
                "Backspace",
                delay=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
                hold=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
                meta={"correction": True, "delayed": True, "error_for": typo_at},
            )
            corrected = add_char(
                text[typo_at],
                {"correction": True, "delayed": True, "error_for": typo_at, "retyped": True},
                delay=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
            )
            for _ in range(chars_since_typo):
                add_key("ArrowRight", delay=float(rng.uniform(35.0, 95.0)), meta={"navigation": True})
            pending_delayed = None

        # Boundary pauses are explicit pause steps, rather than hidden inside
        # the next IKI, so stats and runners can distinguish them.
        if intended == "\n":
            steps.append(
                _pause_step(
                    rng,
                    _PARAGRAPH_MIN_MS,
                    _PARAGRAPH_MAX_MS,
                    "paragraph",
                    1.0,
                )
            )
        elif intended in ".!?":
            steps.append(
                _pause_step(
                    rng,
                    150.0,
                    450.0,
                    "sentence",
                    float(profile_cfg["pause_multiplier"] * mode_cfg["pause_multiplier"]),
                )
            )
        elif intended == " ":
            steps.append(
                _pause_step(
                    rng,
                    40.0,
                    120.0,
                    "word",
                    float(profile_cfg["pause_multiplier"] * mode_cfg["pause_multiplier"]),
                )
            )

        if mode == "code" and intended in "{}[]();,:":
            steps.append(
                _pause_step(
                    rng,
                    55.0,
                    180.0,
                    "punctuation",
                    float(profile_cfg["pause_multiplier"]),
                )
            )

        # A few percent of in-word characters trigger a visual search pause.
        if intended.isalnum() and index + 1 < len(text) and text[index + 1].isalnum():
            if rng.random() < float(mode_cfg["search_rate"]):
                steps.append(
                    _pause_step(
                        rng,
                        _SEARCH_MIN_MS,
                        _SEARCH_MAX_MS,
                        "search",
                        1.0,
                    )
                )

        # Thinking pauses are mode ordered: compose > docs > edit > form >
        # code > copy.  A deterministic compose fallback keeps short test
        # strings representative rather than randomly producing zero pauses.
        if (
            intended == " "
            and mode_cfg["think_rate"]
            and rng.random() < float(mode_cfg["think_rate"]) * float(profile_cfg["think_multiplier"])
        ):
            steps.append(
                _pause_step(rng, _THINK_MIN_MS, _THINK_MAX_MS, "think")
            )
        if mode == "docs" and intended in ".!?" and rng.random() < 0.90:
            reading_pause = _pause_step(rng, _THINK_MIN_MS, 3000.0, "think")
            reading_pause.meta["reading"] = True
            steps.append(reading_pause)

    if pending_delayed is not None:
        typo_at = pending_delayed[0]
        chars_since_typo = len(text) - 1 - typo_at
        for _ in range(chars_since_typo):
            add_key("ArrowLeft", delay=float(rng.uniform(35.0, 95.0)), meta={"navigation": True})
        add_key(
            "Backspace",
            delay=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
            hold=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
            meta={"correction": True, "delayed": True, "error_for": typo_at},
        )
        add_char(
            text[typo_at],
            {"correction": True, "delayed": True, "error_for": typo_at, "retyped": True},
            delay=float(rng.uniform(_BACKSPACE_DELAY_MIN_MS, _BACKSPACE_DELAY_MAX_MS)),
        )
        for _ in range(chars_since_typo):
            add_key("ArrowRight", delay=float(rng.uniform(35.0, 95.0)), meta={"navigation": True})

    # Ensure compose has an observable thought even for very short text.
    if mode == "compose" and text and not any(step.meta.get("boundary") == "think" for step in steps):
        insert_at = max(0, len(steps) // 2)
        steps.insert(insert_at, _pause_step(rng, _THINK_MIN_MS, _THINK_MAX_MS, "think"))

    # Edit mode gets a small, reversible cursor navigation gesture. Form mode
    # marks short-field boundaries without sending Tab into a single target;
    # actual runners can map the metadata to their field traversal policy.
    if mode == "edit" and text:
        insert_at = max(0, len(steps) // 3)
        steps[insert_at:insert_at] = [
            Step("key", None, "ArrowLeft", 70.0, _hold_ms(rng, profile_cfg), {"navigation": "edit"}),
            Step("key", None, "ArrowRight", 70.0, _hold_ms(rng, profile_cfg), {"navigation": "edit"}),
        ]
    if mode == "form":
        for step in steps:
            if step.kind == "pause" and step.meta.get("boundary") == "word":
                step.meta["field_boundary"] = True
                step.meta["tab_after"] = True
        if "\n" in text:
            form_steps: list[Step] = []
            for step in steps:
                if step.kind == "char" and step.char == "\n":
                    # Tab advances to the next field; the newline itself is not
                    # typed and must not appear in the expected text.
                    form_steps.append(
                        Step(
                            "key",
                            None,
                            "Tab",
                            90.0,
                            _hold_ms(rng, profile_cfg),
                            {"navigation": "form_field"},
                        )
                    )
                    continue
                form_steps.append(step)
            steps = form_steps
            text = text.replace("\n", "")

    # Calibrate only ordinary character delays to the profile/mode IKI target.
    # This retains the sampled variance and correlation while making short
    # deterministic fixtures land near their declared WPM.
    target_mean = (
        60000.0
        / (profile_cfg["wpm"] * 5.0)
        * float(mode_cfg["iki_multiplier"])
    )
    if ordinary_raw_delays and ordinary_char_steps:
        scale = target_mean / max(float(np.mean(ordinary_raw_delays)), 1.0)
        for step, raw in zip(ordinary_char_steps, ordinary_raw_delays):
            step.delay_ms = float(np.clip(raw * scale, 20.0, 3000.0))

    # Deliberate rollover is encoded only by increasing the preceding hold;
    # step ordering remains the intended order.  Do not force overlap across a
    # pause or across an interval longer than the hold cap permits.
    for previous, current in zip(steps, steps[1:]):
        if (
            previous.kind == "char"
            and current.kind == "char"
            and rng.random() < profile_cfg["rollover_probability"]
            and current.delay_ms < _HOLD_MAX_MS - 10.0
        ):
            previous.hold_ms = float(
                min(_HOLD_MAX_MS, max(previous.hold_ms, current.delay_ms + rng.uniform(5.0, 30.0)))
            )
            previous.meta["rollover"] = True

    return TypingPlan(steps, text, text, profile, mode, int(seed))


def build_mouse_path(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    seed: int = 1234,
    steps: int | None = None,
) -> list[tuple[float, float, float]]:
    """Return a jittered cubic-Bezier path with Fitts-law timing."""
    rng = np.random.default_rng(seed)
    start = np.array([float(x0), float(y0)], dtype=float)
    end = np.array([float(x1), float(y1)], dtype=float)
    delta = end - start
    distance = float(np.linalg.norm(delta))
    direction = delta / distance if distance else np.array([1.0, 0.0])
    perpendicular = np.array([-direction[1], direction[0]])
    width = max(8.0, distance * 0.10)
    index_of_difficulty = math.log2(distance / width + 1.0) if distance else 0.0
    duration_ms = 110.0 + 125.0 * index_of_difficulty
    count = int(steps) if steps is not None else max(8, int(duration_ms / 16.0) + 1)
    count = max(2, count)

    overshoot = distance * float(rng.uniform(0.005, 0.018)) if rng.random() < 0.25 else 0.0
    control1 = start + delta * 0.30 + perpendicular * float(rng.uniform(-12.0, 12.0))
    control2 = start + delta * 0.78 + perpendicular * float(rng.uniform(-12.0, 12.0)) + direction * overshoot
    minimum = np.minimum(start, end)
    maximum = np.maximum(start, end)
    output: list[tuple[float, float, float]] = []
    per_step = duration_ms / max(count - 1, 1)
    micro_index = int(rng.integers(max(1, count // 3), max(2, (count * 2) // 3)))
    for idx in range(count):
        t = idx / (count - 1)
        one_minus = 1.0 - t
        point = (
            one_minus**3 * start
            + 3.0 * one_minus**2 * t * control1
            + 3.0 * one_minus * t**2 * control2
            + t**3 * end
        )
        if idx not in (0, count - 1):
            point += rng.normal(0.0, 0.8, size=2)
        # Preserve the requested bounding box even when an overshoot/control
        # point would otherwise leave it.
        point = np.clip(point, minimum, maximum)
        delay = per_step + (float(rng.uniform(80.0, 180.0)) if idx == micro_index else 0.0)
        if idx == 0:
            point = start
        elif idx == count - 1:
            point = end
        output.append((round(float(point[0]), 3), round(float(point[1]), 3), round(delay, 3)))
    return output


def build_scroll_plan(
    doc_height: float,
    viewport_height: float,
    mode: str = "compose",
    seed: int = 1234,
) -> list[dict[str, float]]:
    """Build wheel bursts that reach the bottom while pausing to read."""
    if mode not in MODES:
        raise ValueError(f"unknown mode: {mode!r}; choose from {sorted(MODES)}")
    rng = np.random.default_rng(seed)
    distance = max(0.0, float(doc_height) - float(viewport_height))
    if distance <= 0.0:
        return []

    mode_cfg = MODES[mode]
    back_rate = {"copy": 0.02, "compose": 0.10, "edit": 0.08, "form": 0.04, "code": 0.03, "docs": 0.12}[mode]
    current = 0.0
    plan: list[dict[str, float]] = []
    while current < distance:
        burst = min(float(rng.uniform(80.0, 400.0)), distance - current)
        plan.append({
            "dy": round(burst, 3),
            "delay_ms": round(float(rng.uniform(45.0, 130.0)), 3),
            "pause_ms": round(float(rng.uniform(220.0, 700.0) * mode_cfg["scroll_pause_multiplier"]), 3),
        })
        current += burst
        if current < distance - 80.0 and rng.random() < back_rate:
            back = min(float(rng.uniform(20.0, 80.0)), current)
            plan.append({
                "dy": round(-back, 3),
                "delay_ms": round(float(rng.uniform(60.0, 150.0)), 3),
                "pause_ms": round(float(rng.uniform(180.0, 520.0) * mode_cfg["scroll_pause_multiplier"]), 3),
            })
            current -= back

    # Correct floating-point and random back-scroll accumulation exactly at
    # the final burst; its magnitude stays in the normal wheel range whenever
    # the document requires at least one ordinary burst.
    correction = distance - sum(item["dy"] for item in plan)
    if abs(correction) > 1e-6:
        # Rounding can leave a sub-80 px remainder. Merge it into a positive
        # burst when possible so every positive wheel event remains a normal
        # 80-400 px burst rather than a synthetic one-pixel correction.
        merged = False
        if correction > 0.0:
            for item in reversed(plan):
                if item["dy"] > 0.0 and item["dy"] + correction <= 400.0:
                    item["dy"] = round(item["dy"] + correction, 3)
                    merged = True
                    break
        if not merged:
            plan.append({
                "dy": round(float(correction), 3),
                "delay_ms": round(float(rng.uniform(45.0, 130.0)), 3),
                "pause_ms": round(float(rng.uniform(220.0, 700.0) * mode_cfg["scroll_pause_multiplier"]), 3),
            })
    return plan


__all__ = [
    "Step",
    "TypingPlan",
    "PROFILES",
    "MODES",
    "build_typing_plan",
    "build_mouse_path",
    "build_scroll_plan",
]
