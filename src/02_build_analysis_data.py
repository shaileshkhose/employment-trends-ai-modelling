"""Build the recommended three-layer processed draft datasets."""

from pathlib import Path

from src.analysis.analytical_dataset import create_analytical_dataset
from src.analysis.acs_context import write_acs_context

import pandas as pd


def main() -> None:
    merged_path = Path("data/processed/bls_onet_acs_merged.csv")
    occupation_path = Path("data/processed/occupation_year_analysis.csv")
    acs_wide_path = Path("data/processed/acs_illinois_context.csv")

    occupation = create_analytical_dataset(merged_path)
    if len(occupation.columns) >= 20:
        raise ValueError(
            f"Analytical dataset unexpectedly has {len(occupation.columns)} "
            "columns; it should remain under 20."
        )
    occupation_path.parent.mkdir(parents=True, exist_ok=True)
    occupation.to_csv(occupation_path, index=False)

    acs_profile, _ = write_acs_context(
        Path("data/processed/acs_illinois_long.csv"),
        acs_wide_path,
        Path("data/processed/acs_illinois_context_long.csv"),
    )
    print(
        f"Occupation-year analysis: {len(occupation):,} rows -> {occupation_path}"
    )
    print(
        f"ACS Illinois context: {len(acs_profile):,} row -> {acs_wide_path}"
    )


if __name__ == "__main__":
    main()
