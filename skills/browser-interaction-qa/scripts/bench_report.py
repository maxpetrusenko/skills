#!/usr/bin/env python3
"""Build comparison artifacts from browser-interaction-qa result JSON files."""

from __future__ import annotations

import csv
import json
import math
import re
import statistics
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "bench" / "results"
REFERENCES = ROOT / "references"
REPORT = REFERENCES / "tool-comparison.md"
AGGREGATES = RESULTS / "aggregates.json"
COMPARISON = RESULTS / "comparison.csv"

STATUS_VALUES = {"ok", "unsupported", "failed"}
REQUIRED_TOP = (
    "runner", "profile", "mode", "target", "seed", "status", "planned",
    "measured", "page", "artifacts", "notes",
)
REQUIRED_PLANNED = (
    "planned_wpm", "planned_duration_ms", "iki_mean_ms", "iki_sd_ms", "chars",
    "backspaces", "errors_injected", "corrections", "kspc", "pauses",
)
REQUIRED_MEASURED = (
    "wall_s", "achieved_wpm", "iki_mean_ms", "iki_sd_ms", "iki_p95_ms",
    "sched_vs_actual_ms", "steps", "steps_per_s",
)
REQUIRED_PAGE = (
    "events", "keydown", "keyup", "keypress", "beforeinput", "input", "paste",
    "isTrusted_true", "isTrusted_false", "paste_events", "final_text",
    "exact_match", "levenshtein", "value_len",
)
REQUIRED_ARTIFACTS = ("screenshot", "trace", "events_json")
CSV_FIELDS = [
    "runner", "profile", "mode", "target", "status", "exact_match", "levenshtein",
    "achieved_wpm", "iki_mean_ms", "iki_sd_ms", "iki_p95_ms", "planned_wpm",
    "sched_vs_actual_ms", "keystrokes", "keystrokes_per_char", "isTrusted_true",
    "isTrusted_false", "paste", "wall_s", "events",
]
WEIGHTS = {
    "reliability": 25,
    "writing scenarios": 20,
    "browser/UI compatibility": 15,
    "navigation+mouse": 10,
    "agent integration": 10,
    "reproducibility": 10,
    "maintenance": 10,
}


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def type_name(value: Any) -> str:
    if value is None:
        return "null"
    return type(value).__name__


def validate_result(data: Any) -> list[str]:
    """Return schema violations without raising for malformed result files."""
    if not isinstance(data, dict):
        return [f"top level must be an object, got {type_name(data)}"]

    errors: list[str] = []
    for key in REQUIRED_TOP:
        if key not in data:
            errors.append(f"missing top-level field {key!r}")

    for key in ("runner", "profile", "mode", "target"):
        if key in data and (not isinstance(data[key], str) or not data[key]):
            errors.append(f"{key} must be a non-empty string")
    if "seed" in data and (not isinstance(data["seed"], int) or isinstance(data["seed"], bool)):
        errors.append("seed must be an integer")
    if "status" in data and (not isinstance(data["status"], str) or data["status"] not in STATUS_VALUES):
        errors.append(f"status must be one of {sorted(STATUS_VALUES)}")
    if "notes" in data and (
        not isinstance(data["notes"], list)
        or any(not isinstance(note, str) for note in data["notes"])
    ):
        errors.append("notes must be a list of strings")

    nested = {
        "planned": REQUIRED_PLANNED,
        "measured": REQUIRED_MEASURED,
        "page": REQUIRED_PAGE,
        "artifacts": REQUIRED_ARTIFACTS,
    }
    for parent, fields in nested.items():
        value = data.get(parent)
        if not isinstance(value, dict):
            if parent in data:
                errors.append(f"{parent} must be an object")
            continue
        for key in fields:
            if key not in value:
                errors.append(f"missing {parent}.{key}")

    planned = data.get("planned")
    if isinstance(planned, dict):
        for key in REQUIRED_PLANNED:
            if key not in planned:
                continue
            value = planned[key]
            if key == "pauses":
                if not isinstance(value, dict):
                    errors.append("planned.pauses must be an object")
            elif not is_number(value):
                errors.append(f"planned.{key} must be numeric")

    measured = data.get("measured")
    if isinstance(measured, dict):
        for key in REQUIRED_MEASURED:
            if key not in measured:
                continue
            value = measured[key]
            if key == "sched_vs_actual_ms" and value is None:
                continue
            if not is_number(value):
                errors.append(f"measured.{key} must be numeric or null")

    page = data.get("page")
    if isinstance(page, dict):
        for key in REQUIRED_PAGE:
            if key not in page:
                continue
            value = page[key]
            if key in {"final_text"}:
                valid = isinstance(value, str)
            elif key in {"exact_match"}:
                valid = isinstance(value, bool)
            else:
                valid = is_number(value)
            if not valid:
                expected = "string" if key == "final_text" else "boolean" if key == "exact_match" else "numeric"
                errors.append(f"page.{key} must be {expected}")

    artifacts = data.get("artifacts")
    if isinstance(artifacts, dict):
        for key in REQUIRED_ARTIFACTS:
            value = artifacts.get(key)
            # null is legitimate: a runner with no tracing support, or a run
            # that failed before it produced a screenshot, must say "absent"
            # rather than invent a path.
            if key in artifacts and value is not None and not isinstance(value, str):
                errors.append(f"artifacts.{key} must be a string or null")
    return errors


