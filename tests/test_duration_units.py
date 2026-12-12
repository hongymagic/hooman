import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "human-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from compare import compare  # noqa: E402


class DurationTests(unittest.TestCase):
    def test_changed_units_include_the_original_phrases(self):
        for source, revision in (
            ("5 days", "5 weeks"),
            ("five business days", "5 calendar days"),
            ("one working day", "one day"),
            ("a 21-day wait", "a 21-month wait"),
            ("60 s", "1 min"),
            ("30 m", "30 minutes"),
        ):
            with self.subTest(source=source, revision=revision):
                result = compare(source, revision)
                self.assertFalse(result["passed"])
                change = next(
                    d for d in result["differences"] if d["kind"] == "numbers"
                )
                self.assertIn(change["dropped"][0], source)
                self.assertIn(change["added"][0], revision)
        change = compare("Allow 5 days.", "Allow 5 weeks.")["differences"][0]
        self.assertEqual(change["dropped"], ["5 days"])
        self.assertEqual(change["added"], ["5 weeks"])

    def test_equivalent_duration_spellings(self):
        for source, revision in (
            ("5 seconds", "5 s"),
            ("five seconds", "5s"),
            ("1,500 milliseconds", "1500ms"),
            ("02 minutes", "two mins"),
            ("1.5 hours", "1.5 h"),
            ("one day", "1 day"),
            ("one working day", "1 working day"),
            ("a five-business-day wait", "a 5-working-day wait"),
            ("twenty-one weeks", "21 wks"),
            ("5 years", "5 yrs"),
            ("5 business\ndays", "five business days"),
            ("5\tdays", "5 days"),
            ("5\u202fseconds", "5 s"),
            ("5\u00a0business\u202fdays", "5 working days"),
        ):
            with self.subTest(source=source, revision=revision):
                self.assertTrue(compare(source, revision)["passed"])

    def test_numbers_away_from_durations_still_compare_independently(self):
        for source, revision in (
            ("Select days for report 5.", "Select weeks for report 5."),
            ("Start on May 5.", "Start on 5 May."),
            ("We spent $5 days ago.", "We spent $5 earlier."),
            ("One of our working days.", "A working day of ours."),
            ("Get one second opinion.", "Get a second opinion."),
            ("They won two second-place medals.", "They won two silver medals."),
            ("The 5th day was cold.", "It was cold on day 5."),
            ("Allow 5.\n\nDays pass.", "Allow 5.\n\nWeeks pass."),
            ("We counted 5 secondſ.", "We counted 5 notes."),
        ):
            with self.subTest(source=source, revision=revision):
                self.assertTrue(compare(source, revision)["passed"])

    def test_markdown_emphasis_preserves_the_formatted_duration(self):
        for marked in ("**5** days", "5 **days**", "_5 days_", "_5_ **days**"):
            with self.subTest(marked=marked):
                self.assertTrue(
                    compare(marked, "5 days", "markdown", "markdown")["passed"]
                )
                self.assertFalse(
                    compare(marked, "5 weeks", "markdown", "markdown")["passed"]
                )
        for unrelated in ("**5**\n\ndays", "**5**\n\n- days", "report_5_days"):
            with self.subTest(unrelated=unrelated):
                self.assertFalse(
                    compare(unrelated, "5 days", "markdown", "markdown")["passed"]
                )

    def test_brief_and_repeated_mentions(self):
        source = "Keep logs for five business days. Repeat after one hour."
        self.assertTrue(
            compare(source, "Keep logs for 5 working days.", brief=True)["passed"]
        )
        result = compare(source, "Keep logs for five days.", brief=True)
        change = next(d for d in result["differences"] if d["kind"] == "numbers")
        self.assertEqual(change["dropped"], [])
        self.assertEqual(change["added"], ["five days"])
        result = compare("Wait 5 days. Wait five days.", "Wait 5 days.")
        self.assertTrue(result["passed"])
        mentions = next(d for d in result["differences"] if d["kind"] == "mentions")
        self.assertEqual(mentions["note"], "5 days 2 to 1")

    def test_duration_from_a_code_span_in_the_brief(self):
        source = "Retention is `5\u202fbusiness days`. Retry after `1\tminute`."
        draft = "Retry after one min. Retention is five working days."
        self.assertTrue(
            compare(source, draft, "markdown", "text", brief=True)["passed"]
        )
        changed = draft.replace("working", "calendar")
        result = compare(source, changed, "markdown", "text", brief=True)
        change = next(d for d in result["differences"] if d["kind"] == "numbers")
        self.assertEqual(change["added"], ["five calendar days"])

    def test_article_supports_an_explicit_single_with_the_same_unit(self):
        for explicit, article in (
            ("Wait one hour.", "Wait an hour."),
            ("Allow 1 business day.", "Allow a working day."),
            ("Wait at least one minute.", "Wait at least a minute."),
        ):
            for source, draft in ((explicit, article), (article, explicit)):
                for brief in (False, True):
                    with self.subTest(source=source, draft=draft, brief=brief):
                        differences = compare(source, draft, brief=brief)["differences"]
                        self.assertFalse(
                            {d["kind"] for d in differences}
                            & {"numbers", "mentions", "bounds"}
                        )
        repeat = compare("Wait one hour. Wait an hour.", "Wait 1 hour.")
        mentions = next(d for d in repeat["differences"] if d["kind"] == "mentions")
        self.assertEqual(mentions["note"], "one hour 2 to 1")

    def test_article_does_not_supply_a_different_unit(self):
        self.assertFalse(compare("Allow one hour.", "Allow a week.")["passed"])
        self.assertFalse(
            compare("Allow a week.", "Allow 1 hour.", brief=True)["passed"]
        )
        self.assertTrue(compare("Run once a day.", "Run daily.")["passed"])
        self.assertTrue(compare("Run daily.", "Run once a day.")["passed"])
        self.assertTrue(
            compare("Get a second opinion.", "Consult a colleague.")["passed"]
        )


if __name__ == "__main__":
    unittest.main()
