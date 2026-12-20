import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RoutingCasesTests(unittest.TestCase):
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
