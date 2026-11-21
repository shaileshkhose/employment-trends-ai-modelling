"""Tests for BLS workbook schema compatibility and annual merging."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.data_cleaning.bls_data import merge_bls_directory, read_bls_workbook


class BLSDataTests(unittest.TestCase):
    def _write_workbook(
        self, path: Path, rows: list[dict[str, object]], sheet: str = "Data"
    ) -> None:
        with pd.ExcelWriter(path) as writer:
            pd.DataFrame(rows).to_excel(writer, sheet_name=sheet, index=False)
            pd.DataFrame({
                "Field": ["occ_code", "occ_title", "tot_emp"],
                "Field Description": ["SOC code", "Occupation title", "Employment"],
            }).to_excel(writer, sheet_name="Field Descriptions", index=False)

    def test_reads_older_aliases_and_filters_to_illinois(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "state_2002_dl.xlsx"
            self._write_workbook(path, [
                {
                    "ST": "IL",
                    "OCC_CODE": "15-1252",
                    "OCC_TITL": "Software developers",
                    "TOTAL_EMP": "1,200",
                    "A_MEAN": "$120,000",
                    "A_MEDIAN": "$115,000",
                },
                {
                    "ST": "IA",
                    "OCC_CODE": "15-1252",
                    "OCC_TITL": "Software developers",
                    "TOTAL_EMP": "500",
                    "A_MEAN": "$100,000",
                    "A_MEDIAN": "$95,000",
                },
            ])

            result = read_bls_workbook(path)

            self.assertEqual(len(result), 1)
            self.assertEqual(result.loc[0, "year"], 2002)
            self.assertEqual(result.loc[0, "occ_title"], "Software developers")
            self.assertEqual(result.loc[0, "tot_emp"], 1200)
            self.assertEqual(result.loc[0, "total_emp"], 1200)
            self.assertEqual(result.loc[0, "a_mean"], 120000)

    def test_merge_prefers_may_edition_and_rejects_duplicate_occupation_year(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            self._write_workbook(root / "state_may2003_dl.xlsx", [{
                "ST": "IL",
                "OCC_CODE": "15-1252",
                "OCC_TITLE": "Software developers",
                "TOT_EMP": 1200,
                "A_MEAN": 120000,
                "A_MEDIAN": 115000,
            }])
            self._write_workbook(root / "state_november2003_dl.xlsx", [{
                "ST": "IL",
                "OCC_CODE": "15-1252",
                "OCC_TITLE": "Software developers",
                "TOT_EMP": 1300,
                "A_MEAN": 121000,
                "A_MEDIAN": 116000,
            }])

            output = root / "merged.csv"
            merged = merge_bls_directory(root, output)

            self.assertEqual(len(merged), 1)
            self.assertEqual(merged.loc[0, "source_file"], "state_may2003_dl.xlsx")
            self.assertTrue(output.is_file())

            with self.assertRaisesRegex(ValueError, "duplicate occupation/year"):
                merge_bls_directory(root, root / "all.csv", edition_preference="all")


if __name__ == "__main__":
    unittest.main()
