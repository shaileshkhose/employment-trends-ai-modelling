"""Tests for preparing O*NET features and joining them to BLS history."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.data_cleaning.onet_data import (
    create_onet_features,
    merge_onet_with_bls,
    process_onet_directory,
)


class ONETDataTests(unittest.TestCase):
    def _write_onet_file(self, path: Path, category: str) -> None:
        pd.DataFrame([
            {
                "O*NET-SOC Code": "15-1252.00",
                "Title": "Software Developers",
                "Element ID": "2.A.1.a",
                "Element Name": "Reading Comprehension",
                "Scale ID": "IM",
                "Data Value": 4.0,
                "Recommend Suppress": "N",
                "Not Relevant": "",
            },
            {
                "O*NET-SOC Code": "15-1252.00",
                "Title": "Software Developers",
                "Element ID": "2.A.1.a",
                "Element Name": "Reading Comprehension",
                "Scale ID": "LV",
                "Data Value": 5.0,
                "Recommend Suppress": "N",
                "Not Relevant": "",
            },
            {
                "O*NET-SOC Code": "15-1252.01",
                "Title": "Software Quality Assurance Analysts and Testers",
                "Element ID": "2.A.1.a",
                "Element Name": "Reading Comprehension",
                "Scale ID": "IM",
                "Data Value": 2.0,
                "Recommend Suppress": "Y",
                "Not Relevant": "",
            },
            {
                "O*NET-SOC Code": "15-1252.01",
                "Title": "Software Quality Assurance Analysts and Testers",
                "Element ID": "2.A.1.a",
                "Element Name": "Reading Comprehension",
                "Scale ID": "LV",
                "Data Value": 3.0,
                "Recommend Suppress": "N",
                "Not Relevant": "",
            },
        ]).to_excel(path, sheet_name=category, index=False)

    def test_aggregates_onet_extensions_and_excludes_suppressed_scores(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            for category, filename in (
                ("Essential Skills", "Essential Skills.xlsx"),
                ("Knowledge", "Knowledge.xlsx"),
                ("Work Activities", "Work Activities.xlsx"),
            ):
                self._write_onet_file(root / filename, category)

            features = create_onet_features(root)
            row = features.loc[features["soc_code"].eq("15-1252")].iloc[0]

            self.assertEqual(len(features), 1)
            self.assertEqual(row["onet_profile_count"], 2)
            self.assertEqual(row["onet_essential_skills_importance_mean"], 4.0)
            self.assertEqual(row["onet_essential_skills_level_mean"], 4.0)
            self.assertEqual(
                row[
                    "onet_essential_skills__2_a_1_a_reading_comprehension__im"
                ],
                4.0,
            )

    def test_merges_with_bls_by_canonical_soc_and_reports_legacy_unmatched_rows(self) -> None:
        features = pd.DataFrame({
            "soc_code": ["15-1252"],
            "onet_title": ["Software Developers"],
            "onet_work_activities_importance_mean": [3.7],
        })
        with tempfile.TemporaryDirectory() as temporary_directory:
            bls_path = Path(temporary_directory) / "bls.csv"
            pd.DataFrame({
                "year": [2024, 1997],
                "occ_code": ["15-1252", "13002"],
                "tot_emp": [1000, 500],
            }).to_csv(bls_path, index=False)

            merged, matched_rows = merge_onet_with_bls(features, bls_path)

            self.assertEqual(matched_rows, 1)
            self.assertEqual(len(merged), 2)
            self.assertEqual(merged.loc[0, "onet_title"], "Software Developers")
            self.assertTrue(pd.isna(merged.loc[1, "onet_title"]))

    def test_process_writes_features_and_merged_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            onet = root / "onet"
            onet.mkdir()
            for category, filename in (
                ("Essential Skills", "Essential Skills.xlsx"),
                ("Knowledge", "Knowledge.xlsx"),
                ("Work Activities", "Work Activities.xlsx"),
            ):
                self._write_onet_file(onet / filename, category)
            bls = root / "bls.csv"
            pd.DataFrame({
                "year": [2024],
                "occ_code": ["15-1252"],
            }).to_csv(bls, index=False)

            features_path = root / "features.csv"
            merged_path = root / "merged.csv"
            features, matched_rows = process_onet_directory(
                onet, features_path, bls, merged_path
            )

            self.assertTrue(features_path.is_file())
            self.assertTrue(merged_path.is_file())
            self.assertEqual(len(features), 1)
            self.assertEqual(matched_rows, 1)


if __name__ == "__main__":
    unittest.main()
