"""Tests for BLS suppression-symbol cleaning and duplicate employment fields."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.bls_standardization import (
    clean_numeric_bls,
    standardize_bls_dataset,
)


class BLSStandardizationTests(unittest.TestCase):
    def test_clean_numeric_bls_handles_text_symbols_and_commas(self) -> None:
        self.assertEqual(clean_numeric_bls("$83,390"), 83390)
        self.assertEqual(clean_numeric_bls("#"), None)
        self.assertEqual(clean_numeric_bls("  N/A  "), None)
        self.assertEqual(clean_numeric_bls("(X)"), None)
        self.assertEqual(clean_numeric_bls("not-a-number"), None)

    def test_confirms_duplicate_fields_and_flags_implausible_values(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            merged = root / "merged.csv"
            pd.DataFrame({
                "year": [2024, 2024, 2024],
                "occ_code": ["11-1011", "11-1021", "11-1031"],
                "occ_title": ["A", "B", "C"],
                "tot_emp": [1000, "#", -50],
                "total_emp": [1000, "#", -50],
                "a_mean": [100000, "N/A", 120000],
                "a_median": [90000, "(X)", 110000],
            }).to_csv(merged, index=False)

            standardized, audit = standardize_bls_dataset(merged)

            self.assertFalse("total_emp" in standardized.columns)
            self.assertEqual(
                standardized.columns.isin(["employment", "mean_wage", "median_wage"]).sum(),
                3,
            )
            self.assertIn("employment_negative", standardized.loc[2, "bls_quality_flags"])
            self.assertIn("mean_wage_missing", standardized.loc[1, "bls_quality_flags"])
            audit_values = dict(zip(audit["metric"], audit["value"]))
            self.assertEqual(audit_values["paired_equal"], 2)
            self.assertEqual(audit_values["paired_different"], 0)


if __name__ == "__main__":
    unittest.main()
