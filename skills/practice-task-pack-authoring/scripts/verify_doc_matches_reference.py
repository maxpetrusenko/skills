#!/usr/bin/env python3
"""Verify that ```python blocks in a markdown doc match functions in a reference .py.

Usage:
    python verify_doc_matches_reference.py <doc.md> <reference.py> [--prefix plan_]

Compares function bodies ignoring docstrings, type annotations, and argument
shape (names/defaults). Exit 0 if every reference function whose name starts
with --prefix appears in the doc's code blocks with identical logic; exit 1
otherwise (prints missing / mismatched names).

Example (used for task07):
    python verify_doc_matches_reference.py \
        task07_kv_engine_scheduler/SOLUTIONS.md \
        task07_kv_engine_scheduler/reference_solution.py --prefix plan_
"""
import argparse
import ast
import re
import sys
from pathlib import Path


def normalized(source):
    tree = ast.parse(source)
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            node = ast.parse(ast.unparse(node)).body[0]  # deep copy
            node.args = ast.arguments(
                posonlyargs=[], args=[], vararg=None,
                kwonlyargs=[], kw_defaults=[], kwarg=None, defaults=[],
            )
            node.returns = None
            if (node.body and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                node.body = node.body[1:]  # drop docstring
            out[node.name] = ast.dump(node, include_attributes=False)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc", help="markdown file containing ```python blocks")
    ap.add_argument("reference", help="reference .py file")
    ap.add_argument("--prefix", default="", help="only compare functions with this name prefix")
    args = ap.parse_args()

    ref = normalized(Path(args.reference).read_text())
    md = Path(args.doc).read_text()
    blocks = re.findall(r"```python\n(.*?)```", md, re.S)
    doc = normalized("\n\n".join(blocks))

    relevant = [k for k in ref if not args.prefix or k.startswith(args.prefix)]
    missing = [k for k in relevant if k not in doc]
    mismatch = [k for k in relevant if k in doc and ref[k] != doc[k]]

    if missing or mismatch:
        print(f"missing:    {missing or 'none'}")
        print(f"mismatched: {mismatch or 'none'}")
        return 1
    print(f"OK: {len(relevant)} function(s) in doc match reference")
    return 0


if __name__ == "__main__":
    sys.exit(main())
