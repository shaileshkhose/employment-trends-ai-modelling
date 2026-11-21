"""Build the compact occupation-level analytical dataset."""

from pathlib import Path
import argparse

import pandas as pd

from src.analysis.occupation_year import create_occupation_year_dataset


def create_analytical_dataset(
    merged_path: Path,
    start_year: int = 1999,
    end_year: int = 2025,
) -> pd.DataFrame:
    """Return a narrow 1999-2025 BLS/O*NET occupation-year dataframe.

    ACS columns, source-provenance columns, duplicate employment fields,
    major-group totals, and 1997-1998 legacy SOC records are excluded.
    """
    return create_occupation_year_dataset(
        merged_path,
        start_year=start_year,
        end_year=end_year,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the compact 1999-2025 occupation-level analytical dataset."
    )
    parser.add_argument(
        "--merged",
        type=Path,
        default=Path("data/processed/bls_onet_acs_merged.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/occupation_year_analysis.csv"),
    )
    parser.add_argument("--start-year", type=int, default=1999)
    parser.add_argument("--end-year", type=int, default=2025)
    args = parser.parse_args()

    analytical = create_analytical_dataset(
        args.merged,
        start_year=args.start_year,
        end_year=args.end_year,
    )
    if len(analytical.columns) >= 20:
        raise ValueError(
            f"Analytical dataset unexpectedly has {len(analytical.columns)} "
            "columns; it should remain under 20."
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    analytical.to_csv(args.output, index=False)
    print(
        f"Saved {len(analytical):,} occupation-year rows and "
        f"{len(analytical.columns):,} columns to {args.output}"
    )


if __name__ == "__main__":
    main()
