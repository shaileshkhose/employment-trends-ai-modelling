"""Tests for the documented O*NET feature selection."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.onet_feature_selection import (
    SELECTED_FEATURES,
    write_feature_selection,
)


class ONETFeatureSelectionTests(unittest.TestCase):
    def test_writes_feature_table_and_marks_no_ai_exposure_score(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            occupation_year = root / "occupation_year.csv"
            record = {
                feature["feature"]: 1.0
                for feature in SELECTED_FEATURES
            }
            pd.DataFrame([record]).to_csv(occupation_year, index=False)
            output = root / "selection"

            table, csv_path, md_path = write_feature_selection(
                occupation_year,
                output,
            )

            self.assertEqual(len(table), 8)
            self.assertTrue(csv_path.is_file())
            self.assertTrue(md_path.is_file())
            report = md_path.read_text(encoding="utf-8")
            self.assertIn("not", report.lower())
            self.assertIn("AI-exposure scores", report)
            self.assertIn("Education and experience", report)
            self.assertIn("Routine or repetitive activities", report)


if __name__ == "__main__":
    unittest.main()
