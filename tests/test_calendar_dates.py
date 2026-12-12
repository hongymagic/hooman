import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "human-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from compare import compare  # noqa: E402


class CalendarDateTests(unittest.TestCase):
    def test_exchanged_month_and_day(self):
        source = "Renew on 2026-03-04."
        revised = "Renew on 2026-04-03."
        for brief in (False, True):
            with self.subTest(brief=brief):
                with tempfile.TemporaryDirectory() as temporary:
                    original = Path(temporary) / "original.md"
                    original.write_text(source, encoding="utf-8")
                    command = [
                        sys.executable,
                        str(SCRIPTS / "compare.py"),
                        str(original),
                        "-",
                        "--json",
                        "--strict",
                    ]
                    if brief:
                        command.append("--brief")
                    run = subprocess.run(
                        command,
                        input=revised,
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                self.assertEqual(run.returncode, 1, run.stdout)
                differences = json.loads(run.stdout)["differences"]
                self.assertEqual(len(differences), 1)
                self.assertEqual(differences[0]["kind"], "dates")
                self.assertEqual(differences[0]["severity"], "error")
                self.assertEqual(
                    differences[0]["dropped"], [] if brief else ["2026-03-04"]
                )
                self.assertEqual(differences[0]["added"], ["2026-04-03"])

    def test_same_day_and_markdown_emphasis(self):
        source = "Renew on 2024-02-29."
        for spelling in ("2024-02-29", "2024-2-29", "**2024-02-29**", "_2024-02-29_"):
            with self.subTest(spelling=spelling):
                result = compare(
                    source, f"Renew on {spelling}.", "markdown", "markdown"
                )
                self.assertEqual(result["differences"], [])

    def test_date_part_of_timestamp(self):
        source = "Backup at 2026-03-04T18:30:00Z."
        result = compare(source, source.replace("03-04", "04-03"))
        dates = next(item for item in result["differences"] if item["kind"] == "dates")
        self.assertEqual(dates["dropped"], ["2026-03-04"])
        self.assertEqual(dates["added"], ["2026-04-03"])

    def test_en_dash_between_dates_or_before_prose(self):
        for source in (
            "Phase A: 2026-03-04–2026-05-07.",
            "Phase A: 2026-05-07–2026-03-04.",
            "Renew on 2026-03-04–well before expiry.",
        ):
            with self.subTest(source=source):
                result = compare(source, source.replace("03-04", "04-03"))
                changes = [
                    item for item in result["differences"] if item["kind"] == "dates"
                ]
                self.assertEqual(len(changes), 1)
                self.assertEqual(changes[0]["dropped"], ["2026-03-04"])
                self.assertEqual(changes[0]["added"], ["2026-04-03"])

    def test_excludes_invalid_dates_identifiers_and_paths(self):
        for text in (
            "2023-02-29",
            "0000-03-04",
            "2026-13-01",
            "v2026-03-04",
            "tag-2026-03-04",
            "id_2026-03-04",
            "2026-03-04-rc",
            "2026-03-04.csv",
            "releases/2026-03-04",
            "2026-03-04/report",
            r"C:\archive\2026-03-04",
            r"2026-03-04\notes.txt",
            r"C:\archive\2026-03-04\notes.txt",
            "2026-03-04TBD",
        ):
            with self.subTest(text=text):
                result = compare("", f"Use {text}.", brief=True)
                self.assertNotIn(
                    "dates", [item["kind"] for item in result["differences"]]
                )
