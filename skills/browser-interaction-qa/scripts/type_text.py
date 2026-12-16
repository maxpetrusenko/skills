#!/usr/bin/env python3
"""Type a text into any browser field at a human cadence, in one command.

This is the fast path for "type this text into that page". The benchmark lanes
exist to justify the choice of driver; this script is what you actually reach
for. It reuses the same seeded behaviour model and the same rollover-correct
keystroke loop, so what it types is byte-identical to what the benchmark
measured.

Typical use
-----------
    # into the focused field of a page you are watching
    .venv/bin/python scripts/type_text.py --url http://127.0.0.1:8811/ \
        --selector "#txt-area" --text-file idea.txt --headful

    # what would it cost before committing?
    .venv/bin/python scripts/type_text.py --text-file idea.txt --dry-run

    # no page: just look at the schedule
    .venv/bin/python scripts/type_text.py --text "Hello there." --dry-run

It never pastes, never calls fill(), and reports exact=True only when the field's
own value equals the text on the last character.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / "scripts"), str(ROOT / "scripts" / "runners")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from playwright.sync_api import sync_playwright  # noqa: E402

from scripts.human_model import PROFILES, build_typing_plan  # noqa: E402
from scripts.runners import common  # noqa: E402
from scripts.runners.run_playwright import execute_plan  # noqa: E402

FOCUS_JS = """() => {
    const active = document.activeElement;
    const usable = (el) => el && (el.tagName === 'TEXTAREA' || el.tagName === 'INPUT' ||
        el.isContentEditable);
    if (usable(active)) return {ok: true, how: 'already focused'};
    const candidates = Array.from(document.querySelectorAll('textarea, input, [contenteditable]'))
        .filter((el) => !el.disabled && !el.readOnly && el.offsetParent !== null);
    if (!candidates.length) return {ok: false, how: 'no visible editable field'};
    candidates[0].focus();
    return {ok: true, how: 'focused first visible field'};
}"""


def read_text(args: argparse.Namespace) -> str:
    if args.text_file:
        return Path(args.text_file).expanduser().read_text(encoding="utf-8")
    if args.text is not None:
        return args.text
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise SystemExit("no text: pass --text, --text-file, or pipe on stdin")


def main() -> int:
    parser = argparse.ArgumentParser(description="type a text into a browser field at human cadence")
    parser.add_argument("--text")
    parser.add_argument("--text-file")
    parser.add_argument("--url", help="open this page first; omit to leave the page alone")
    parser.add_argument("--selector", help="CSS selector for the field (default: focused/first editable)")
    parser.add_argument("--profile", default="careful", choices=sorted(PROFILES))
    parser.add_argument("--wpm", type=float, help="override the profile's target words per minute")
    parser.add_argument("--mode", default="compose", choices=["copy", "compose", "edit", "form", "code"])
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--headful", action="store_true", help="show the window (watch it type)")
    parser.add_argument("--slow", action="store_true", help="multiply every interval by 1.5")
    parser.add_argument("--dry-run", action="store_true", help="print the schedule and exit")
    parser.add_argument("--timeout", type=float, default=1800.0, help="hard cap in seconds")
    parser.add_argument("--result", help="write the run summary here")
    args = parser.parse_args()

    text = read_text(args)
    if not text:
        raise SystemExit("the text is empty")

    plan = build_typing_plan(text, profile=args.profile, mode=args.mode, seed=args.seed)
    stats = plan.stats()
    # --wpm and --slow rescale the finished schedule, so the plan stays a single
    # deterministic object and the reported numbers come from what will run.
    scale = 1.5 if args.slow else 1.0
    if args.wpm and stats["planned_wpm"]:
        scale *= stats["planned_wpm"] / float(args.wpm)
    if scale != 1.0:
        for step in plan.steps:
            step.delay_ms *= scale
            step.hold_ms *= scale
        stats = plan.stats()

    if args.dry_run:
        print(json.dumps({
            "chars": stats["chars"],
            "lines": text.count("\n") + 1,
            "profile": args.profile,
            "wpm_target": stats["planned_wpm"],
            "wpm_effective": stats["effective_wpm"],
            "duration_s": round(stats["planned_duration_ms"] / 1000.0, 1),
            "keystrokes": int(round(stats["kspc_all"] * stats["chars"])),
            "keystrokes_per_char": round(stats["kspc_all"], 3),
            "backspaces": int(round(stats["backspaces"])),
        }, indent=2))
        return 0

    started = time.perf_counter()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=not args.headful)
        page = browser.new_page()
        try:
            if args.url:
                # If the page is the bundled test app and nothing is listening,
                # start it: "type this text" should not fail on a missing server.
                if "127.0.0.1:8811" in args.url or "localhost:8811" in args.url:
                    common.start_app_server()
                page.goto(args.url, wait_until="load")
            page.wait_for_timeout(250)
            if args.selector:
                page.click(args.selector)
            else:
                focused = page.evaluate(FOCUS_JS)
                if not focused.get("ok"):
                    raise SystemExit(f"could not focus a field: {focused.get('how')}")
            page.evaluate("() => window.__reset && window.__reset()")
            # Time the typing, not the browser launch: a 25-character run otherwise
            # reports launch overhead as slow fingers.
            typing_started = time.perf_counter()
            execute_plan(page, plan)
            target = args.selector or "body"
            value = page.eval_on_selector(
                target,
                "el => (el.isContentEditable ? el.innerText : (el.value ?? el.textContent ?? ''))",
            )
            elapsed = time.perf_counter() - typing_started
            exact = value == plan.expected_text
            dist = common.levenshtein(value, plan.expected_text)
            wpm = len(plan.expected_text) / 5.0 / (elapsed / 60.0)
            summary = {
                "status": "ok" if exact else "mismatch",
                "chars": len(plan.expected_text),
                "value_len": len(value),
                "exact_match": exact,
                "levenshtein": dist,
                "wall_s": round(elapsed, 1),
                "planned_s": round(stats["planned_duration_ms"] / 1000.0, 1),
                "achieved_wpm": round(wpm, 1),
                "profile": args.profile,
                "final_text": value,
            }
            if args.result:
                Path(args.result).write_text(json.dumps(summary, indent=2), encoding="utf-8")
            print(json.dumps({k: v for k, v in summary.items() if k != "final_text"}, indent=2))
            if not exact:
                head = value[:120].replace("\n", "\\n")
                print(f"got: {head!r}", file=sys.stderr)
            return 0 if exact else 1
        finally:
            browser.close()


if __name__ == "__main__":
    raise SystemExit(main())
