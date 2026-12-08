"""scripts/trigger_test.py scoring: wrong triggers count even for skills without positive cases."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import trigger_test  # noqa: E402

TRIGGERS = {"alpha": ["alpha thing"], "beta": ["beta thing"]}


class EvaluateCasesTest(unittest.TestCase):
    def test_clean_cases_pass(self):
        ok, _ = trigger_test.evaluate_cases([{"prompt": "do the alpha thing", "expect": ["alpha"]}], TRIGGERS)
        self.assertTrue(ok)

    def test_skill_without_positive_case_fails_when_it_fires_wrongly(self):
        cases = [{"prompt": "do the alpha thing", "expect": ["alpha"]},
                 {"prompt": "a negative about the beta thing", "expect": []}]
        ok, lines = trigger_test.evaluate_cases(cases, TRIGGERS)
        self.assertFalse(ok)
        self.assertTrue(any(line.startswith("beta:") for line in lines))

    def test_tested_skill_below_threshold_still_fails(self):
        ok, _ = trigger_test.evaluate_cases([{"prompt": "nothing relevant", "expect": ["alpha"]}], TRIGGERS)
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
