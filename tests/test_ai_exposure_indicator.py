"""Tests for the clearly labeled preliminary O*NET task-characteristic index."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analysis.ai_exposure_indicator import (
    COMPONENTS,
    INDEX_NAME,
    add_preliminary_index,
    build_ai_exposure_ranking,
)


class AIExposureIndicatorTests(unittest.TestCase):
    def test_standardizes_equal_weight_components_to_0_100(self) -> None:
        frame = pd.DataFrame({
            COMPONENTS[0]: [1.0, 3.0],
            COMPONENTS[1]: [2.0, 4.0],
            COMPONENTS[2]: [5.0, 7.0],
        })

        result = add_preliminary_index(frame)

        self.assertEqual(result[INDEX_NAME].min(), 0.0)
        self.assertEqual(result[INDEX_NAME].max(), 100.0)
        self.assertTrue(
            (result["preliminary_index_component_count"] == 3).all()
        )

    def test_ranks_only_stable_taxonomy_codes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            occupation = root / "occupation.csv"
            growth = root / "growth.csv"
            taxonomy = root / "taxonomy.csv"
            records = []
            growth_records = []
            taxonomy_records = []
            for index, soc_code in enumerate(["11-1011", "11-1021"], start=1):
                record = {
                    "year": 2025,
                    "soc_code": soc_code,
                    "occupation_title": soc_code,
                    "employment": 100,
                }
                for component in COMPONENTS:
                    record[component] = 1.0 * index
                records.append(record)
                growth_records.append({
                    "soc_code": soc_code,
                    "observed_years": 20,
                    "coverage_ratio": 1.0,
                    "cagr_pct": float(index),
                })
                taxonomy_records.append({
                    "soc_code": soc_code,
                    "trend_ready": 1 if index == 1 else 0,
                    "latest_title": soc_code,
                })
            pd.DataFrame(records).to_csv(occupation, index=False)
            pd.DataFrame(growth_records).to_csv(growth, index=False)
            pd.DataFrame(taxonomy_records).to_csv(taxonomy, index=False)

            _, stable = build_ai_exposure_ranking(
                occupation,
                growth,
                taxonomy,
            )

            self.assertEqual(len(stable), 1)
            self.assertEqual(stable.loc[0, "soc_code"], "11-1011")


if __name__ == "__main__":
    unittest.main()
