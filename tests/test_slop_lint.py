"""Unit and drift tests for scripts/slop_lint.py.

Compatible with both unittest and pytest:
  python3 -m unittest tests/test_slop_lint.py -v
  pytest tests/test_slop_lint.py -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import slop_lint  # noqa: E402


def _rules(result: slop_lint.LintResult, severity: str | None = None) -> list[str]:
    if severity is None:
        return [f.rule for f in result.findings]
    return [f.rule for f in result.findings if f.severity == severity]


class TestSocialHardening(unittest.TestCase):
    """PR #12: lowercase and no-period social text hardening."""

    def test_sycophantic_openers_block_lowercase_and_no_period(self) -> None:
        cases = [
            "love this",
            "love this approach",
            "great question!",
            "Great point, I agree.",
            "absolutely",
            "spot on",
            "that's a great question about caching",
        ]
        for text in cases:
            with self.subTest(text=text):
                res = slop_lint.lint_text(text, surface="x")
                self.assertIn("sycophantic-opener", _rules(res, "BLOCK"))

    def test_mid_sentence_love_this_does_not_block(self) -> None:
        res = slop_lint.lint_text("I love this tool for quick diffs.", surface="x")
        self.assertEqual(res.blocks, [])

    def test_mic_drop_lowercase_no_period_warns(self) -> None:
        for text in (
            "and that's the point",
            "that's the real takeaway",
            "full stop",
        ):
            with self.subTest(text=text):
                res = slop_lint.lint_text(text, surface="x")
                self.assertIn("mic-drop-closer", _rules(res, "WARN"))

    def test_concession_lowercase_warns(self) -> None:
        res = slop_lint.lint_text("while this works, it breaks under load", surface="x")
        self.assertIn("balanced-concession", _rules(res, "WARN"))

    def test_two_sentence_contrast_pivot_blocks(self) -> None:
        for text in (
            "This isn't X. It's Y.",
            "That's not a delay. It's a dropped packet.",
            "It's not speed. That's reliability.",
            "this is not a patch. it's a rewrite.",
        ):
            with self.subTest(text=text):
                res = slop_lint.lint_text(text, surface="x")
                self.assertIn("contrast-pivot:two-sentence", _rules(res, "BLOCK"))

    def test_quoted_contrast_pivot_does_not_block(self) -> None:
        for text in (
            'The PR now catches two-sentence pivots like "This isn\'t X. It\'s Y." in prose.',
            'Docs quote "not just faster, but cheaper" as a banned example.',
            "We documented 'it is not a patch, it is a rewrite' in the changelog.",
        ):
            with self.subTest(text=text):
                res = slop_lint.lint_text(text, surface="docs")
                self.assertEqual(res.blocks, [])


class TestSurfaces(unittest.TestCase):
    """PR #12: expanded short social surfaces."""

    NEW_SOCIAL_SURFACES = ("reddit", "hn", "bluesky", "ig", "sms")

    def test_new_surfaces_in_valid_and_skip_rhythm(self) -> None:
        # 42-word single sentence + 60+ word block that would trigger rhythm checks on docs.
        long_sentence = " ".join(["token"] * 42) + "."
        filler = " ".join(["word"] * 25) + "."
        sample = f"{long_sentence} {filler}"

        for surf in self.NEW_SOCIAL_SURFACES:
            with self.subTest(surface=surf):
                self.assertIn(surf, slop_lint.VALID_SURFACES)
                self.assertNotIn(surf, slop_lint.RHYTHM_SURFACES)
                res = slop_lint.lint_text(sample, surface=surf)
                rhythm_rules = [r for r in _rules(res) if r.startswith("rhythm:")]
                self.assertEqual(rhythm_rules, [])

    def test_new_surfaces_still_enforce_block_rhetoric(self) -> None:
        for surf in self.NEW_SOCIAL_SURFACES:
            with self.subTest(surface=surf):
                res = slop_lint.lint_text("love this", surface=surf)
                self.assertIn("sycophantic-opener", _rules(res, "BLOCK"))
                res_semi = slop_lint.lint_text("first part; second part", surface=surf)
                self.assertIn("semicolon", _rules(res_semi, "BLOCK"))


class TestWedgeNarrowing(unittest.TestCase):
    """PR #12: narrow wedge ban allows colloquial engineering passives."""

    def test_getting_wedged_and_wedged_pass(self) -> None:
        for text in (
            "The worker keeps getting wedged on stale locks.",
            "A wedged volume blocks every tick until power-cycled.",
        ):
            with self.subTest(text=text):
                res = slop_lint.lint_text(text, surface="docs")
                self.assertEqual(res.blocks, [])
                self.assertEqual(res.warns, [])

    def test_metaphor_wedge_warns_not_blocks(self) -> None:
        for text in (
            "We need a market wedge to enter enterprise.",
            "This feature is our strategic wedge.",
            "Pick a wedge and expand from there.",
        ):
            with self.subTest(text=text):
                res = slop_lint.lint_text(text, surface="docs")
                self.assertEqual(res.blocks, [])
                self.assertIn("warn-buzzword", _rules(res, "WARN"))

    def test_wedge_metalanguage_does_not_warn(self) -> None:
        for text in (
            "The wedge ban now skips passive forms.",
            "We narrowed the wedge rule to nouns only.",
            "Check the wedge regex in the test suite.",
        ):
            with self.subTest(text=text):
                res = slop_lint.lint_text(text, surface="docs")
                self.assertEqual(res.blocks, [])
                self.assertEqual(res.warns, [])


