"""Tests for the formal data-quality report."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.data_quality import (
    calculate_data_quality,
    write_data_quality_report,
)


class DataQualityTests(unittest.TestCase):
    def test_reports_dimensions_duplicates_soc_and_source_coverage(self) -> None:
        data = pd.DataFrame({
            "year": [1997, 1998, 1999, 1999],
            "occ_code": ["13002", "13002", "11-1011", "11-1011"],
            "soc_code": [None, None, "11-1011", "11-1011"],
            "tot_emp": [100, None, 1000, 1000],
            "onet_title": [None, None, "Chief Executives", "Chief Executives"],
            "acs_test_estimate": [100, 100, 100, 100],
        })

        quality = calculate_data_quality(data, "Test")

        self.assertEqual(quality["rows"], 4)
        self.assertEqual(quality["columns"], 6)
        self.assertEqual(quality["exact_duplicate_rows"], 2)
        self.assertEqual(quality["duplicate_year_occ_rows"], 2)
        self.assertEqual(quality["soc_missing"], 2)
        self.assertEqual(quality["onet_matched_rows"], 2)
        self.assertEqual(quality["acs_populated_columns"], 1)
        self.assertEqual(quality["acs_variable_coverage_pct"], 100.0)

    def test_writes_markdown_json_and_column_csv(self) -> None:
        data = pd.DataFrame({
            "year": [2024, 2024],
            "occ_code": ["11-1011", "11-1011"],
            "soc_code": ["11-1011", "11-1011"],
            "tot_emp": [1000, 1100],
        })
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)

            markdown, json_output, column_output = write_data_quality_report(
                data, "Test dataset", output
            )

            self.assertTrue(markdown.is_file())
            self.assertTrue(json_output.is_file())
            self.assertTrue(column_output.is_file())
            self.assertIn("Dataset dimensions", markdown.read_text(encoding="utf-8"))
            self.assertIn("SOC code quality", markdown.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
