"""Command-line entry point for the reproducible draft analysis."""

import argparse
from pathlib import Path

import pandas as pd

from src.data_cleaning.data_cleaning import load_and_merge_data
from src.visualization.visualization import create_draft_report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge standardized source CSVs and create draft EDA outputs."
    )
    parser.add_argument("--employment", type=Path, required=True,
                        help="Employment CSV (soc_code, year, employment).")
    parser.add_argument("--onet", type=Path, required=True,
                        help="O*NET CSV (soc_code; optionally ai_exposure).")
    parser.add_argument("--acs", type=Path,
                        help="Optional ACS CSV (soc_code; optionally year).")
    parser.add_argument("--output", type=Path, default=Path("reports/figures"),
                        help="Directory for merged data, plots, and draft report.")
    args = parser.parse_args()

    data = load_and_merge_data(args.employment, args.onet, args.acs)
    args.output.mkdir(parents=True, exist_ok=True)
    cleaned_path = args.output / "analysis_data.csv"
    data.to_csv(cleaned_path, index=False)
    source_files = {"BLS employment": args.employment, "O*NET": args.onet}
    if args.acs is not None:
        source_files["ACS"] = args.acs
    report_path = create_draft_report(data, args.output, source_files)

    print(f"Prepared data: {cleaned_path}")
    print(f"Draft EDA report: {report_path}")


if __name__ == "__main__":
    main()
