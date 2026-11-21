"""Tests for the three draft research-question answers."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.research_questions import write_research_report


class ResearchQuestionTests(unittest.TestCase):
    def test_writes_all_three_answers_and_does_not_claim_ai_causality(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            occupation = root / "occupation.csv"
            growth = root / "growth.csv"
            taxonomy = root / "taxonomy.csv"

            occupation_rows = []
            growth_rows = []
            taxonomy_rows = []
            for index, (soc_code, title, cagr) in enumerate([
                ("11-1011", "Chief Executives", 5.0),
                ("11-1021", "General and Operations Managers", -3.0),
                ("15-1252", "Software Developers", 8.0),
            ]):
                occupation_rows.append({
                    "soc_code": soc_code,
                    "year": 2025,
                    "occupation_title": title,
                    "onet_essential_skills__2_a_1_a_reading_comprehension__lv": 4.0 + index,
                    "onet_essential_skills__2_a_1_c_writing__lv": 4.0 + index,
                    "onet_essential_skills__2_a_2_a_critical_thinking__lv": 4.0 + index,
                    "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv": 4.0 + index,
                    "onet_work_activities__4_a_3_b_1_working_with_computers__lv": 4.0 + index,
                })
                growth_rows.append({
                    "soc_code": soc_code,
                    "occupation_title": title,
                    "cagr_pct": cagr,
                    "observed_years": 20,
                    "coverage_ratio": 1.0,
                })
                taxonomy_rows.append({
                    "soc_code": soc_code,
                    "trend_ready": 1,
                    "latest_title": title,
                })
            pd.DataFrame(occupation_rows).to_csv(occupation, index=False)
            pd.DataFrame(growth_rows).to_csv(growth, index=False)
            pd.DataFrame(taxonomy_rows).to_csv(taxonomy, index=False)

            _, _, _, watchlist, report = write_research_report(
                occupation,
                growth,
                taxonomy,
                root / "report",
            )

            report_text = report.read_text(encoding="utf-8")
            self.assertIn("Research Question 1", report_text)
            self.assertIn("Research Question 2", report_text)
            self.assertIn("Research Question 3", report_text)
            self.assertIn("not a composite AI-exposure score", report_text)
            self.assertEqual(len(watchlist), 1)


if __name__ == "__main__":
    unittest.main()
