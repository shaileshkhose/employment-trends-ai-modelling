"""Standardize BLS employment and wage fields and audit implausible values."""

import argparse
import re
from pathlib import Path

import pandas as pd

SUPPRESSION_TOKENS = {
    "#",
    "*",
    "**",
    "-",
    "n/a",
    "na",
    "(na)",
    "(n/a)",
    "x",
    "(x)",
    "",
}


def clean_numeric_bls(value: object) -> float | None:
    """Convert BLS numeric text and suppression symbols to numeric or null."""
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    if text.lower() in SUPPRESSION_TOKENS:
        return None
    text = text.replace("$", "").replace(",", "").replace("±", "").strip()
    text = re.sub(r"^[><=]+", "", text).strip()
    if text.lower() in SUPPRESSION_TOKENS:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def standardize_bls_dataset(
    merged_path: Path,
    start_year: int = 1997,
    end_year: int = 2025,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Clean BLS fields, verify employment-field equality, and remove the duplicate."""
    if not merged_path.is_file():
        raise FileNotFoundError(f"BLS dataset does not exist: {merged_path}")

    data = pd.read_csv(merged_path, low_memory=False)
    required = {"year", "occ_code", "occ_title", "tot_emp", "a_mean", "a_median"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(
            f"BLS dataset is missing required columns: {', '.join(sorted(missing))}"
        )

    standardized = data.copy()
    for column in ("tot_emp", "total_emp", "a_mean", "a_median"):
        if column in standardized.columns:
            standardized[column] = standardized[column].map(clean_numeric_bls)
    standardized["year"] = pd.to_numeric(
        standardized["year"], errors="coerce"
    )

    employment_audit = pd.DataFrame({
        "metric": [
            "tot_emp_missing",
            "total_emp_missing",
            "tot_emp_unique",
            "total_emp_unique",
            "paired_records",
            "paired_equal",
            "paired_different",
        ],
        "value": [pd.NA] * 7,
    })

    if "total_emp" in standardized.columns:
        both = standardized[["tot_emp", "total_emp"]].dropna()
        different = int(
            (both["tot_emp"] != both["total_emp"]).sum()
        )
        equal = int(
            (both["tot_emp"] == both["total_emp"]).sum()
        )
        if different:
            raise ValueError(
                f"Cannot remove total_emp: {different} non-null values differ "
                "from tot_emp."
            )
        employment_audit["value"] = [
            int(standardized["tot_emp"].isna().sum()),
            int(standardized["total_emp"].isna().sum()),
            int(standardized["tot_emp"].nunique(dropna=True)),
            int(standardized["total_emp"].nunique(dropna=True)),
            int(len(both)),
            equal,
            different,
        ]
        standardized = standardized.drop(columns="total_emp")

    standardized = standardized.rename(
        columns={
            "tot_emp": "employment",
            "a_mean": "mean_wage",
            "a_median": "median_wage",
        }
    )

    flags = []
    for index, row in standardized.iterrows():
        row_flags = []
        year = row["year"]
        employment = row["employment"]
        mean_wage = row["mean_wage"]
        median_wage = row["median_wage"]
        if pd.isna(year) or not start_year <= year <= end_year:
            row_flags.append("year_out_of_range")
        if pd.isna(employment):
            row_flags.append("employment_missing")
        elif employment < 0:
            row_flags.append("employment_negative")
        elif employment == 0:
            row_flags.append("employment_zero")
        elif employment > 10_000_000:
            row_flags.append("employment_over_10m")
        for label, wage in (
            ("mean_wage", mean_wage),
            ("median_wage", median_wage),
        ):
            if pd.isna(wage):
                row_flags.append(f"{label}_missing")
            elif wage < 0:
                row_flags.append(f"{label}_negative")
            elif wage == 0:
                row_flags.append(f"{label}_zero")
            elif wage > 1_000_000:
                row_flags.append(f"{label}_over_1m")
        flags.append("|".join(row_flags) if row_flags else "")

    standardized["bls_quality_flags"] = flags
    return standardized, employment_audit


def write_standardized_bls(
    merged_path: Path,
    output_path: Path,
    audit_output_path: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Write standardized BLS data and a duplicate-field audit table."""
    standardized, employment_audit = standardize_bls_dataset(merged_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    audit_output_path.parent.mkdir(parents=True, exist_ok=True)
    standardized.to_csv(output_path, index=False)
    employment_audit.to_csv(audit_output_path, index=False)
    return standardized, employment_audit


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Standardize BLS wages/employment and remove duplicate total_emp."
    )
    parser.add_argument(
        "--merged",
        type=Path,
        default=Path("data/processed/bls_illinois_merged.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/bls_illinois_standardized.csv"),
    )
    parser.add_argument(
        "--audit-output",
        type=Path,
        default=Path("reports/data_quality/tot_emp_vs_total_emp_audit.csv"),
    )
    args = parser.parse_args()

    standardized, audit = write_standardized_bls(
        args.merged,
        args.output,
        args.audit_output,
    )
    print(
        f"Saved {len(standardized):,} standardized BLS rows and "
        f"{len(standardized.columns):,} columns to {args.output}"
    )
    print(f"Employment-field audit: {args.audit_output}")


if __name__ == "__main__":
    main()
