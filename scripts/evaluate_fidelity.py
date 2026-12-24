#!/usr/bin/env python3
"""Check faithful rewrites and planted changes through the comparison CLI."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
CHECKS = ("unchanged", "faithful rewrite", "bare change", "change in rewrite")


def check_candidate(
    command: list[str],
    candidate: str,
    expected: tuple[str, str] | None,
    unchanged: bool,
) -> str | None:
    run = subprocess.run(
        command, input=candidate, capture_output=True, encoding="utf-8"
    )
    if run.returncode not in (0, 1):
        return (
            f"CLI exited {run.returncode}: {run.stderr.strip() or run.stdout.strip()}"
        )
    try:
        report = json.loads(run.stdout)
        findings = {(item["kind"], item["severity"]) for item in report["differences"]}
    except (KeyError, TypeError, ValueError) as error:
        return f"invalid comparison report: {error}"

    if unchanged and findings:
        return f"identical texts produced findings: {sorted(findings)}"
    errors = {item for item in findings if item[1] == "error"}
    expected_errors = {expected} if expected and expected[1] == "error" else set()
    if errors != expected_errors or run.returncode != int(bool(expected_errors)):
        return f"expected errors {sorted(expected_errors)}, got {sorted(errors)} (exit {run.returncode})"
    if expected and expected not in findings:
        return f"missing {expected}, got {sorted(findings)}"
    if expected is None:
        for kind in ("bounds", "rates", "button-captions", "aria-labels"):
            if (kind, "review") in findings:
                return f"faithful rewrite flagged for {kind} review"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compare-script",
        type=Path,
        default=SCRIPTS.parent / "skills" / "human-writing" / "scripts" / "compare.py",
        help="comparison CLI to evaluate (defaults to this checkout)",
    )
    args = parser.parse_args()
    if not args.compare_script.is_file():
        parser.error(f"comparison script not found: {args.compare_script}")
    cases = json.loads((SCRIPTS / "fidelity-cases.json").read_text(encoding="utf-8"))
    if not cases:
        parser.error("the fidelity suite contains no cases")
    passed = dict.fromkeys(CHECKS, 0)
    with tempfile.TemporaryDirectory() as temporary:
        original = Path(temporary) / "source.md"
        for case in cases:
            source = case["source"].format(fact=case["fact"])
            faithful = case["revision"].format(fact=case.get("alias", case["fact"]))
            original.write_text(source, encoding="utf-8")
            command = [
                sys.executable,
                str(args.compare_script),
                str(original),
                "-",
                "--format",
                "markdown",
                "--json",
            ]
            if case.get("brief"):
                command.append("--brief")
            kind, severity = case["expect"]
            candidates = (
                (source, None),
                (faithful, None),
                (case["source"].format(fact=case["altered"]), (kind, severity)),
                (case["revision"].format(fact=case["altered"]), (kind, severity)),
            )
            for label, (candidate, expected) in zip(CHECKS, candidates, strict=True):
                failure = check_candidate(
                    command, candidate, expected, label == "unchanged"
                )
                if failure:
                    print(f"FAIL {case['id']} ({label}): {failure}")
                else:
                    passed[label] += 1
    for label in CHECKS:
        print(f"{label}: {passed[label]}/{len(cases)}")
    return int(any(count != len(cases) for count in passed.values()))


if __name__ == "__main__":
    raise SystemExit(main())
