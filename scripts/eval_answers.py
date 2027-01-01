"""Read complete answer batches without silently accepting duplicate IDs."""

import json
import sys
from pathlib import Path


def read_batch(path: str, ids: set[str]) -> dict:
    def unique_answers(pairs: list[tuple]) -> dict:
        values = dict(pairs)
        if len(values) != len(pairs):
            raise ValueError("duplicate keys in answers")
        return values

    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    answers = json.loads(raw, object_pairs_hook=unique_answers)
    if not isinstance(answers, dict) or answers.keys() != ids:
        raise ValueError(
            "answer keys must match all and only the request IDs in the batch"
        )
    return answers


def read_answers(path: str, ids: set[str]) -> dict[str, str]:
    answers = read_batch(path, ids)
    if any(
        not isinstance(answer, str) or not answer.strip() for answer in answers.values()
    ):
        raise ValueError("each answer must be a non-empty string")
    return answers
