"""Tests for data audit, analytical cohort filtering, and EDA outputs."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.audit import audit_merged_dataset
from src.analysis.analytical_dataset import create_analytical_dataset
from src.analysis.eda import write_findings


class AnalysisTests(unittest.TestCase):
    def test_audit_reports_soc_gap_and_year_coverage(self) -> None:
        data = pd.DataFrame({
            "year": [1997, 1998, 1999],
            "occ_code": ["10000", "13002", "11-1011"],
            "soc_code": [None, None, "11-1011"],
        })

        audit = audit_merged_dataset(data)

        self.assertEqual(audit["soc_missing_rows"], 2)
        self.assertEqual(audit["soc_missing_pct"], 66.67)
        self.assertEqual(audit["year_count"], 3)
        self.assertEqual(audit["exact_occupation_soc_rows"], 1)

    def test_analytical_cohort_excludes_legacy_and_aggregate_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            merged = root / "merged.csv"
            synthetic = pd.DataFrame({
                "year": [1997, 1998, 1999, 1999, 2025],
                "occ_code": ["13002", "13002", "11-0000", "11-1011", "11-1011"],
                "soc_code": [None, None, "11-0000", "11-1011", "11-1011"],
                "occ_title": ["Legacy", "Legacy", "Management", "Chief Executives", "Chief Executives"],
                "tot_emp": [100, 110, 500, 1000, 1200],
                "a_mean": [50000, 52000, 100000, 120000, 130000],
                "a_median": [45000, 47000, 90000, 110000, 125000],
                "onet_profile_count": [pd.NA, pd.NA, 1, 1, 1],
            })
            for feature in [
                "onet_essential_skills_importance_mean",
                "onet_essential_skills_level_mean",
                "onet_knowledge_importance_mean",
                "onet_knowledge_level_mean",
                "onet_work_activities_importance_mean",
                "onet_work_activities_level_mean",
                "onet_essential_skills__2_a_1_a_reading_comprehension__lv",
                "onet_essential_skills__2_a_1_c_writing__lv",
                "onet_essential_skills__2_a_2_a_critical_thinking__lv",
                "onet_knowledge__2_c_3_a_computers_and_electronics__lv",
                "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv",
                "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
            ]:
                synthetic[feature] = 1.0
            synthetic.to_csv(merged, index=False)

            analytical = create_analytical_dataset(
                merged, start_year=1999, end_year=2025
            )

            self.assertEqual(len(analytical), 2)
            self.assertTrue((analytical["year"] >= 1999).all())
            self.assertTrue(
                (analytical["soc_code"] != "11-0000").all()
            )
            self.assertEqual(
                analytical["soc_code"].nunique(),
                1,
            )
            self.assertFalse(
                any(column.startswith("acs_") for column in analytical.columns)
            )
            self.assertLess(len(analytical.columns), 20)

    def test_writes_finding_report_and_plots(self) -> None:
        data = pd.DataFrame({
            "year": [1999, 2025, 1999, 2025],
            "soc_code": ["11-1011", "11-1011", "15-1252", "15-1252"],
            "occ_title": ["Chief Executives", "Chief Executives",
                          "Software Developers", "Software Developers"],
            "tot_emp": [1000, 1100, 2000, 2500],
            "a_mean": [120000, 130000, 100000, 115000],
            "a_median": [110000, 125000, 90000, 105000],
            "onet_essential_skills_importance_mean": [4.0, 4.0, 3.5, 3.5],
            "onet_knowledge_importance_mean": [4.2, 4.2, 3.8, 3.8],
            "onet_work_activities_importance_mean": [4.1, 4.1, 4.0, 4.0],
        })
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)

            report = write_findings(data, output)

            self.assertTrue(report.is_file())
            self.assertTrue((output / "analytical_employment_wage_trends.png").is_file())
            self.assertTrue((output / "largest_employment_changes.png").is_file())
            self.assertIn("1999", report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
