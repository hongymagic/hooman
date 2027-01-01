#!/usr/bin/env python3
"""Emit blind requests, prepare a review or score an independently reviewed batch."""

import argparse
import hashlib
import json
from pathlib import Path

from eval_answers import read_answers

CASES = Path(__file__).with_name("behaviour-cases.json")


def main() -> int:
    batches = json.loads(CASES.read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prompts = commands.add_parser("prompts", help="print only request IDs and briefs")
    review = commands.add_parser("review", help="prepare the open answers for review")
    score = commands.add_parser("score", help="check exact answers and review verdicts")
    for command in (prompts, review, score):
        command.add_argument("skill", choices=batches)
    for command in (review, score):
        command.add_argument("answers", help="JSON object mapping all IDs to answers")
    score.add_argument(
        "verdicts",
        help="JSON object with the batch ID and pass or fail for each open answer",
    )
    args = parser.parse_args()

    batch = batches[args.skill]
    cases = {case["id"]: case for case in batch}
    if not cases or len(cases) != len(batch):
        parser.error("empty batch or duplicate case IDs")
    if args.command == "prompts":
        requests = {key: case["request"] for key, case in cases.items()}
        print(json.dumps(requests, ensure_ascii=False, indent=2))
        return 0

    try:
        answers = read_answers(args.answers, set(cases))
    except (OSError, ValueError) as error:
        parser.error(str(error))

    packet = {
        key: {
            "request": case["request"],
            "answer": answers[key],
            "criteria": case["review"],
        }
        for key, case in cases.items()
        if "review" in case
    }
    # A verdict is reusable only while the reviewed answers and criteria match.
    batch_id = hashlib.sha256(json.dumps(packet, sort_keys=True).encode()).hexdigest()
    if args.command == "review":
        print(
            json.dumps(
                {"batch": batch_id, "cases": packet}, ensure_ascii=False, indent=2
            )
        )
        return 0

    try:
        verdicts = read_answers(args.verdicts, set(packet) | {"batch"})
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if verdicts.pop("batch") != batch_id:
        parser.error("verdicts belong to a different review batch")
    if not set(verdicts.values()) <= {"pass", "fail"}:
        parser.error("each verdict must be pass or fail")

    failed = 0
    for key, case in cases.items():
        if key in packet:
            passed = verdicts[key] == "pass"
        else:
            passed = answers[key] == case["exact"]
        if not passed:
            print(f"FAIL {key}: {answers[key]!r}")
            failed += 1
    print(f"{args.skill}: {len(cases) - failed}/{len(cases)} ({len(packet)} reviewed)")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
