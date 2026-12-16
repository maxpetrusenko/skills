#!/usr/bin/env python3
"""Regression tests for anti_slop_check.py (2026-09-04).

No tests existed for this gate before today, despite several live edits this
session (frame_openers, SOURCE_FRAMING role-nouns, glue_pivots additions).
Each test below is anchored to a REAL example that was either a live miss
(caught by Max, then fixed) or a real hit in a real article -- not invented
cases. Run directly: `python3 test_anti_slop_check.py` (stdlib unittest,
no external deps, matching the gate script's own "stdlib only" convention).
"""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import unittest

SCRIPT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "anti_slop_check.py")
spec = importlib.util.spec_from_file_location("anti_slop_check", SCRIPT_PATH)
anti_slop_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(anti_slop_check)


def run_check(text):
    """check() prints its JSON to stdout as a side effect (that's how the CLI
    works) -- swallow it here so test output stays readable."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
        path = f.name
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return anti_slop_check.check(path)
    finally:
        os.unlink(path)


class FrameOpenerTests(unittest.TestCase):
    """2026-09-04: Max: 'here is another issue of wording i hate' -- three real
    hits in the $730B article, none caught by any existing pattern until today."""

    def test_catches_the_three_real_hits(self):
        cases = [
            "The practical stance is not to refuse the tool.",
            "The useful thing to come out of it: a person's worth finally became visible.",
            "The hardest thing to accept is that the people who cut jobs early were not reckless.",
        ]
        for sentence in cases:
            with self.subTest(sentence=sentence):
                res = run_check(f"## Title\n\n### Subtitle\n\n{sentence} More prose follows here to pad it out.\n")
                self.assertGreaterEqual(res["frame_openers"], 1, f"missed: {sentence!r}")
                self.assertIn("frame_opener", res["issues"])

    def test_counts_all_three_in_one_article(self):
        text = (
            "## Title\n\n### Subtitle\n\n"
            "The practical stance is not to refuse the tool. It is to use AI to multiply the work.\n\n"
            "The useful thing to come out of it: a person's worth finally became visible.\n\n"
            "The hardest thing to accept is that the people who cut jobs early were not reckless.\n"
        )
        res = run_check(text)
        self.assertEqual(res["frame_openers"], 3)

    def test_no_false_positive_on_clean_prose(self):
        text = (
            "## Title\n\n### Subtitle\n\n"
            "Ford brought back 350 veteran engineers to train the AI. "
            "The stock jumped 17 percent the day the product launched. "
            "Companies spent 730 billion dollars chasing a number that never meant what they thought it meant.\n"
        )
        res = run_check(text)
        self.assertEqual(res["frame_openers"], 0)
        self.assertNotIn("frame_opener", res["issues"])


class SourceFramingRoleNounTests(unittest.TestCase):
    """2026-09-04: Max: 'authors says, or name of the author thinks or whatever'
    -- SOURCE_FRAMING caught interview/video/transcript framing but not these
    four generic role-nouns until today."""

    def test_catches_added_role_nouns(self):
        cases = [
            "The author thinks this changes everything.",
            "The speaker paused before answering the question.",
            "The guest mentioned a detail nobody expected.",
            "The narrator explains what happens next.",
        ]
        for sentence in cases:
            with self.subTest(sentence=sentence):
                res = run_check(f"## Title\n\n### Subtitle\n\n{sentence} More prose follows to pad it out here.\n")
                self.assertGreaterEqual(res["source_framing_refs"], 1, f"missed: {sentence!r}")
                self.assertIn("source_framing", res["issues"])

    def test_still_catches_original_patterns(self):
        res = run_check("## T\n\n### S\n\nIn this video the presenter explains the whole transcript in detail.\n")
        self.assertGreaterEqual(res["source_framing_refs"], 1)

    def test_no_false_positive_on_unrelated_author_usage(self):
        # "authored" / "author of" without "the author" as a subject shouldn't trip it.
        text = "## T\n\n### S\n\nShe authored three novels before turning forty and started a magazine.\n"
        res = run_check(text)
        self.assertEqual(res["source_framing_refs"], 0)


class RegressionTests(unittest.TestCase):
    """Confirm today's edits didn't silently break patterns that existed before."""

    def test_glue_pivot_which_is_why_still_caught(self):
        res = run_check("## T\n\n### S\n\nThe bill kept climbing, which is why enterprises started throttling spend.\n")
        self.assertGreaterEqual(res["glue_pivots"], 1)

    def test_not_but_count_clean_on_plain_prose(self):
        res = run_check("## T\n\n### S\n\nThe company spent 730 billion dollars and rehired the humans it cut.\n")
        self.assertEqual(res["not_but_count"], 0)

    def test_em_dash_threshold(self):
        text = "## T\n\n### S\n\n" + "A clean sentence with no dashes at all in it whatsoever today. " * 3
        res = run_check(text)
        self.assertEqual(res["em_dashes"], 0)
        self.assertNotIn("decorative_em_dash", res["issues"])

    def test_clean_article_has_empty_issues(self):
        text = (
            "## A Clean Title With No Banned Patterns\n\n"
            "### A subtitle that teases without explaining the whole thing\n\n"
            "Companies spent 730 billion dollars trying to replace workers with AI. "
            "Then they quietly hired the same workers back. "
            "Ford brought veteran engineers back to train the machine that was supposed to replace them.\n"
        )
        res = run_check(text)
        self.assertEqual(res["issues"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
