"""Tests for the compact Illinois ACS contextual profile."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.acs_context import extract_acs_context, write_acs_context


class ACSContextTests(unittest.TestCase):
    def test_extracts_one_row_and_no_null_context_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            long = root / "long.csv"
            records = []
            for variable, table_id, category, label, measure in [
                ("total_population", "ACSDP5Y2024", "Illinois", "Total population", "estimate"),
                ("male_population", "ACSDP5Y2024", "Illinois", "Male", "estimate"),
                ("female_population", "ACSDP5Y2024", "Illinois", "Female", "estimate"),
                ("median_age", "ACSDP5Y2024", "Illinois", "Median age (years)", "estimate"),
                ("under18", "ACSDP5Y2024", "Illinois", "Under 18 years", "estimate"),
                ("under18b", "ACSDP5Y2024", "Illinois", "18 years and over", "estimate"),
                ("older", "ACSDP5Y2024", "Illinois", "65 years and over", "estimate"),
                ("white", "ACSDP5Y2024", "Illinois", "White alone", "estimate"),
                ("black", "ACSDP5Y2024", "Illinois", "Black or African American", "estimate"),
                ("asian", "ACSDP5Y2024", "Illinois", "Asian", "estimate"),
                ("hispanic", "ACSDP5Y2024", "Illinois", "Hispanic or Latino (of any race)", "estimate"),
                ("housing", "ACSDP5Y2024", "Illinois", "Total housing units", "estimate"),
                ("households", "ACSST5Y2024", "Number", "Households", "estimate"),
                ("median_income", "ACSST5Y2024", "Median income (dollars)", "Households", "estimate"),
                ("mean_income", "ACSST5Y2024", "Mean income (dollars)", "All households", "estimate"),
                ("population25", "ACSST5Y2024", "Total", "Population 25 years and over", "estimate"),
                ("edu1", "ACSST5Y2024", "Percent", "Less than 9th grade", "estimate"),
                ("edu2", "ACSST5Y2024", "Percent", "9th to 12th grade, no diploma", "estimate"),
                ("edu3", "ACSST5Y2024", "Percent", "High school graduate (includes equivalency)", "estimate"),
                ("edu4", "ACSST5Y2024", "Percent", "Some college or associate's degree", "estimate"),
                ("edu5", "ACSST5Y2024", "Percent", "Bachelor's degree or higher", "estimate"),
            ]:
                records.append({
                    "year": 2024,
                    "geography": "Illinois",
                    "table_id": table_id,
                    "category": category,
                    "label": label,
                    "measure": measure,
                    "value": "1",
                    "numeric_value": 1.0,
                    "source_file": "test.xlsx",
                })
            pd.DataFrame(records).to_csv(long, index=False)

            profile, context = extract_acs_context(long)

            self.assertEqual(len(profile), 1)
            self.assertEqual(profile.loc[0, "geography"], "Illinois")
            self.assertEqual(len(context), 21)
            self.assertFalse(profile.isna().any().any())

    def test_writes_compact_wide_and_long_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            long = root / "long.csv"
            records = []
            from src.analysis.acs_context import CONTEXT_FIELDS
            for field_name, table_id, category, label, measure in CONTEXT_FIELDS:
                records.append({
                    "year": 2024,
                    "geography": "Illinois",
                    "table_id": table_id,
                    "category": category,
                    "label": label,
                    "measure": measure,
                    "value": "1",
                    "numeric_value": 1.0,
                    "source_file": "test.xlsx",
                })
            pd.DataFrame(records).to_csv(long, index=False)
            wide = root / "profile.csv"
            compact_long = root / "context.csv"

            profile, context = write_acs_context(long, wide, compact_long)

            self.assertTrue(wide.is_file())
            self.assertTrue(compact_long.is_file())
            self.assertEqual(len(profile), 1)
            self.assertEqual(len(context), len(CONTEXT_FIELDS))


if __name__ == "__main__":
    unittest.main()
