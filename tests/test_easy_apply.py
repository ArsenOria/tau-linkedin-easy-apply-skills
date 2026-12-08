"""CLI and regression tests for the two local Easy Apply workflows."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "skills" / "easy-apply-answer-bank" / "scripts" / "answer_bank.py"
READY = ROOT / "skills" / "easy-apply-readiness" / "scripts" / "check_readiness.py"
EXAMPLES = ROOT / "examples"


def run(script, profile, request):
    return subprocess.run(
        [sys.executable, "-B", str(script), str(profile), str(request)],
        capture_output=True,
        check=False,
    )


class EasyApplyTests(unittest.TestCase):
    def invoke(self, script, profile, request):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            paths = [folder / "profile.json", folder / "request.json"]
            for path, data in zip(paths, (profile, request)):
                path.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode("utf-8"))
            return run(script, *paths)

    def test_examples_are_exact_and_share_profile(self):
        for script, request, report in [
            (BANK, "screening-questions.json", "screening-answers.md"),
            (READY, "form-checklist.json", "readiness-report.md"),
        ]:
            with self.subTest(script=script.name):
                result = run(script, EXAMPLES / "profile.json", EXAMPLES / request)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, (EXAMPLES / report).read_bytes())

    def test_authorization_and_sponsorship_are_not_inferred(self):
        result = self.invoke(BANK, {"work_authorization": {"US": True}}, {"questions": [
            {"text": "Authorization in US?", "field": "work_authorization", "country": "US", "format": "yes_no"},
            {"text": "Require sponsorship in US?", "field": "sponsorship_required", "country": "US", "format": "yes_no"},
            {"text": "Authorization in CA?", "field": "work_authorization", "country": "CA", "format": "yes_no"},
            {"text": "Authorized without sponsorship?", "format": "yes_no"},
        ]})
        report = result.stdout.decode()
        self.assertIn("| Authorization in US? | Yes |", report)
        self.assertIn("| Require sponsorship in US? | Ask the user |", report)
        self.assertIn("| Authorization in CA? | Ask the user |", report)
        self.assertIn("| Authorized without sponsorship? | Ask the user |", report)

    def test_pay_period_mismatch_and_fractional_years(self):
        result = self.invoke(BANK, {
            "salary_expectation": {"amount": 110000, "currency": "USD", "period": "year"},
            "years_experience": {"SQL": 2.5},
        }, {"questions": [
            {"text": "Pay per month?", "field": "salary_expectation", "currency": "USD", "period": "month", "format": "number"},
            {"text": "Years with SQL?", "field": "years_experience", "key": "SQL", "format": "number"},
        ]})
        report = result.stdout.decode()
        self.assertIn("| Pay per month? | Ask the user | Confirm an amount in USD per month.", report)
        self.assertIn("| Years with SQL? | 2.5 |", report)

    def test_choice_needs_unique_exact_fact(self):
        result = self.invoke(BANK, {"languages": {"French": "Fluent"}}, {"questions": [
            {"text": "French level | pick one", "field": "languages", "key": "French", "format": "choice", "options": ["FLUENT", "Basic"]},
            {"text": "Multiple equivalents?", "field": "languages", "key": "French", "format": "choice", "options": ["FLUENT", "Fluent"]},
            {"text": "Unknown choice scale?", "field": "languages", "key": "French", "format": "choice", "options": ["B2", "C1"]},
        ]})
        report = result.stdout.decode()
        self.assertIn("| French level &#124; pick one | FLUENT |", report)
        self.assertIn("| Multiple equivalents? | Ask the user |", report)
        self.assertIn("| Unknown choice scale? | Ask the user |", report)

    def test_typed_values_do_not_coerce_boolean_or_number(self):
        result = self.invoke(BANK, {"notice_days": True, "willing_to_relocate": {"US": "false"}}, {"questions": [
            {"text": "Notice days?", "field": "notice_days", "format": "number"},
            {"text": "Relocate?", "field": "willing_to_relocate", "country": "US", "format": "yes_no"},
        ]})
        self.assertEqual(result.stdout.count(b"Ask the user"), 2)

    def test_conflicting_wording_stops_a_mapped_answer(self):
        profile = {
            "work_authorization": {"US": True},
            "sponsorship_required": {"US": False},
            "notice_days": 14,
            "years_experience": {"SQL": 4},
            "salary_expectation": {"amount": 110000, "currency": "USD", "period": "year"},
        }
        cases = [
            {"text": "Are you not authorized?", "field": "work_authorization", "country": "US", "format": "yes_no"},
            {"text": "Are you authorized without sponsorship?", "field": "work_authorization", "country": "US", "format": "yes_no"},
            {"text": "Are you authorized to work in the US?", "field": "sponsorship_required", "country": "US", "format": "yes_no"},
            {"text": "Will you require sponsorship in the US?", "field": "work_authorization", "country": "US", "format": "yes_no"},
            {"text": "Notice in weeks?", "field": "notice_days", "format": "number"},
            {"text": "Months with SQL?", "field": "years_experience", "key": "SQL", "format": "number"},
            {"text": "Expected hourly pay?", "field": "salary_expectation", "currency": "USD", "period": "year", "format": "number"},
            {"text": "Expected annual salary in CAD?", "field": "salary_expectation", "currency": "USD", "period": "year", "format": "number"},
            {"text": "Will you now or in the future need sponsorship?", "field": "sponsorship_required", "country": "US", "format": "yes_no"},
        ]
        report = self.invoke(BANK, profile, {"questions": cases}).stdout
        self.assertEqual(report.count(b"Ask the user"), 8)
        self.assertIn(b"| Will you now or in the future need sponsorship? | No |", report)

    def test_zero_with_large_exponent_is_bounded(self):
        questions = {"questions": [{"text": "Notice in days?", "field": "notice_days", "format": "number"}]}
        result = self.invoke(BANK, b'{"notice_days": 0E-100000000}', questions)
        self.assertIn(b"| Notice in days? | 0 |", result.stdout)
        self.assertLess(len(result.stdout), 2000)

    def test_dates_and_links_require_valid_values(self):
        profile = {"start_date": "2027-02-29", "links": {"portfolio": "https://name:password@example.com"}}
        result = self.invoke(BANK, profile, {"questions": [
            {"text": "Start date?", "field": "start_date", "format": "text"},
            {"text": "Portfolio?", "field": "links", "key": "portfolio", "format": "text"},
        ]})
        self.assertEqual(result.stdout.count(b"Ask the user"), 2)
        self.assertNotIn(b"password", result.stdout)

    def test_readiness_uses_form_requirements_and_hides_values(self):
        profile = {"email": "sample@example.com", "phone": "+1 (202) 555-0104", "work_authorization": {"US": False}}
        result = self.invoke(READY, profile, {
            "country": "US", "required_fields": ["work_authorization", "custom | declaration", "phone", "phone"],
        })
        report = result.stdout.decode()
        self.assertIn("| Required | Work authorization | Present |", report)
        self.assertIn("| Required | custom &#124; declaration | Review |", report)
        self.assertEqual(report.count("| Required | Phone | Present |"), 1)
        self.assertNotIn("sample@example.com", report)
        self.assertNotIn("555-0104", report)
        self.assertLess(report.index("| Required | Phone"), report.index("| Optional | Resume"))

    def test_resume_recommendation_is_not_a_global_requirement(self):
        profile = {"resume": {"filename": "Sample.docx", "size_bytes": 2_000_000}}
        report = self.invoke(READY, profile, {}).stdout.decode()
        self.assertIn("| Optional | Resume | Review |", report)
        self.assertIn("LinkedIn recommends under 2 MB", report)
        profile["resume"]["size_bytes"] = 1_999_999
        report = self.invoke(READY, profile, {"required_fields": ["resume"]}).stdout.decode()
        self.assertIn("| Required | Resume | Present |", report)

    def test_input_errors_have_no_traceback(self):
        cases = [
            (BANK, b"\xff", {}),
            (BANK, {}, {"questions": [False]}),
            (BANK, [], {}),
            (READY, {}, {"required_fields": "email"}),
            (READY, {}, {"country": "USA"}),
            (READY, b'{"a":', {}),
        ]
        for script, profile, request in cases:
            with self.subTest(script=script.name, profile=profile, request=request):
                result = self.invoke(script, profile, request)
                self.assertEqual(result.returncode, 2)
                self.assertTrue(result.stderr.startswith(b"Error:"), result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
