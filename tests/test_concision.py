import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from evaluate_concision import score_case  # noqa: E402


class ConcisionTests(unittest.TestCase):
    def test_facts_filler_and_length_are_independent(self):
        case = {
            "id": "example",
            "source": "It is worth noting that the lock may fail.",
            "facts": {"uncertainty": r"\bmay\b|\bcould\b", "lock": "lock"},
            "budget": 4,
        }
        clean = score_case(case, "Lock could fail.")
        self.assertEqual(clean["missing"], [])
        self.assertFalse(clean["filler"])
        self.assertEqual(clean["words"], 3)
        self.assertIsNone(clean["unchanged"])
        terse = score_case(case, "Lock failed.")
        self.assertEqual(terse["missing"], ["uncertainty"])
        filler = score_case(case, case["source"])
        self.assertFalse(filler["missing"])
        self.assertTrue(filler["filler"])
        self.assertGreater(filler["words"], case["budget"])

    def test_clean_controls_preserve_punctuation(self):
        case = {"id": "clean", "source": "Meet at 6:20.", "keep": True, "budget": 3}
        self.assertTrue(score_case(case, case["source"])["unchanged"])
        self.assertFalse(score_case(case, "Meet at 6:20")["unchanged"])
        self.assertEqual(score_case(case, case["source"])["words"], 3)

    def test_cli_hides_the_answer_key_and_checks_coverage(self):
        script = str(SCRIPTS / "evaluate_concision.py")
        splits = []
        for split in ("dev", "test"):
            prompts = subprocess.run(
                [sys.executable, script, "prompts", split],
                capture_output=True,
                text=True,
                check=True,
            )
            requests = json.loads(prompts.stdout)
            self.assertTrue(requests)
            self.assertTrue(
                all(set(item) == {"id", "source", "request"} for item in requests)
            )
            splits.append({item["id"] for item in requests})
        self.assertTrue(splits[0].isdisjoint(splits[1]))
        for answers in ("{}", '{"d1":"foo","d1":"bar"}'):
            run = subprocess.run(
                [sys.executable, script, "score", "dev", "-"],
                input=answers,
                capture_output=True,
                text=True,
            )
            self.assertEqual(run.returncode, 2)


if __name__ == "__main__":
    unittest.main()
