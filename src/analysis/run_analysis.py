"""Run audit, analytical dataset, EDA, and draft findings stages."""

import argparse
from pathlib import Path

import pandas as pd

from src.analysis.audit import audit_merged_dataset, write_audit
from src.analysis.analytical_dataset import create_analytical_dataset
from src.analysis.eda import write_acs_context, write_findings


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit the merged data and build a 1999–2025 analytical cohort."
    )
    parser.add_argument(
        "--merged",
        type=Path,
        default=Path("data/processed/bls_onet_acs_merged.csv"),
    )
    parser.add_argument(
        "--processed-output",
        type=Path,
        default=Path("data/processed/bls_onet_analytical_1999_2025.csv"),
    )
    parser.add_argument(
        "--eda-output",
        type=Path,
        default=Path("reports/eda"),
    )
    parser.add_argument("--start-year", type=int, default=1999)
    parser.add_argument("--end-year", type=int, default=2025)
    args = parser.parse_args()

    merged = pd.read_csv(args.merged, low_memory=False)
    audit_json, audit_md = write_audit(merged, args.eda_output)
    analytical = create_analytical_dataset(
        args.merged, start_year=args.start_year, end_year=args.end_year
    )
    args.processed_output.parent.mkdir(parents=True, exist_ok=True)
    analytical.to_csv(args.processed_output, index=False)
    findings = write_findings(analytical, args.eda_output)
    acs_context = write_acs_context(
        Path("data/processed/acs_illinois_profile.csv"),
        Path("data/processed/acs_illinois_long.csv"),
        args.eda_output,
    )

    print(
        f"Audit: {audit_json} and {audit_md}"
    )
    print(
        f"Analytical dataset: {len(analytical):,} rows, "
        f"{len(analytical.columns):,} columns -> {args.processed_output}"
    )
    print(f"Draft findings: {findings}")
    if acs_context is not None:
        print(f"Illinois ACS context: {acs_context}")


if __name__ == "__main__":
    main()
