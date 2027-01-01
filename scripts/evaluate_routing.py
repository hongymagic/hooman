#!/usr/bin/env python3
"""Emit blind skill-selection cases or score a saved first-choice answer per case."""

import argparse
import json
from pathlib import Path

from eval_answers import read_batch

ROOT = Path(__file__).resolve().parent.parent
CASES = Path(__file__).with_name("routing-cases.json")


def description(skill: Path) -> str:
    header = skill.read_text(encoding="utf-8").split("---\n", 2)[1]
    for line in header.splitlines():
        if line.startswith("description: "):
            return line.removeprefix("description: ").strip().strip('"')
    raise ValueError(f"Missing skill description in {skill}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prompts = commands.add_parser("prompts", help="Print only the skill catalogue and requests")
    prompts.add_argument(
        "--names-only", action="store_true", help="List names and paths without descriptions"
    )
    commands.add_parser("score", help="Score a JSON object by case ID").add_argument("answers")
    args = parser.parse_args()
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    ids = {case["id"] for case in cases}
    if not ids or len(ids) != len(cases):
        parser.error("empty batch or duplicate case IDs")
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if args.command == "prompts":
        print("Choose the first skill for each request using only the catalogue below.")
        print("Use null where no specialist or suite workflow is needed.")
        print("Return a JSON object mapping each case ID to one skill name or null.")
        print("For a skill, return only the short name after the hooman: prefix.")
        for skill in skills:
            entry = f"hooman:{skill.parent.name} ({skill.relative_to(ROOT).as_posix()})"
            print(entry if args.names_only else f"{entry} {description(skill)}")
        for case in cases:
            print(f"{case['id']}. {case['request']}")
        return 0

    try:
        answers = read_batch(args.answers, ids)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    names = {skill.parent.name for skill in skills}
    if any(
        value is not None and (not isinstance(value, str) or value not in names)
        for value in answers.values()
    ):
        parser.error("each selection must be a skill name from the catalogue or null")
    missed = []
    for case in cases:
        actual = answers[case["id"]]
        if actual != case["first"]:
            missed.append(case["id"])
            print(f"{case['id']}: expected {case['first']!r}, received {actual!r}")
    print(f"First skill: {len(cases) - len(missed)}/{len(cases)}")
    return int(bool(missed))


if __name__ == "__main__":
    raise SystemExit(main())