class TestMarathonThreshold(unittest.TestCase):
    """PR #12: marathon sentence threshold bumped from >32 to >38 words."""

    def _make_block_with_sentence_len(self, target_len: int) -> str:
        # Distinct words avoid phrase-echo; include short sentences to avoid cadence/short-sentence WARNs.
        target_sent = " ".join(f"w{i}" for i in range(target_len)) + "."
        pad = (
            "Short check passed. "
            "Logs stayed clean. "
            "Retry ran once after timeout and finished cleanly without dropping any queued jobs. "
            "Done."
        )
        return f"{target_sent} {pad}"

    def test_35_word_sentence_passes(self) -> None:
        text = self._make_block_with_sentence_len(35)
        res = slop_lint.lint_text(text, surface="docs")
        self.assertNotIn("rhythm:marathon-sentence", _rules(res, "WARN"))

    def test_40_word_sentence_warns(self) -> None:
        text = self._make_block_with_sentence_len(40)
        res = slop_lint.lint_text(text, surface="docs")
        self.assertIn("rhythm:marathon-sentence", _rules(res, "WARN"))


class TestPhraseEchoIdentifierExemption(unittest.TestCase):
    """PR #12: code spans, snake_case, camelCase, and PascalCase exempt from phrase-echo."""

    def test_snake_case_does_not_false_warn(self) -> None:
        text = (
            "Update user_session_id before retrying the job. "
            "Log user_session_id when the socket closes."
        )
        res = slop_lint.lint_text(text, surface="docs")
        self.assertNotIn("rhythm:phrase-echo", _rules(res, "WARN"))

    def test_camel_and_pascal_case_do_not_false_warn(self) -> None:
        text = (
            "Call fetchUserToken inside AuthManager once. "
            "Then inspect fetchUserToken inside AuthManager logs."
        )
        res = slop_lint.lint_text(text, surface="docs")
        self.assertNotIn("rhythm:phrase-echo", _rules(res, "WARN"))

    def test_backticked_code_spans_do_not_false_warn(self) -> None:
        text = (
            "Run `cache flush` before restarting workers. "
            "Check `cache flush` output after boot."
        )
        res = slop_lint.lint_text(text, surface="docs")
        self.assertNotIn("rhythm:phrase-echo", _rules(res, "WARN"))

    def test_dotted_filenames_do_not_false_warn(self) -> None:
        text = (
            "We moved the patterns into rules.yaml and reloaded rules.yaml in CI. "
            "Held-out samples live in human.jsonl and we diffed human.jsonl after the change."
        )
        res = slop_lint.lint_text(text, surface="docs")
        self.assertNotIn("rhythm:phrase-echo", _rules(res, "WARN"))

    def test_real_prose_echo_still_warns(self) -> None:
        text = (
            "The worker hit a memory leak on Tuesday. "
            "We traced another memory leak on Wednesday."
        )
        res = slop_lint.lint_text(text, surface="docs")
        self.assertIn("rhythm:phrase-echo", _rules(res, "WARN"))


class TestUnslopDocDrift(unittest.TestCase):
    """Drift check: core unslop/SKILL.md and pattern-catalog.md buzzwords stay synced with slop_lint.py."""

    CORE_BLOCK_BUZZWORDS = (
        "delve",
        "crucial",
        "leverage",
        "robust",
        "comprehensive",
        "foster",
        "tapestry",
        "testament",
        "pivotal",
        "showcase",
        "additionally",
        "furthermore",
        "moreover",
        "ultimately",
        "notably",
        "utilize",
        "facilitate",
    )

    def test_core_unslop_buzzwords_present_in_docs_and_linter(self) -> None:
        unslop_doc = (ROOT / "skills/unslop/SKILL.md").read_text(encoding="utf-8").lower()
        catalog_doc = (
            ROOT / "skills/unslop/references/pattern-catalog.md"
        ).read_text(encoding="utf-8").lower()
        combined_docs = unslop_doc + "\n" + catalog_doc

        for word in self.CORE_BLOCK_BUZZWORDS:
            with self.subTest(word=word):
                self.assertIn(word, unslop_doc, f"{word!r} missing from unslop/SKILL.md")
                res = slop_lint.lint_text(f"We {word} today.", surface="docs")
                self.assertIn(
                    "banned-buzzword",
                    _rules(res, "BLOCK"),
                    f"{word!r} not enforced as BLOCK in slop_lint.py",
                )

        # Inflected underscore forms and WARN-level landscape/wedge.
        self.assertIn("underscore", combined_docs)
        self.assertIn(
            "banned-buzzword",
            _rules(slop_lint.lint_text("This underscores the issue.", surface="docs"), "BLOCK"),
        )
        self.assertIn("landscape", combined_docs)
        self.assertIn(
            "warn-buzzword",
            _rules(slop_lint.lint_text("The cloud landscape shifts.", surface="docs"), "WARN"),
        )
        self.assertIn("wedge", combined_docs)
        self.assertIn(
            "warn-buzzword",
            _rules(slop_lint.lint_text("Use a market wedge here.", surface="docs"), "WARN"),
        )


if __name__ == "__main__":
    unittest.main()
