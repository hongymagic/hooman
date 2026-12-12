import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RoutingCasesTests(unittest.TestCase):
    def test_blind_cases_cover_catalogue_and_exclude_expected_answers(self):
        cases = json.loads((ROOT / "scripts/routing-cases.json").read_text("utf-8"))
        skills = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
        self.assertEqual({case["first"] for case in cases}, skills | {None})
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        result = subprocess.run(
            [sys.executable, "scripts/evaluate_routing.py", "prompts"],
            cwd=ROOT,
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
        catalogue, *prompts = result.stdout.rstrip("\n").rsplit("\n", len(cases))
        for name in skills:
            self.assertIn(f"\n{name}: ", catalogue)
        self.assertEqual(
            prompts, [f"{case['id']}. {case['request']}" for case in cases]
        )
