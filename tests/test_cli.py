"""The command line: one number, a file of them, the plan, and the exit codes."""

import contextlib
import io
import json
import os
import tempfile
import unittest

from phonecheck import cli

EXAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class SingleNumberTests(unittest.TestCase):
    def test_a_mobile_is_formatted_and_exits_zero(self):
        code, out, err = run("check", "01012345678")
        self.assertEqual(code, 0)
        self.assertIn("Vodafone", out)
        self.assertIn("+201012345678", out)

    def test_a_wrong_number_exits_one_with_the_reason(self):
        code, out, err = run("check", "0101234567")
        self.assertEqual(code, 1)
        self.assertIn("11 digits", out)

    def test_the_json_form_carries_every_field(self):
        code, out, err = run("check", "1012345678", "--json")
        payload = json.loads(out)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["suggested"], "01012345678")

    def test_a_service_number_is_not_treated_as_a_contact(self):
        code, out, err = run("check", "122")
        self.assertEqual(code, 1)
        self.assertIn("Police", out)


class BulkTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="phone-cli-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.folder, ignore_errors=True))

    def test_a_file_with_a_bad_number_exits_one_and_names_the_line(self):
        code, out, err = run("bulk", os.path.join(EXAMPLES, "numbers-synthetic.csv"))
        self.assertEqual(code, 1)
        self.assertIn("line 3", out)
        self.assertIn("7 rows", out)

    def test_a_report_can_be_written_beside_it(self):
        out_path = os.path.join(self.folder, "report.csv")
        code, out, err = run("bulk", os.path.join(EXAMPLES, "numbers-synthetic.csv"), "--csv-out", out_path)
        self.assertEqual(code, 1)
        self.assertTrue(os.path.exists(out_path))
        with open(out_path, encoding="utf-8") as handle:
            self.assertIn("suggested", handle.readline())

    def test_the_json_form_counts_every_kind(self):
        code, out, err = run("bulk", os.path.join(EXAMPLES, "numbers-synthetic.csv"), "--json")
        counts = json.loads(out)["counts"]
        self.assertEqual(counts["rows"], 7)
        self.assertEqual(counts["usable"], 5)

    def test_a_file_with_no_numbers_in_it_is_refused(self):
        path = os.path.join(self.folder, "empty.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("name,phone\n")
        code, out, err = run("bulk", path)
        self.assertEqual(code, 2)
        self.assertIn("no numbers", err)

    def test_a_missing_file_exits_two(self):
        code, out, err = run("bulk", os.path.join(self.folder, "nothing.csv"))
        self.assertEqual(code, 2)
        self.assertIn("no file", err)


class PlanTests(unittest.TestCase):
    def test_the_plan_names_its_source(self):
        code, out, err = run("plan")
        self.assertEqual(code, 0)
        self.assertIn("wikipedia.org", out)
        self.assertIn("Vodafone", out)


if __name__ == "__main__":
    unittest.main()
