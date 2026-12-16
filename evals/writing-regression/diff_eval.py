#!/usr/bin/env python3
"""Lint and diff before/after output directories across skill version bumps,
or run the held-out human vs AI-slop calibration suite (--held-out).

Stdlib only. Imports ../../scripts/slop_lint.py for deterministic BLOCK/WARN checks
and computes basic rhythm metrics (word count, sentence count, mean/stdev words
per sentence) for each matching output file across <before_dir> and <after_dir>.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import slop_lint  # noqa: E402

SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")


@dataclass
class DocMetrics:
    path: str
    words: int
    sentences: int
    mean_sent_words: float
    stdev_sent_words: float
    blocks: int
    warns: int
    block_rules: list[str]
    warn_rules: list[str]


def compute_metrics(path: Path, exempt_slugs: list[str]) -> DocMetrics:
    text = path.read_text(encoding="utf-8")
    lint_res = slop_lint.lint_text(text, exempt_slugs=exempt_slugs, source=str(path))
    prose = slop_lint.strip_non_prose(text).strip()

    words = WORD_RE.findall(prose)
    raw_sents = [s.strip() for s in SENTENCE_SPLIT_RE.split(prose) if s.strip()]
    sent_lengths = [len(WORD_RE.findall(s)) for s in raw_sents]
    sent_lengths = [n for n in sent_lengths if n > 0]

    if sent_lengths:
        mean_w = sum(sent_lengths) / len(sent_lengths)
        var = sum((n - mean_w) ** 2 for n in sent_lengths) / len(sent_lengths)
        stdev_w = math.sqrt(var)
    else:
        mean_w = 0.0
        stdev_w = 0.0

    return DocMetrics(
        path=str(path),
        words=len(words),
        sentences=len(sent_lengths),
        mean_sent_words=round(mean_w, 2),
        stdev_sent_words=round(stdev_w, 2),
        blocks=len(lint_res.blocks),
        warns=len(lint_res.warns),
        block_rules=[f.rule for f in lint_res.blocks],
        warn_rules=[f.rule for f in lint_res.warns],
    )


def collect_files(root: Path) -> dict[str, Path]:
    files: dict[str, Path] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in (".txt", ".md"):
            rel = str(p.relative_to(root))
            files[rel] = p
    return files


def load_prompt_ids(prompts_path: Path | None) -> dict[str, dict[str, str]]:
    if not prompts_path or not prompts_path.is_file():
        return {}
    out: dict[str, dict[str, str]] = {}
    for line in prompts_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        pid = obj.get("id")
        if pid:
            out[pid] = obj
    return out


DEFAULT_HELD_OUT_DIR = Path(__file__).resolve().parent / "held-out"


def load_jsonl(path: Path) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        items.append(json.loads(line))
    return items


def run_held_out(held_out_dir: Path, as_json: bool) -> int:
    human_path = held_out_dir / "human.jsonl"
    ai_path = held_out_dir / "ai.jsonl"
    if not human_path.is_file():
        print(f"ERROR: missing held-out file: {human_path}", file=sys.stderr)
        return 2
    if not ai_path.is_file():
        print(f"ERROR: missing held-out file: {ai_path}", file=sys.stderr)
        return 2

    human_items = load_jsonl(human_path)
    ai_items = load_jsonl(ai_path)

    def eval_split(items: list[dict[str, str]], split_name: str) -> dict[str, object]:
        rows: list[dict[str, object]] = []
        blocked = 0
        warned = 0
        any_caught = 0
        for item in items:
            item_id = item.get("id", "?")
            surface = item.get("surface", "docs")
            text = item.get("text", "")
            res = slop_lint.lint_text(
                text,
                source=f"{split_name}:{item_id}",
                surface=surface,
            )
            has_block = len(res.blocks) > 0
            has_warn = len(res.warns) > 0
            if has_block:
                blocked += 1
            if has_warn:
                warned += 1
            if has_block or has_warn:
                any_caught += 1
            rows.append(
                {
                    "id": item_id,
                    "surface": surface,
                    "genre": item.get("genre", ""),
                    "blocks": len(res.blocks),
                    "warns": len(res.warns),
                    "block_rules": [f.rule for f in res.blocks],
                    "warn_rules": [f.rule for f in res.warns],
                }
            )
        total = len(items)
        return {
            "total": total,
            "blocked": blocked,
            "warned": warned,
            "any_caught": any_caught,
            "block_rate": round((blocked / total) * 100.0, 2) if total else 0.0,
            "warn_rate": round((warned / total) * 100.0, 2) if total else 0.0,
            "any_catch_rate": round((any_caught / total) * 100.0, 2) if total else 0.0,
            "rows": rows,
        }

    human_eval = eval_split(human_items, "human")
    ai_eval = eval_split(ai_items, "ai")

    payload = {
        "held_out_dir": str(held_out_dir),
        "human_false_block_rate": human_eval["block_rate"],
        "human_warn_rate": human_eval["warn_rate"],
        "ai_block_rate": ai_eval["block_rate"],
        "ai_any_catch_rate": ai_eval["any_catch_rate"],
        "human": human_eval,
        "ai": ai_eval,
    }

    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Held-out eval: {held_out_dir}")
        print(
            f"  human_false_block_rate: {human_eval['blocked']}/{human_eval['total']} "
            f"= {human_eval['block_rate']:.1f}%"
        )
        print(
            f"  human_warn_rate:        {human_eval['warned']}/{human_eval['total']} "
            f"= {human_eval['warn_rate']:.1f}%"
        )
        print(
            f"  ai_block_rate:          {ai_eval['blocked']}/{ai_eval['total']} "
            f"= {ai_eval['block_rate']:.1f}%"
        )
        print(
            f"  ai_any_catch_rate:      {ai_eval['any_caught']}/{ai_eval['total']} "
            f"= {ai_eval['any_catch_rate']:.1f}%"
        )
        human_blocks = [r for r in human_eval["rows"] if r["blocks"] > 0]
        if human_blocks:
            print("\nHuman false BLOCKs:")
            for r in human_blocks:
                print(f"  - {r['id']} ({r['surface']}): {r['block_rules']}")
        ai_misses = [r for r in ai_eval["rows"] if r["blocks"] == 0 and r["warns"] == 0]
        if ai_misses:
            print("\nAI missed items (0 BLOCK, 0 WARN):")
            for r in ai_misses:
                print(f"  - {r['id']} ({r['surface']})")

    return 1 if human_eval["blocked"] > 0 else 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lint and diff before/after writing regression outputs, or run --held-out eval."
    )
    parser.add_argument("before_dir", nargs="?", type=Path, help="Baseline output directory.")
    parser.add_argument("after_dir", nargs="?", type=Path, help="Candidate output directory.")
    parser.add_argument(
        "--held-out",
        action="store_true",
        help="Run held-out human vs AI-slop calibration eval.",
    )
    parser.add_argument(
        "--held-out-dir",
        type=Path,
        default=DEFAULT_HELD_OUT_DIR,
        help=f"Directory containing human.jsonl and ai.jsonl (default: {DEFAULT_HELD_OUT_DIR}).",
    )
    parser.add_argument(
        "--prompts",
        type=Path,
        default=None,
        help="Optional prompts.jsonl path to annotate categories/word targets.",
    )
    parser.add_argument(
        "--exempt-slug",
        action="append",
        dest="exempt_slugs",
        default=[],
        help="Exempt slug(s) forwarded to slop_lint.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output machine-readable JSON diff.",
    )
    parser.add_argument(
        "--fail-on-regression",
        action="store_true",
        help="Exit non-zero if after_dir introduces any new BLOCK count over before_dir.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.held_out:
        return run_held_out(args.held_out_dir, args.as_json)

    if not args.before_dir or not args.after_dir:
        print("ERROR: before_dir and after_dir are required unless --held-out is set.", file=sys.stderr)
        return 2
    if not args.before_dir.is_dir():
        print(f"ERROR: before_dir not found: {args.before_dir}", file=sys.stderr)
        return 2
    if not args.after_dir.is_dir():
        print(f"ERROR: after_dir not found: {args.after_dir}", file=sys.stderr)
        return 2

    before_files = collect_files(args.before_dir)
    after_files = collect_files(args.after_dir)
    all_keys = sorted(set(before_files.keys()) | set(after_files.keys()))
    prompts_meta = load_prompt_ids(args.prompts)

    rows: list[dict[str, object]] = []
    block_regressions = 0
    total_before_blocks = 0
    total_after_blocks = 0
    total_before_warns = 0
    total_after_warns = 0

    for key in all_keys:
        b_path = before_files.get(key)
        a_path = after_files.get(key)
        b_met = compute_metrics(b_path, args.exempt_slugs) if b_path else None
        a_met = compute_metrics(a_path, args.exempt_slugs) if a_path else None

        b_blocks = b_met.blocks if b_met else 0
        a_blocks = a_met.blocks if a_met else 0
        b_warns = b_met.warns if b_met else 0
        a_warns = a_met.warns if a_met else 0

        total_before_blocks += b_blocks
        total_after_blocks += a_blocks
        total_before_warns += b_warns
        total_after_warns += a_warns

        if a_blocks > b_blocks:
            block_regressions += 1

        stem = Path(key).stem
        meta = prompts_meta.get(stem, {})
        rows.append(
            {
                "file": key,
                "category": meta.get("category", ""),
                "word_target": meta.get("word_target", ""),
                "before": asdict(b_met) if b_met else None,
                "after": asdict(a_met) if a_met else None,
                "delta_blocks": a_blocks - b_blocks,
                "delta_warns": a_warns - b_warns,
                "delta_words": (a_met.words if a_met else 0) - (b_met.words if b_met else 0),
                "delta_stdev": round(
                    (a_met.stdev_sent_words if a_met else 0.0)
                    - (b_met.stdev_sent_words if b_met else 0.0),
                    2,
                ),
            }
        )

    summary = {
        "before_dir": str(args.before_dir),
        "after_dir": str(args.after_dir),
        "files_compared": len(all_keys),
        "before_blocks": total_before_blocks,
        "after_blocks": total_after_blocks,
        "delta_blocks": total_after_blocks - total_before_blocks,
        "before_warns": total_before_warns,
        "after_warns": total_after_warns,
        "delta_warns": total_after_warns - total_before_warns,
        "block_regressions": block_regressions,
        "rows": rows,
    }

    if args.as_json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Diff eval: {args.before_dir} -> {args.after_dir} ({len(all_keys)} file(s))")
        print(
            "| File | BLOCK (before -> after) | WARN (before -> after) | Words (b -> a) | Sent SD (b -> a) |"
        )
        print("| --- | --- | --- | --- | --- |")
        for r in rows:
            b = r["before"]
            a = r["after"]
            b_blk = b["blocks"] if isinstance(b, dict) else "-"
            a_blk = a["blocks"] if isinstance(a, dict) else "-"
            b_wrn = b["warns"] if isinstance(b, dict) else "-"
            a_wrn = a["warns"] if isinstance(a, dict) else "-"
            b_w = b["words"] if isinstance(b, dict) else "-"
            a_w = a["words"] if isinstance(a, dict) else "-"
            b_sd = b["stdev_sent_words"] if isinstance(b, dict) else "-"
            a_sd = a["stdev_sent_words"] if isinstance(a, dict) else "-"
            print(
                f"| {r['file']} | {b_blk} -> {a_blk} ({r['delta_blocks']:+d}) | "
                f"{b_wrn} -> {a_wrn} ({r['delta_warns']:+d}) | "
                f"{b_w} -> {a_w} | {b_sd} -> {a_sd} |"
            )
        print(
            f"\nTOTAL: BLOCK {total_before_blocks} -> {total_after_blocks} "
            f"({total_after_blocks - total_before_blocks:+d}), "
            f"WARN {total_before_warns} -> {total_after_warns} "
            f"({total_after_warns - total_before_warns:+d}), "
            f"file regressions: {block_regressions}"
        )

    if args.fail_on_regression and block_regressions > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
