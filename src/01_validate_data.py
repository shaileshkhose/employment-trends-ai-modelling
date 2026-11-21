"""Validate the merged BLS/O*NET/ACS source and write formal quality outputs."""

from pathlib import Path

from src.analysis.data_quality import write_data_quality_report

import pandas as pd


def main() -> None:
    merged_path = Path("data/processed/bls_onet_acs_merged.csv")
    analytical_path = Path("data/processed/occupation_year_analysis.csv")
    if not merged_path.is_file():
        raise FileNotFoundError(f"Merged source does not exist: {merged_path}")
    if not analytical_path.is_file():
        raise FileNotFoundError(f"Occupation-year analysis does not exist: {analytical_path}")

    merged = pd.read_csv(merged_path, low_memory=False)
    analytical = pd.read_csv(analytical_path, low_memory=False)
    output = Path("reports/data_quality")
    write_data_quality_report(merged, "BLS O*NET ACS merged", output)
    write_data_quality_report(
        analytical,
        "Occupation year analysis",
        output,
    )
    print(f"Data-quality reports written to {output}")


if __name__ == "__main__":
    main()