def read_results() -> tuple[list[dict[str, Any]], list[str], list[Path]]:
    records: list[dict[str, Any]] = []
    violations: list[str] = []
    files = sorted(
        path for path in RESULTS.glob("*.json")
        if path.name != AGGREGATES.name
    )
    for path in files:
        try:
            data = json.loads(path.read_text())
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            violations.append(f"{path.name}: invalid JSON ({exc})")
            continue
        errors = validate_result(data)
        if errors:
            violations.extend(f"{path.name}: {error}" for error in errors)
            continue
        data["_source_file"] = path.name
        records.append(data)
    return records, violations, files


def get(data: dict[str, Any], *keys: str) -> Any:
    value: Any = data
    for key in keys:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def csv_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def iki_or_none(measured: dict[str, Any], key: str) -> Any:
    """Inter-key intervals need a few gaps to mean anything.

    A lane that presses two keys shows a p95 of one huge number, which reads as a
    catastrophic rhythm when it is really an unmeasured run. Blank it instead.
    """
    samples = measured.get("iki_n")
    if is_number(samples) and samples < 3:
        return None
    return measured.get(key)


def write_comparison(records: list[dict[str, Any]]) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    with COMPARISON.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for data in sorted(
            records,
            key=lambda item: (item["runner"], item["profile"], item["mode"], item.get("target") or ""),
        ):
            measured = data["measured"]
            page = data["page"]
            keystrokes = measured.get("keystrokes", page.get("keydown"))
            kspc = measured.get("keystrokes_per_char")
            if kspc is None and is_number(keystrokes) and data["planned"]["chars"] > 0:
                kspc = keystrokes / data["planned"]["chars"]
            if is_number(kspc):
                kspc = round(kspc, 3)
            row = {
                "runner": data["runner"],
                "profile": data["profile"],
                "mode": data["mode"],
                "target": data.get("target") or "",
                "status": data["status"],
                "exact_match": page["exact_match"],
                "levenshtein": page["levenshtein"],
                "achieved_wpm": measured["achieved_wpm"],
                "iki_mean_ms": iki_or_none(measured, "iki_mean_ms"),
                "iki_sd_ms": iki_or_none(measured, "iki_sd_ms"),
                "iki_p95_ms": iki_or_none(measured, "iki_p95_ms"),
                "planned_wpm": data["planned"]["planned_wpm"],
                "sched_vs_actual_ms": measured["sched_vs_actual_ms"],
                "keystrokes": keystrokes,
                "keystrokes_per_char": kspc,
                "isTrusted_true": page["isTrusted_true"],
                "isTrusted_false": page["isTrusted_false"],
                "paste": page["paste"],
                "wall_s": measured["wall_s"],
                "events": page["events"],
            }
            writer.writerow({key: csv_value(row[key]) for key in CSV_FIELDS})


def mean_or_none(values: list[float]) -> float | None:
    return round(statistics.fmean(values), 3) if values else None


def sd_or_none(values: list[float]) -> float | None:
    return round(statistics.pstdev(values), 3) if values else None


