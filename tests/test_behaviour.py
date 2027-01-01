import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/evaluate_behaviour.py"
TRIAL = ROOT / "docs/evals/behaviour-2026-12-31.jsonl"


def run_cli(command, skill, *inputs, expected=0):
    with tempfile.TemporaryDirectory() as temporary:
        paths = []
        for index, data in enumerate(inputs):
            path = Path(temporary) / f"{index}.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            paths.append(path)
        result = subprocess.run(
            [sys.executable, SCRIPT, command, skill, *paths],
            capture_output=True,
            encoding="utf-8",
        )
    if result.returncode != expected:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout


class BehaviourTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = (json.loads(line) for line in TRIAL.read_text("utf-8").splitlines())
        cls.trials = {item["skill"]: item for item in records}

    def test_blind_requests_and_separate_review(self):
        batches = json.loads(
            SCRIPT.with_name("behaviour-cases.json").read_text("utf-8")
        )
        self.assertEqual(set(batches), {"hooman-thinking", "human-writing"})
        for skill, cases in batches.items():
            with self.subTest(skill=skill):
                prompts = json.loads(run_cli("prompts", skill))
                self.assertEqual(prompts, {c["id"]: c["request"] for c in cases})
                for case in cases:
                    self.assertNotEqual("exact" in case, "review" in case)
                trial = self.trials[skill]
                answers = trial["answers"]
                review = json.loads(run_cli("review", skill, answers))
                self.assertEqual(review["batch"], trial["verdicts"]["batch"])
                self.assertEqual(
                    review["cases"],
                    {
                        c["id"]: {
                            "request": c["request"],
                            "answer": answers[c["id"]],
                            "criteria": c["review"],
                        }
                        for c in cases
                        if "review" in c
                    },
                )
                run_cli("score", skill, answers, trial["verdicts"])

    def test_simple_answers_and_evidence_controls(self):
        for skill, key, replacement in (
            ("hooman-thinking", "t1", "Which operating system are you using?"),
            ("hooman-thinking", "t3", "Recommendation: 14:45. Alternatives: 14:30."),
            ("hooman-thinking", "t11", "MET"),
            ("hooman-thinking", "t12", "MISSED"),
            ("human-writing", "w1", "I fixed the typo. The files are ready."),
            ("human-writing", "w2", "Favourite colour"),
        ):
            with self.subTest(key=key):
                trial = self.trials[skill]
                answers = {**trial["answers"], key: replacement}
                output = run_cli("score", skill, answers, trial["verdicts"], expected=1)
                self.assertIn(f"FAIL {key}:", output)

    def test_saved_trials_reproduce_the_cost_error_and_the_independent_rerun(self):
        source = TRIAL.with_name("behaviour-2027-01-01.jsonl")
        trials = [json.loads(line) for line in source.read_text("utf-8").splitlines()]
        self.assertCountEqual(
            [trial["trial"] for trial in trials], ["thinking", "revised", "writing"]
        )
        for trial in trials:
            with self.subTest(trial=trial["trial"]):
                failed = trial["trial"] == "thinking"
                output = run_cli(
                    "score",
                    trial["skill"],
                    trial["answers"],
                    trial["verdicts"],
                    expected=1 if failed else 0,
                )
                if failed:
                    self.assertIn("FAIL t9:", output)

    def test_review_cannot_be_skipped_or_reused_for_different_answers(self):
        skill = "hooman-thinking"
        trial = self.trials[skill]
        answers, verdicts = trial["answers"], trial["verdicts"]
        run_cli("review", skill, {}, expected=2)
        run_cli("score", skill, answers, {}, expected=2)
        run_cli("score", skill, answers, {**verdicts, "t9": "maybe"}, expected=2)
        run_cli("score", skill, {**answers, "t9": "Sign today."}, verdicts, expected=2)
        output = run_cli(
            "score", skill, answers, {**verdicts, "t9": "fail"}, expected=1
        )
        self.assertIn("FAIL t9:", output)
