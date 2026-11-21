"""Tests for coverage-aware annual employment change and CAGR."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.employment_growth import calculate_employment_growth


class EmploymentGrowthTests(unittest.TestCase):
    def test_calculates_annual_change_and_cagr_for_complete_occupation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            path = root / "occupation_year.csv"
            pd.DataFrame({
                "year": list(range(2015, 2025)),
                "soc_code": ["11-1011"] * 10,
                "occupation_title": ["Chief Executives"] * 10,
                "employment": [100] * 5 + [110, 121, 133.1, 146.41, 161.051],
            }).to_csv(path, index=False)

            annual, summary = calculate_employment_growth(
                path,
                minimum_observed_years=10,
                minimum_coverage_ratio=0.75,
            )

            self.assertEqual(len(summary), 1)
            self.assertEqual(summary.loc[0, "observed_years"], 10)
            self.assertAlmostEqual(summary.loc[0, "cagr_pct"], 5.44, places=1)
            self.assertEqual(len(annual), 9)
            self.assertAlmostEqual(
                annual.loc[annual["year"].eq(2016), "annual_pct_change"].iloc[0],
                0.0,
            )

    def test_excludes_sparse_occupation_below_coverage_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            path = root / "occupation_year.csv"
            pd.DataFrame({
                "year": [2019, 2025],
                "soc_code": ["15-1252", "15-1252"],
                "occupation_title": ["Software Developers", "Software Developers"],
                "employment": [100, 200],
            }).to_csv(path, index=False)

            annual, summary = calculate_employment_growth(
                path,
                minimum_observed_years=10,
                minimum_coverage_ratio=0.75,
            )

            self.assertTrue(annual.empty)
            self.assertTrue(summary.empty)

    def test_uses_only_consecutive_years_for_annual_change(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            path = root / "occupation_year.csv"
            pd.DataFrame({
                "year": [2015, 2016, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025],
                "soc_code": ["15-1252"] * 10,
                "occupation_title": ["Software Developers"] * 10,
                "employment": [100, 110, 121, 133, 146, 160, 176, 194, 213, 234],
            }).to_csv(path, index=False)

            annual, summary = calculate_employment_growth(
                path,
                minimum_observed_years=10,
                minimum_coverage_ratio=0.75,
            )

            self.assertFalse(annual.empty)
            self.assertFalse(
                (annual["previous_year"] + 1 != annual["year"]).any()
            )


if __name__ == "__main__":
    unittest.main()
