"""Tests for O*NET/CAGR Spearman association summaries."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.statistical_summaries import (
    calculate_spearman_summaries,
    write_spearman_report,
)


class StatisticalSummariesTests(unittest.TestCase):
    def test_calculates_association_for_each_available_feature(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            occupation_path = root / "occupation.csv"
            growth_path = root / "growth.csv"
            taxonomy_path = root / "taxonomy.csv"

            occupation_rows = []
            growth_rows = []
            taxonomy_rows = []
            for index, soc_code in enumerate(["11-1011", "11-1021", "13-1111"], start=1):
                row = {"soc_code": soc_code}
                features = [
                    "onet_essential_skills__2_a_1_a_reading_comprehension__lv",
                    "onet_essential_skills__2_a_1_c_writing__lv",
                    "onet_essential_skills__2_a_2_a_critical_thinking__lv",
                    "onet_essential_skills__2_a_2_b_active_learning__lv",
                    "onet_essential_skills__2_a_1_e_mathematics__lv",
                    "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv",
                    "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
                    "onet_work_activities__4_a_2_b_1_making_decisions_and_solving_problems__lv",
                ]
                for offset, feature in enumerate(features):
                    row[feature] = float(index + offset)
                occupation_rows.append(row)
                growth_rows.append({
                    "soc_code": soc_code,
                    "cagr_pct": float(index * 2),
                    "observed_years": 20,
                    "coverage_ratio": 1.0,
                })
                taxonomy_rows.append({
                    "soc_code": soc_code,
                    "trend_ready": 1,
                    "latest_title": soc_code,
                })
            pd.DataFrame(occupation_rows).to_csv(occupation_path, index=False)
            pd.DataFrame(growth_rows).to_csv(growth_path, index=False)
            pd.DataFrame(taxonomy_rows).to_csv(taxonomy_path, index=False)

            summary = calculate_spearman_summaries(
                occupation_path,
                growth_path,
                taxonomy_path,
            )

            self.assertEqual(len(summary), 8)
            for _, row in summary.iterrows():
                self.assertEqual(row["n"], 3)
                self.assertIn("not causal", row["interpretation"].lower())
                self.assertTrue(pd.notna(row["spearman_rho"]))

    def test_writes_csv_and_markdown_without_causal_claims(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            occupation_path = root / "occupation.csv"
            growth_path = root / "growth.csv"
            taxonomy_path = root / "taxonomy.csv"
            pd.DataFrame({
                "soc_code": ["11-1011", "11-1021", "13-1111"],
                "onet_essential_skills__2_a_1_a_reading_comprehension__lv": [1.0, 2.0, 3.0],
            }).to_csv(occupation_path, index=False)
            pd.DataFrame({
                "soc_code": ["11-1011", "11-1021", "13-1111"],
                "cagr_pct": [1.0, 3.0, 5.0],
                "observed_years": [20, 20, 20],
                "coverage_ratio": [1.0, 1.0, 1.0],
            }).to_csv(growth_path, index=False)
            pd.DataFrame({
                "soc_code": ["11-1011", "11-1021", "13-1111"],
                "trend_ready": [1, 1, 1],
                "latest_title": ["A", "B", "C"],
            }).to_csv(taxonomy_path, index=False)

            _, csv_path, md_path = write_spearman_report(
                occupation_path,
                growth_path,
                taxonomy_path,
                root / "output",
            )

            self.assertTrue(csv_path.is_file())
            self.assertTrue(md_path.is_file())
            report = md_path.read_text(encoding="utf-8")
            self.assertIn("associations", report.lower())
            self.assertIn("not evidence", report.lower())


if __name__ == "__main__":
    unittest.main()
