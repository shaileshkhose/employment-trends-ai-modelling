"""Tests for the What/So What/Why draft findings narrative."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.draft_findings import write_draft_findings


class DraftFindingsTests(unittest.TestCase):
    def test_writes_all_three_story_sections_for_all_six_plots(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            occupation = root / "occupation.csv"
            growth = root / "growth.csv"
            taxonomy = root / "taxonomy.csv"
            spearman = root / "spearman.csv"
            acs = root / "acs.csv"

            pd.DataFrame({
                "year": [2015, 2025],
                "soc_code": ["11-1011", "11-1011"],
                "median_wage": [100000.0, 120000.0],
            }).to_csv(occupation, index=False)
            pd.DataFrame({
                "soc_code": ["11-1011"],
                "occupation_title": ["Chief Executives"],
                "cagr_pct": [5.0],
            }).to_csv(growth, index=False)
            pd.DataFrame({
                "soc_code": ["11-1011"],
                "trend_ready": [1],
                "latest_title": ["Chief Executives"],
            }).to_csv(taxonomy, index=False)
            pd.DataFrame({
                "feature": ["onet_essential_skills_importance_mean"],
                "spearman_rho": [0.367],
            }).to_csv(spearman, index=False)
            pd.DataFrame({
                "median_household_income": [83390.0],
            }).to_csv(acs, index=False)

            report = write_draft_findings(
                occupation,
                growth,
                taxonomy,
                spearman,
                acs,
                root / "findings.md",
            )

            text = report.read_text(encoding="utf-8")
            self.assertEqual(text.count("## Plot "), 6)
            self.assertEqual(text.count("### What"), 6)
            self.assertEqual(text.count("### So What"), 6)
            self.assertEqual(text.count("### Why"), 6)
            self.assertIn("does not establish", text.lower())


if __name__ == "__main__":
    unittest.main()
