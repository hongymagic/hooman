import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RoutingCasesTests(unittest.TestCase):
    def test_score_separates_misses_from_invalid_submissions(self):
        cases = json.loads((ROOT / "scripts/routing-cases.json").read_text("utf-8"))
        answers = {case["id"]: case["first"] for case in cases}
        key = next(key for key, skill in answers.items() if skill)
        correct = json.dumps(answers)
        for raw, expected in (
            (correct, 0),
            (json.dumps({**answers, key: None}), 1),
            ('{"' + key + '":null,' + correct[1:], 2),
            (json.dumps({**answers, key: []}), 2),
            (json.dumps({**answers, key: "unknown"}), 2),
            ("{}", 2),
            ("{", 2),
        ):
            with self.subTest(raw=raw[:40]):
                run = subprocess.run(
                    [sys.executable, "scripts/evaluate_routing.py", "score", "-"],
                    cwd=ROOT,
                    input=raw,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(run.returncode, expected, run.stdout + run.stderr)

    def test_blind_cases_cover_catalogue_and_exclude_expected_answers(self):
        cases = json.loads((ROOT / "scripts/routing-cases.json").read_text("utf-8"))
        skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual({case["first"] for case in cases}, {p.parent.name for p in skills} | {None})
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        for flags in ([], ["--names-only"]):
            with self.subTest(flags=flags):
                result = subprocess.run(
                    [sys.executable, "scripts/evaluate_routing.py", "prompts", *flags],
                    cwd=ROOT,
                    capture_output=True,
                    encoding="utf-8",
                    check=True,
                )
                catalogue, *prompts = result.stdout.rstrip("\n").rsplit("\n", len(cases))
                entries = [line for line in catalogue.splitlines() if line.startswith("hooman:")]
                for skill, entry in zip(skills, entries, strict=True):
                    name = skill.parent.name
                    prefix = f"hooman:{name} (skills/{name}/SKILL.md)"
                    if flags:
                        self.assertEqual(entry, prefix)
                    else:
                        self.assertTrue(entry.startswith(prefix + " "))
                        self.assertTrue(entry.removeprefix(prefix).strip())
                self.assertEqual(
                    prompts, [f"{case['id']}. {case['request']}" for case in cases]
                )
