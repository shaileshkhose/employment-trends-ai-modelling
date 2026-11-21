"""Tests for the six core draft-EDA plots."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.draft_eda import create_draft_eda, detailed_occupation_data


class DraftEDATests(unittest.TestCase):
    def test_excludes_aggregate_and_all_occupation_rows(self) -> None:
        data = pd.DataFrame({
            "soc_code": ["00-0000", "11-0000", "11-1011"],
            "occupation_title": ["All Occupations", "Management", "Chief Executives"],
        })

        result = detailed_occupation_data(data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result.loc[0, "soc_code"], "11-1011")

    def test_creates_six_plots_report_and_coverage_rankings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            occupation_path = root / "occupation.csv"
            growth_path = root / "growth.csv"
            taxonomy_path = root / "taxonomy.csv"
            acs_path = root / "acs.csv"

            occupation_rows = []
            for soc_index in range(1011, 1026):
                for year in range(2015, 2025):
                    occupation_rows.append({
                        "year": year,
                        "soc_code": f"11-{soc_index:04d}",
                        "occupation_title": f"Occupation {soc_index}",
                        "employment": 100 + year - 2015,
                        "median_wage": 100000 + year - 2015,
                        "onet_essential_skills_importance_mean": 4.0,
                        "onet_essential_skills_level_mean": 4.0,
                    })
            pd.DataFrame(occupation_rows).to_csv(occupation_path, index=False)
            pd.DataFrame({
                "soc_code": [f"11-{index:04d}" for index in range(1011, 1026)],
                "occupation_title": [f"Occupation {index}" for index in range(15)],
                "observed_years": [10] * 15,
                "cagr_pct": [float(index) for index in range(-7, 8)],
                "first_year": [2015] * 15,
                "last_year": [2024] * 15,
                "coverage_ratio": [1.0] * 15,
            }).to_csv(growth_path, index=False)
            pd.DataFrame({
                "soc_code": [f"11-{index:04d}" for index in range(1011, 1026)],
                "latest_title": [f"Occupation {index}" for index in range(1011, 1026)],
                "trend_ready": [1] * 15,
            }).to_csv(taxonomy_path, index=False)
            pd.DataFrame({
                "variable": [
                    "education_bachelors_or_higher_pct",
                    "median_household_income",
                    "under_18_population",
                    "male_population",
                ],
                "numeric_value": [35.0, 83000.0, 2800000.0, 6200000.0],
            }).to_csv(acs_path, index=False)

            output = root / "draft"
            result = create_draft_eda(
                occupation_path,
                growth_path,
                taxonomy_path,
                acs_path,
                output,
            )

            self.assertTrue(result["report"].is_file())
            for number in range(1, 7):
                matches = list(output.glob(f"plot{number}_*.png"))
                self.assertEqual(len(matches), 1)
            self.assertEqual(len(result["top_growing"]), 15)
            report_text = result["report"].read_text(encoding="utf-8")
            self.assertGreaterEqual(report_text.count("- **What was measured:**"), 6)
            self.assertGreaterEqual(report_text.count("- **Limitation:**"), 6)


if __name__ == "__main__":
    unittest.main()
