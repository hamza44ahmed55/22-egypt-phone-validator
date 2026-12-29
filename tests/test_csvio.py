"""A column of numbers from a file: what is read, what is refused, what is written."""

import csv
import os
import tempfile
import unittest

from phonecheck.csvio import CsvError, neutralise, read_column, summarise, write_report
from phonecheck.validate import validate


class ColumnTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="phone-csv-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.folder, ignore_errors=True))

    def write(self, text, name="numbers.csv"):
        path = os.path.join(self.folder, name)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        return path

    def test_every_row_is_read_with_the_line_number_from_the_file(self):
        path = self.write("name,phone\nA,01012345678\nB,01212345678\n")
        rows = read_column(path, "phone")
        self.assertEqual([line for line, _ in rows], [2, 3])
        self.assertEqual([value for _, value in rows], ["01012345678", "01212345678"])

    def test_a_missing_column_is_refused_and_the_ones_present_are_named(self):
        path = self.write("name,mobile\nA,01012345678\n")
        with self.assertRaises(CsvError) as caught:
            read_column(path, "phone")
        self.assertIn("mobile", str(caught.exception))

    def test_a_file_that_is_not_there_is_refused(self):
        with self.assertRaises(CsvError):
            read_column(os.path.join(self.folder, "nothing.csv"), "phone")

    def test_a_row_with_more_cells_than_the_header_is_refused_with_its_line(self):
        path = self.write("name,phone\nA,01012345678,extra\n")
        with self.assertRaises(CsvError) as caught:
            read_column(path, "phone")
        self.assertIn("line 2", str(caught.exception))

    def test_an_empty_cell_is_kept_as_an_empty_value(self):
        path = self.write("name,phone\nA,\n")
        rows = read_column(path, "phone")
        self.assertEqual(rows, [(2, "")])


class SummaryTests(unittest.TestCase):
    def test_the_counts_separate_what_can_receive_a_message_from_what_cannot(self):
        results = [
            (2, "01012345678", validate("01012345678")),
            (3, "0223456789", validate("0223456789")),
            (4, "122", validate("122")),
            (5, "nope", validate("nope")),
        ]
        counts = summarise(results)
        self.assertEqual(counts["mobile"], 1)
        self.assertEqual(counts["landline"], 1)
        self.assertEqual(counts["service"], 1)
        self.assertEqual(counts["invalid"], 1)
        self.assertEqual(counts["usable"], 2)
        self.assertEqual(counts["rows"], 4)


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="phone-out-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.folder, ignore_errors=True))

    def test_the_report_carries_the_reason_and_the_suggestion(self):
        path = os.path.join(self.folder, "report.csv")
        results = [(2, "1012345678", validate("1012345678"))]
        write_report(path, results)
        with open(path, encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(rows[0]["ok"], "no")
        self.assertEqual(rows[0]["suggested"], "01012345678")
        self.assertIn("starts with 0", rows[0]["reason"])

    def test_a_text_cell_that_looks_like_a_formula_is_defused(self):
        self.assertEqual(neutralise("=SUM(A1)"), "'=SUM(A1)")
        self.assertEqual(neutralise("+20 101 234 5678"), "'+20 101 234 5678")
        self.assertEqual(neutralise("01012345678"), "01012345678")


if __name__ == "__main__":
    unittest.main()
