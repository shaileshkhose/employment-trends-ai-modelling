"""Tests for SOC title consistency and latest-title selection."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.occupational_taxonomy import create_taxonomy_tables


class OccupationalTaxonomyTests(unittest.TestCase):
    def test_selects_latest_title_and_flags_changed_normalized_title(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            merged = root / "merged.csv"
            records = []
            for year in range(2015, 2025):
                records.append({
                    "year": year,
                    "occ_code": "11-1011",
                    "soc_code": "11-1011",
                    "occ_title": (
                        "Chief Executive" if year < 2020 else "Chief Executives"
                    ),
                    "tot_emp": 100 + year - 2015,
                })
            records.extend({
                "year": year,
                "occ_code": "11-1021",
                "soc_code": "11-1021",
                "occ_title": "General and Operations Managers",
                "tot_emp": 200 + year - 2015,
            } for year in range(2015, 2025))
            pd.DataFrame(records).to_csv(merged, index=False)

            latest, audit, trend_ready = create_taxonomy_tables(
                merged,
                minimum_observed_years=10,
                minimum_coverage_ratio=0.75,
            )

            ceo = latest.loc[latest["soc_code"].eq("11-1011")].iloc[0]
            ceo_audit = audit.loc[audit["soc_code"].eq("11-1011")].iloc[0]
            manager_audit = audit.loc[audit["soc_code"].eq("11-1021")].iloc[0]
            self.assertEqual(ceo["latest_title"], "Chief Executives")
            self.assertEqual(ceo["latest_title_year"], 2024)
            self.assertEqual(ceo_audit["title_changed_normalized"], 1)
            self.assertEqual(manager_audit["trend_ready"], 1)
            self.assertFalse(trend_ready.empty)

    def test_normalizes_case_and_punctuation_for_title_consistency(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            merged = root / "merged.csv"
            pd.DataFrame([
                {
                    "year": year,
                    "occ_code": "13-1121",
                    "soc_code": "13-1121",
                    "occ_title": (
                        "Meeting and convention planners"
                        if year < 2020
                        else "Meeting, Convention, and Event Planners"
                    ),
                    "tot_emp": 100,
                }
                for year in range(2015, 2025)
            ]).to_csv(merged, index=False)

            latest, audit, trend_ready = create_taxonomy_tables(
                merged,
                minimum_observed_years=10,
                minimum_coverage_ratio=0.75,
            )

            row = audit.loc[audit["soc_code"].eq("13-1121")].iloc[0]
            self.assertEqual(row["normalized_title_variant_count"], 2)
            self.assertEqual(row["trend_ready"], 0)
            self.assertEqual(
                latest.loc[latest["soc_code"].eq("13-1121"), "latest_title"].iloc[0],
                "Meeting, Convention, and Event Planners",
            )


if __name__ == "__main__":
    unittest.main()
