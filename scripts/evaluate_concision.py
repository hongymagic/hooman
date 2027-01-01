#!/usr/bin/env python3
"""Emit writing requests or score saved answers against a fixed concision rubric."""

import argparse
import json
import re
from pathlib import Path

from eval_answers import read_answers

CASES = Path(__file__).with_name("concision-cases.json")
WORD = re.compile(r"\b\w+(?:[.'’:\-]\w+)*\b")
FILLER = re.compile(
    r"\b(?:just (?:wanted to|reaching out|circling back)|"
    r"(?:a )?quick (?:heads[ -]up|message to let you know)|"
    r"(?:it is|it's) (?:worth noting|important to (?:note|bear in mind))|"
    r"in order to|for the purposes of|due to the fact that|"
    r"as a reminder|the reason for doing this|this commit (?:changes|updates)|"
    r"(?:implement a change|make the necessary changes) to)\b",
    re.I,
)


def score_case(case: dict, answer: str) -> dict:
    copy = answer.replace("’", "'")
    missing = [
        name
        for name, pattern in case.get("facts", {}).items()
        if not re.search(pattern, copy, re.I | re.S)
    ]
    words = len(WORD.findall(copy))
    return {
        "id": case["id"],
        "missing": missing,
        "filler": [match[0] for match in FILLER.finditer(copy)],
        "words": words,
        "budget": case["budget"],
        "unchanged": answer == case["source"] if case.get("keep") else None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prompts = commands.add_parser("prompts", help="print the batch requests as JSON")
    score = commands.add_parser(
        "score", help="check facts, filler, word budgets and clean controls"
    )
    for command in (prompts, score):
        command.add_argument("split", choices=("dev", "test"))
    score.add_argument(
        "answers",
        help="UTF-8 JSON object mapping each request ID to copy, or - for stdin",
    )
    score.add_argument(
        "--json", action="store_true", help="print machine-readable scores and findings"
    )
    args = parser.parse_args()
    cases = [
        case
        for case in json.loads(CASES.read_text(encoding="utf-8"))
        if case["split"] == args.split
    ]
    ids = {case["id"] for case in cases}
    if not cases or len(ids) != len(cases):
        parser.error(f"split {args.split} contains missing or duplicate cases")
    if args.command == "prompts":
        print(
            json.dumps(
                [
                    {key: case[key] for key in ("id", "request", "source")}
                    for case in cases
                ],
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0

    try:
        answers = read_answers(args.answers, ids)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    results = [score_case(case, answers[case["id"]]) for case in cases]
    edits = [item for item in results if item["unchanged"] is None]
    controls = [item for item in results if item["unchanged"] is not None]
    checks = {
        "facts": [not item["missing"] for item in edits],
        "no_filler": [not item["filler"] for item in results],
        "within_budget": [item["words"] <= item["budget"] for item in results],
        "clean_unchanged": [item["unchanged"] for item in controls],
        "cases_passed": [
            not item["missing"]
            and not item["filler"]
            and item["words"] <= item["budget"]
            and item["unchanged"] is not False
            for item in results
        ],
    }
    scores = {name: [sum(passed), len(passed)] for name, passed in checks.items()}
    words = sum(item["words"] for item in results)
    if args.json:
        print(
            json.dumps(
                {
                    "split": args.split,
                    "scores": scores,
                    "words": words,
                    "cases": results,
                },
                indent=2,
            )
        )
    else:
        for name, (passed, total) in scores.items():
            print(f"{name}: {passed}/{total}")
        print(f"words: {words}")
        for item, passed in zip(results, checks["cases_passed"], strict=True):
            if not passed:
                print(f"FAIL {item['id']}: {json.dumps(item, ensure_ascii=False)}")
    return int(not all(checks["cases_passed"]))


if __name__ == "__main__":
    raise SystemExit(main())
