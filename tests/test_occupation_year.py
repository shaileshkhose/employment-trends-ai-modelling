"""Tests for the narrow occupation-year analytical table."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.occupation_year import create_occupation_year_dataset


class OccupationYearTests(unittest.TestCase):
    def test_creates_only_requested_bls_and_selected_onet_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            merged = root / "merged.csv"
            synthetic = pd.DataFrame({
                "year": [1998, 1999, 1999, 2025],
                "occ_code": ["13002", "11-1011", "11-0000", "11-1011"],
                "soc_code": [None, "11-1011", "11-0000", "11-1011"],
                "occ_title": ["Legacy", "Chief Executives", "Management", "Chief Executives"],
                "tot_emp": [100, 1000, 5000, 1200],
                "a_mean": [50000, 120000, 100000, 130000],
                "a_median": [45000, 110000, 90000, 125000],
                "acs_dummy": [100, 100, 100, 100],
            })
            for feature in [
                "onet_essential_skills__2_a_1_a_reading_comprehension__lv",
                "onet_essential_skills__2_a_1_c_writing__lv",
                "onet_essential_skills__2_a_2_a_critical_thinking__lv",
                "onet_essential_skills__2_a_2_b_active_learning__lv",
                "onet_essential_skills__2_a_1_e_mathematics__lv",
                "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv",
                "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
                "onet_work_activities__4_a_2_b_1_making_decisions_and_solving_problems__lv",
            ]:
                synthetic[feature] = 4.0
            synthetic.to_csv(merged, index=False)

            result = create_occupation_year_dataset(merged)

            self.assertEqual(len(result), 2)
            self.assertEqual(
                list(result.columns),
                [
                    "year",
                    "soc_code",
                    "occupation_title",
                    "employment",
                    "mean_wage",
                    "median_wage",
                    "onet_essential_skills__2_a_1_a_reading_comprehension__lv",
                    "onet_essential_skills__2_a_1_c_writing__lv",
                    "onet_essential_skills__2_a_2_a_critical_thinking__lv",
                    "onet_essential_skills__2_a_2_b_active_learning__lv",
                    "onet_essential_skills__2_a_1_e_mathematics__lv",
                    "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv",
                    "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
                    "onet_work_activities__4_a_2_b_1_making_decisions_and_solving_problems__lv",
                ],
            )
            self.assertFalse(
                any(column.startswith("acs_") for column in result.columns)
            )


if __name__ == "__main__":
    unittest.main()
