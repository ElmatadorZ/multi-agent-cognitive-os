"""Regression tests for v2.1. Each one failed on v2.0.

Run from the repository root:  python -m unittest discover -s tests -v
"""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from agents.base import _parse_contribution  # noqa: E402
from orchestrator.council import Council      # noqa: E402

ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}


def frontmatter():
    text = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read().replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


class TestSkillInstallable(unittest.TestCase):
    def test_frontmatter_present(self):
        self.assertIsNotNone(frontmatter(), "SKILL.md must start with a --- frontmatter block")

    def test_frontmatter_parses_and_uses_allowed_keys(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed (CI installs it)")
        data = yaml.safe_load(frontmatter())
        self.assertIsInstance(data, dict)
        self.assertEqual(set(data) - ALLOWED_KEYS, set(),
                         "Claude's skill loader rejects any other top-level key")
        self.assertRegex(data["name"], r"^[a-z0-9-]{1,64}$")
        self.assertLessEqual(len(data["description"]), 1024)

    def test_no_compiled_python_committed(self):
        # .pyc files outside __pycache__ were committed in v2.0 (built by Python 3.14)
        for dirpath, dirnames, files in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "dist")]
            self.assertFalse([f for f in files if f.endswith(".pyc")], dirpath)


class TestCouncilVerdicts(unittest.TestCase):
    def test_empty_answer_is_never_accepted(self):
        v = Council().deliberate("Should we hire 3 engineers?", draft_answer="")
        self.assertNotEqual(v["verdict"], "ACCEPT")

    def test_revise_votes_count_against_consensus(self):
        # model mode: five lenses say revise, Verifier/Skeptic pass the gate
        llm = lambda prompt: "STANCE: revise\nRATIONALE: needs work\nCONFIDENCE: 0.8"  # noqa: E731
        v = Council(llm=llm).deliberate("Plan the budget", draft_answer="Total: 1,000+2,000 = 3,000")
        self.assertEqual(v["mode"], "model")
        self.assertLess(v["consensus"], 0.6)
        self.assertNotEqual(v["verdict"], "ACCEPT")

    def test_offline_judgment_lenses_do_not_vote(self):
        v = Council().deliberate("Plan", draft_answer="Total: 1,000+2,000 = 3,000")
        self.assertEqual(v["mode"], "offline")
        self.assertIsNone(v["consensus"])
        roles = {c["agent"]: c["role"] for c in v["contributions"]}
        self.assertEqual(roles["Verifier"], "vote")
        self.assertEqual(roles["Architect"], "advisory")

    def test_wrong_arithmetic_is_rejected(self):
        v = Council().deliberate("Plan", draft_answer="1,000+2,000+3,000 = 7,000")
        self.assertEqual(v["verdict"], "REJECT")


class TestStanceParsing(unittest.TestCase):
    def test_unsupported_is_not_support(self):
        c = _parse_contribution("Analyst", "STANCE: oppose\nRATIONALE: the claim is unsupported\nCONFIDENCE: 0.8")
        self.assertEqual(c.stance, "oppose")

    def test_negated_support_is_not_support(self):
        c = _parse_contribution("Analyst", "I do not support this. CONFIDENCE 0.7")
        self.assertNotEqual(c.stance, "support")


if __name__ == "__main__":
    unittest.main()
