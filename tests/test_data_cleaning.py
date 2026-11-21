"""Tests for source validation and merge behavior."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.data_cleaning.data_cleaning import load_and_merge_data
from src.visualization.visualization import create_draft_report


class LoadAndMergeDataTests(unittest.TestCase):
    def test_merges_occupation_year_with_onet_and_acs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            employment = directory / "employment.csv"
            onet = directory / "onet.csv"
            acs = directory / "acs.csv"
            pd.DataFrame({
                "SOC Code": ["15-1252"],
                "Year": [2022],
                "Employment": [1200],
                "Occupation Title": ["Software developers"],
            }).to_csv(employment, index=False)
            pd.DataFrame({
                "soc_code": ["15-1252"],
                "ai_exposure": [0.7],
            }).to_csv(onet, index=False)
            pd.DataFrame({
                "soc_code": ["15-1252"],
                "year": [2022],
                "median_income": [90000],
            }).to_csv(acs, index=False)

            result = load_and_merge_data(employment, onet, acs)

            self.assertEqual(len(result), 1)
            self.assertEqual(result.loc[0, "soc_code"], "15-1252")
            self.assertEqual(result.loc[0, "employment"], 1200)
            self.assertEqual(result.loc[0, "ai_exposure"], 0.7)
            self.assertEqual(result.loc[0, "median_income"], 90000)
            self.assertTrue(result.loc[0, "onet_matched"])

    def test_rejects_duplicate_occupation_year_keys(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            employment = directory / "employment.csv"
            onet = directory / "onet.csv"
            pd.DataFrame({
                "soc_code": ["15-1252", "15-1252"],
                "year": [2022, 2022],
                "employment": [1200, 1300],
            }).to_csv(employment, index=False)
            pd.DataFrame({"soc_code": ["15-1252"]}).to_csv(onet, index=False)

            with self.assertRaisesRegex(ValueError, "duplicate rows"):
                load_and_merge_data(employment, onet)

    def test_creates_plots_and_findings_for_merged_data(self) -> None:
        data = pd.DataFrame({
            "soc_code": ["A", "A", "B", "B"],
            "occupation_title": ["Occupation A", "Occupation A",
                                 "Occupation B", "Occupation B"],
            "year": [2020, 2022, 2020, 2022],
            "employment": [100, 150, 200, 100],
            "ai_exposure": [0.2, 0.2, 0.8, 0.8],
        })
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)

            report_path = create_draft_report(data, output, {"BLS": Path("bls.csv")})

            self.assertTrue(report_path.is_file())
            self.assertIn(
                "largest increase", report_path.read_text(encoding="utf-8").lower()
            )
            self.assertIn("bls.csv", report_path.read_text(encoding="utf-8"))
            self.assertTrue((output / "employment_trend.png").is_file())
            self.assertTrue((output / "occupation_changes.png").is_file())
            self.assertTrue(
                (output / "ai_exposure_vs_employment_change.png").is_file()
            )


if __name__ == "__main__":
    unittest.main()
