"""Tests for Illinois ACS workbook processing and geographic-year joins."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.data_cleaning.acs_data import (
    ACS_FILES,
    create_acs_profiles,
    merge_acs_with_bls_onet,
)


class ACSDataTests(unittest.TestCase):
    def _write_workbook(
        self,
        path: Path,
        table_id: str,
        vintage: int,
        label: str,
        category: str,
        estimate: str,
    ) -> None:
        with pd.ExcelWriter(path) as writer:
            pd.DataFrame([
                ["TABLE ID:", table_id],
                ["VINTAGE:", vintage],
            ]).to_excel(writer, sheet_name="Information", header=False, index=False)
            pd.DataFrame([
                ["", "Illinois"],
                ["Label", "Estimate"],
                [label, estimate],
            ]).to_excel(writer, sheet_name="Data", header=False, index=False)

    def test_creates_profile_and_long_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            acs = root / "ACS"
            acs.mkdir()
            values = {
                "ACS Demographic and Housing Estimates.xlsx": ("DP05", "Male", "6,000"),
                "Annual Income.xlsx": ("S1901", "Less than $10,000", "5%"),
                "Education Info.xlsx": ("S1501", "Bachelor's degree or higher", "35%"),
                "Mean Income.xlsx": ("S1902", "All households", "$115,000"),
                "Median Income.xlsx": ("S1903", "Households", "$83,000"),
            }
            for filename, (table_id, label, value) in values.items():
                self._write_workbook(
                    acs / filename,
                    table_id,
                    2024,
                    label,
                    "Illinois",
                    value,
                )

            profile_path = root / "profile.csv"
            long_path = root / "long.csv"
            profile, long = create_acs_profiles(
                acs, profile_path, long_path
            )

            self.assertEqual(len(profile), 1)
            self.assertEqual(profile.loc[0, "year"], 2024)
            self.assertEqual(profile.loc[0, "geography"], "Illinois")
            self.assertTrue(profile_path.is_file())
            self.assertTrue(long_path.is_file())
            self.assertGreater(len(long), 0)
            self.assertTrue(
                long["table_id"].isin(
                    {"DP05", "S1901", "S1501", "S1902", "S1903"}
                ).all()
            )

    def test_attaches_only_matching_geography_year_to_bls_onet_rows(self) -> None:
        profile = pd.DataFrame({
            "year": [2024],
            "geography": ["Illinois"],
            "table_id": ["DP05"],
            "acs_dp05_male_estimate": [6000],
        })
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            bls_onet = root / "bls_onet.csv"
            pd.DataFrame({
                "year": [2023, 2024],
                "occ_code": ["11-1011", "11-1011"],
            }).to_csv(bls_onet, index=False)

            merged, matched_rows = merge_acs_with_bls_onet(
                profile,
                bls_onet,
                "Illinois",
                root / "merged.csv",
            )

            self.assertEqual(matched_rows, 1)
            self.assertTrue(pd.isna(merged.loc[0, "acs_dp05_male_estimate"]))
            self.assertEqual(merged.loc[1, "acs_dp05_male_estimate"], 6000)


if __name__ == "__main__":
    unittest.main()