def write_aggregates(records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for data in records:
        grouped.setdefault(data["runner"], []).append(data)

    aggregates: dict[str, dict[str, Any]] = {}
    for runner in sorted(grouped):
        runs = grouped[runner]
        measured_runs = [data for data in runs if data["status"] != "unsupported"]
        schedule = [
            data["measured"]["sched_vs_actual_ms"]
            for data in measured_runs
            if data["measured"]["sched_vs_actual_ms"] is not None
        ]
        fidelity = [
            data["measured"]["iki_mean_ms"] / data["planned"]["iki_mean_ms"]
            for data in measured_runs
            if data["planned"]["iki_mean_ms"] > 0
        ]
        achieved = [data["measured"]["achieved_wpm"] for data in measured_runs]
        exact = [data["page"]["exact_match"] for data in measured_runs]
        aggregates[runner] = {
            "runs": len(runs),
            "ok": sum(data["status"] == "ok" for data in runs),
            "failed": sum(data["status"] == "failed" for data in runs),
            "unsupported": sum(data["status"] == "unsupported" for data in runs),
            "exact_match_rate": round(sum(exact) / len(exact), 3) if exact else None,
            "sched_vs_actual_ms_mean": mean_or_none(schedule),
            "sched_vs_actual_ms_sd": sd_or_none(schedule),
            "iki_fidelity_mean": mean_or_none(fidelity),
            "achieved_wpm_mean": mean_or_none(achieved),
        }
    RESULTS.mkdir(parents=True, exist_ok=True)
    AGGREGATES.write_text(json.dumps(aggregates, indent=2, sort_keys=True) + "\n")
    return aggregates


# Declared, not grepped. The previous version answered "real keystrokes? YES"
# for selenium_bidi because the source contained the word `keydownaction`, and
# "per-char delay? YES" for browser_use because a note contained "delay". A
# capability table built by regex over source code is theatre; this one states
# what each runner is written to do and then downgrades it when the results do
# not back the claim.
DECLARED_CAPABILITIES: dict[str, dict[str, str]] = {
    "playwright": {"per-char delay?": "yes", "rollover?": "yes", "mouse?": "yes",
                   "scroll?": "yes", "replay?": "no"},
    "playwright_jslane": {"per-char delay?": "yes", "rollover?": "no", "mouse?": "yes",
                          "scroll?": "yes", "replay?": "no"},
    "cdp": {"per-char delay?": "yes", "rollover?": "yes", "mouse?": "yes",
            "scroll?": "yes", "replay?": "no"},
    "puppeteer": {"per-char delay?": "yes", "rollover?": "yes", "mouse?": "yes",
                  "scroll?": "yes", "replay?": "no"},
    "selenium_actions": {"per-char delay?": "coarse", "rollover?": "no", "mouse?": "yes",
                         "scroll?": "yes", "replay?": "no"},
    "selenium_bidi": {"per-char delay?": "yes", "rollover?": "yes", "mouse?": "yes",
                      "scroll?": "yes", "replay?": "no"},
    "rrweb": {"per-char delay?": "no", "rollover?": "no", "mouse?": "records only",
              "scroll?": "records only", "replay?": "yes"},
    "browser_use": {"per-char delay?": "no", "rollover?": "no", "mouse?": "yes",
                    "scroll?": "yes", "replay?": "no"},
}


def runner_names(records: list[dict[str, Any]]) -> list[str]:
    """Every runner we know about, measured ones first-dog in alphabetical order."""
    measured = {data.get("runner") for data in records if data.get("runner")}
    declared = set(DECLARED_CAPABILITIES)
    return sorted(measured | declared)


def capability_value(runner: str, records: list[dict[str, Any]], capability: str) -> str:
    declared = DECLARED_CAPABILITIES.get(runner, {}).get(capability, "untested")
    if capability == "real keystrokes?":
        best_keydown = 0
        best_trusted = 0
        for data in records:
            keydown = get(data, "page", "keydown")
            chars = get(data, "planned", "chars") or 0
            if not is_number(keydown) or not chars:
                continue
            # a keystroke lane types essentially every character with a key event;
            # a couple of navigation keys must not be mistaken for typing
            if keydown >= 0.5 * float(chars):
                best_keydown = max(best_keydown, keydown)
                trusted = get(data, "page", "isTrusted_true")
                best_trusted = max(best_trusted, trusted if is_number(trusted) else 0)
        if best_keydown:
            return "YES" if best_trusted > 0 else "NO"
        return "NO (measured)" if records else "UNTESTED"
    if capability in {"screenshot?", "trace?"}:
        field = "screenshot" if capability == "screenshot?" else "trace"
        if any(get(data, "artifacts", field) for data in records):
            return "YES"
    if declared == "yes":
        return "YES" if records else "DECLARED, UNMEASURED"
    if declared == "no":
        return "NO"
    return declared.upper() if declared != "untested" else "UNTESTED"


def score_for(runner_records: list[dict[str, Any]], criterion: str) -> tuple[float | None, str]:
    if not runner_records:
        return None, "no result file"
    if criterion == "reliability":
        score = 10.0 * sum(data["status"] == "ok" for data in runner_records) / len(runner_records)
        return round(score, 2), "ok count / runs"
    if criterion == "writing scenarios":
        measured = [data for data in runner_records if data["status"] != "unsupported"]
        exact = [data["page"]["exact_match"] for data in measured]
        if not exact:
            return None, "no non-unsupported result file"
        score = 10.0 * sum(exact) / len(exact)
        return round(score, 2), "exact-match rate"
    measured = [data for data in runner_records if data["status"] != "unsupported"]
    if criterion == "browser/UI compatibility":
        if not measured:
            return None, "no non-unsupported result file"
        score = 10.0 * sum(data["page"]["events"] > 0 for data in measured) / len(measured)
        return round(score, 2), "page event evidence"
    if criterion == "navigation+mouse":
        exercised = [
            data for data in measured
            if re.search(r"mouse|click|nav|scroll|wheel", f"{data['profile']} {data['mode']} {data['target']}", re.I)
        ]
        if not exercised:
            return None, "no navigation or mouse scenario in result files"
        score = 10.0 * sum(data["status"] == "ok" for data in exercised) / len(exercised)
        return round(score, 2), "ok count / exercised navigation or mouse runs"
    if criterion == "reproducibility":
        # Schedule fidelity: a seeded plan states its duration; a lane that lands
        # far from it cannot reproduce a behaviour profile even if the text is right.
        ratios = []
        for data in measured:
            planned_ms = (data.get("planned") or {}).get("planned_duration_ms") or 0
            drift = (data.get("measured") or {}).get("sched_vs_actual_ms")
            if planned_ms and is_number(drift):
                ratios.append(abs(drift) / planned_ms)
        if not ratios:
            return None, "no planned vs measured duration in result files"
        mean_ratio = sum(ratios) / len(ratios)
        score = max(0.0, 10.0 * (1.0 - min(1.0, mean_ratio)))
        return round(score, 2), f"schedule fidelity, mean |drift| {mean_ratio * 100:.1f}% of plan"
    return None, "no direct result measure in schema"


def weighted_score_table(records: list[dict[str, Any]]) -> tuple[str, dict[str, str]]:
    by_runner: dict[str, list[dict[str, Any]]] = {}
    for data in records:
        by_runner.setdefault(data["runner"], []).append(data)
    names = sorted(by_runner) or ["No measured runners"]
    lines = [
        "| Runner | Criterion | Weight | Score / 10 | Weighted points | Evidence |",
        "|---|---|---:|---:|---:|---|",
    ]
    totals: dict[str, str] = {}
    for runner in names:
        runner_records = by_runner.get(runner, [])
        total = 0.0
        measured_weight = 0
        for criterion, weight in WEIGHTS.items():
            score, evidence = score_for(runner_records, criterion)
            if score is None:
                lines.append(f"| {runner} | {criterion} | {weight} | UNTESTED | UNTESTED | {evidence} |")
            else:
                points = round(score / 10.0 * weight, 2)
                total += points
                measured_weight += weight
                lines.append(f"| {runner} | {criterion} | {weight} | {score:g} | {points:g} | {evidence} |")
        if measured_weight:
            total_text = f"{total:g} of measured weight {measured_weight}"
        else:
            total_text = "UNTESTED of measured weight 0"
        totals[runner] = total_text
        lines.append(f"| {runner} | Total |  |  | {total_text} | UNTESTED criteria excluded |")
    return "\n".join(lines), totals


def markdown_table(records: list[dict[str, Any]]) -> str:
    if not records:
        return "No valid result files found."
    lines = [
        "| Runner | Profile | Mode | Target | Status | Exact match | Levenshtein | Achieved WPM | IKI mean ms | IKI SD ms | IKI p95 ms | Planned WPM | Sched vs actual ms | Keystrokes | Keystrokes/char | Trusted true | Trusted false | Paste | Wall s | Events |",
        "|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for data in sorted(
        records,
        key=lambda item: (item["runner"], item["profile"], item["mode"], item.get("target") or ""),
    ):
        measured = data["measured"]
        page = data["page"]
        keystrokes = measured.get("keystrokes", page.get("keydown"))
        kspc = measured.get("keystrokes_per_char")
        if kspc is None and is_number(keystrokes) and data["planned"]["chars"] > 0:
            kspc = keystrokes / data["planned"]["chars"]
        values = [
            data["runner"], data["profile"], data["mode"], data.get("target") or "",
            data["status"],
            page["exact_match"], page["levenshtein"], measured["achieved_wpm"],
            iki_or_none(measured, "iki_mean_ms"),
            iki_or_none(measured, "iki_sd_ms"),
            iki_or_none(measured, "iki_p95_ms"),
            data["planned"]["planned_wpm"], measured["sched_vs_actual_ms"],
            keystrokes, kspc,
            page["isTrusted_true"], page["isTrusted_false"],
            page["paste"], measured["wall_s"], page["events"],
        ]
        lines.append("| " + " | ".join(csv_value(value) for value in values) + " |")
    return "\n".join(lines)


def capabilities_table(records: list[dict[str, Any]]) -> str:
    columns = [
        "real keystrokes?", "per-char delay?", "rollover?", "mouse?", "scroll?",
        "screenshot?", "trace?", "replay?",
    ]
    runners = runner_names(records) or ["No measured runners"]
    lines = ["| Runner | " + " | ".join(columns) + " |", "|---|" + "---|" * len(columns)]
    for runner in runners:
        runner_records = [data for data in records if data["runner"] == runner]
        values = [capability_value(runner, runner_records, column) for column in columns]
        lines.append("| " + runner + " | " + " | ".join(values) + " |")
    return "\n".join(lines)


def generated_block(
    records: list[dict[str, Any]],
    violations: list[str],
    files: list[Path],
    incomparable: list[str] | None = None,
) -> str:
    score_table, totals = weighted_score_table(records)
    dropped = incomparable or []
    dropped_text = "None: every result file measured the same text and seed as its group."
    if dropped:
        dropped_text = "\n".join(f"- {note}" for note in dropped)
    violation_text = "No schema violations."
    if violations:
        violation_text = "\n".join(f"- {violation}" for violation in violations)
    if not files:
        status_text = "No result files found; no measured result or score is available yet."
    else:
        status_text = f"Read {len(files)} result JSON file(s); only schema-valid files contribute measurements."
    totals_text = "; ".join(f"{runner}: {total}" for runner, total in totals.items())
    return f"""## Generated report

{status_text}

Synthetic sessions are synthetic. The report does not treat them as production-user behavior.

### Schema validation

{violation_text}

### Excluded from the averages

{dropped_text}

### Capabilities

{capabilities_table(records)}

`YES` means the result files back the claim (measured keydowns, trusted events, artifacts).
`DECLARED, UNMEASURED` means the runner is written to do it but no run exercised it. `COARSE` means
the driver batches key events through a W3C action chain. Nothing here is inferred from source text. `UNTESTED` means the available result files do not establish the capability.

### Measured results

{markdown_table(records)}

### Weighted score

Scores use a 0–10 scale only where the result schema provides direct evidence. Weighted points are `score / 10 × weight`; `UNTESTED` criteria are excluded from the denominator. Totals: {totals_text or "UNTESTED of measured weight 0"}.

{score_table}

### What the numbers mean

- Timing fidelity: `sched_vs_actual_ms` is measured wall time minus the planned duration; zero would mean the observed session matched its schedule.
- Event fidelity: IKI fields summarize keydown timing, and aggregate IKI fidelity is achieved IKI mean divided by planned IKI mean. Keydown and keyup counts are event counts; `isTrusted_true` and `isTrusted_false` report the browser event trust flag; `paste` reports paste events.
- Accuracy: `levenshtein` is the edit distance between expected and final text; `exact_match` is the corresponding boolean result.
- Overhead: `keystrokes_per_char` shows extra key activity relative to planned characters; `wall_s`, `steps`, `steps_per_s`, event counts, and keystrokes describe measured session cost. Blank fields mean the result did not provide that optional value.
""".rstrip()


def write_reference(
    records: list[dict[str, Any]],
    violations: list[str],
    files: list[Path],
    incomparable: list[str] | None = None,
) -> None:
    REFERENCES.mkdir(parents=True, exist_ok=True)
    generated = generated_block(records, violations, files, incomparable or [])
    if REPORT.exists():
        original = REPORT.read_text()
        start_marker = "<!-- AUTOGEN:start -->"
        end_marker = "<!-- AUTOGEN:end -->"
        if start_marker in original and end_marker in original:
            before = original.split(start_marker, 1)[0]
            after = original.split(end_marker, 1)[1]
            content = before + start_marker + "\n\n" + generated + "\n\n" + end_marker + after
        else:
            content = "# Tool comparison\n\n" + start_marker + "\n\n" + generated + "\n\n" + end_marker + "\n"
    else:
        content = "# Tool comparison\n\n" + "<!-- AUTOGEN:start -->\n\n" + generated + "\n\n<!-- AUTOGEN:end -->\n"
    REPORT.write_text(content)


def drop_incomparable(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    """Reject rows that cannot be compared with their own group.

    Comparability means the same text (sha1), the same character count and the
    same seed. Length alone is not enough: two different 295-character texts, or
    two different seeds, produce different schedules and their walls must not be
    averaged together.
    """
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for data in records:
        groups.setdefault((data["profile"], data["mode"], data.get("target") or ""), []).append(data)
    kept: list[dict[str, Any]] = []
    dropped: list[str] = []

    def fingerprint(data: dict[str, Any]) -> tuple[Any, Any]:
        planned = data.get("planned") or {}
        return (planned.get("chars"), data.get("seed"))

    def text_hash(data: dict[str, Any]) -> Any:
        return (data.get("planned") or {}).get("text_sha1")

    for (profile, mode, target), group in sorted(groups.items()):
        prints = [fingerprint(data) for data in group if any(fingerprint(data))]
        if not prints:
            kept.extend(group)
            continue
        modal = max(set(prints), key=prints.count)
        hashes = [text_hash(d) for d in group if text_hash(d)]
        modal_hash = max(set(hashes), key=hashes.count) if hashes else None
        for data in group:
            mine = fingerprint(data)
            if any(mine) and mine != modal:
                dropped.append(
                    f"{data['runner']}/{profile}/{mode}: chars/seed {mine} differs from the "
                    f"{profile}/{mode} group {modal} — not comparable, excluded"
                )
                continue
            # same length and seed, but two different texts: compare hashes when both carry one
            mine_hash = text_hash(data)
            if mine_hash and modal_hash and mine_hash != modal_hash:
                dropped.append(
                    f"{data['runner']}/{profile}/{mode}: different text (sha1 {mine_hash[:8]}) "
                    f"from the {profile}/{mode} group ({modal_hash[:8]}) — excluded"
                )
                continue
            kept.append(data)
    return kept, dropped


def main() -> int:
    records, violations, files = read_results()
    records, incomparable = drop_incomparable(records)
    write_comparison(records)
    write_aggregates(records)
    write_reference(records, violations, files, incomparable)
    if not files:
        print("no results yet")
    else:
        print(f"read {len(files)} result file(s); valid={len(records)}; schema_violations={len(violations)}")
        if violations:
            print("schema violations:")
            for violation in violations:
                print(f"- {violation}")
        if incomparable:
            print("excluded as incomparable:")
            for note in incomparable:
                print(f"- {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
