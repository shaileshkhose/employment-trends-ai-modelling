"""Extract a compact, non-repeated Illinois ACS workforce context profile."""

import argparse
from pathlib import Path

import pandas as pd


CONTEXT_FIELDS = [
    ("total_population", "ACSDP5Y2024", "Illinois", "Total population", "estimate"),
    ("male_population", "ACSDP5Y2024", "Illinois", "Male", "estimate"),
    ("female_population", "ACSDP5Y2024", "Illinois", "Female", "estimate"),
    ("median_age", "ACSDP5Y2024", "Illinois", "Median age (years)", "estimate"),
    ("under_18_population", "ACSDP5Y2024", "Illinois", "Under 18 years", "estimate"),
    ("population_18_plus", "ACSDP5Y2024", "Illinois", "18 years and over", "estimate"),
    ("population_65_plus", "ACSDP5Y2024", "Illinois", "65 years and over", "estimate"),
    ("white_alone_population", "ACSDP5Y2024", "Illinois", "White alone", "estimate"),
    ("black_african_american_population", "ACSDP5Y2024", "Illinois", "Black or African American", "estimate"),
    ("asian_population", "ACSDP5Y2024", "Illinois", "Asian", "estimate"),
    ("hispanic_latino_population", "ACSDP5Y2024", "Illinois", "Hispanic or Latino (of any race)", "estimate"),
    ("total_housing_units", "ACSDP5Y2024", "Illinois", "Total housing units", "estimate"),
    ("households", "ACSST5Y2024", "Number", "Households", "estimate"),
    ("median_household_income", "ACSST5Y2024", "Median income (dollars)", "Households", "estimate"),
    ("mean_household_income", "ACSST5Y2024", "Mean income (dollars)", "All households", "estimate"),
    ("population_25_plus", "ACSST5Y2024", "Total", "Population 25 years and over", "estimate"),
    ("education_less_than_9th_grade_pct", "ACSST5Y2024", "Percent", "Less than 9th grade", "estimate"),
    ("education_9th_to_12th_no_diploma_pct", "ACSST5Y2024", "Percent", "9th to 12th grade, no diploma", "estimate"),
    ("education_high_school_pct", "ACSST5Y2024", "Percent", "High school graduate (includes equivalency)", "estimate"),
    ("education_some_college_associate_pct", "ACSST5Y2024", "Percent", "Some college or associate's degree", "estimate"),
    ("education_bachelors_or_higher_pct", "ACSST5Y2024", "Percent", "Bachelor's degree or higher", "estimate"),
]


def extract_acs_context(
    long_path: Path,
    year: int = 2024,
    geography: str = "Illinois",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Extract one compact Illinois profile and a matching compact long table."""
    if not long_path.is_file():
        raise FileNotFoundError(f"ACS long dataset does not exist: {long_path}")

    long = pd.read_csv(long_path)
    required = {"year", "geography", "table_id", "category", "label", "measure",
                "value", "numeric_value", "source_file"}
    missing = required.difference(long.columns)
    if missing:
        raise ValueError(
            f"ACS long dataset is missing required columns: "
            f"{', '.join(sorted(missing))}"
        )

    geographic = long.loc[
        long["year"].eq(year)
        & long["geography"].astype("string").str.casefold().eq(
            geography.casefold()
        )
    ].copy()
    if geographic.empty:
        raise ValueError(
            f"No ACS records found for geography={geography}, year={year}."
        )

    profile_values: dict[str, object] = {
        "year": year,
        "geography": geography,
    }
    context_rows: list[dict[str, object]] = []
    for field_name, table_id, category, label, measure in CONTEXT_FIELDS:
        matches = geographic.loc[
            geographic["table_id"].astype("string").str.upper().eq(table_id.upper())
            & geographic["category"].astype("string").str.strip().eq(category)
            & geographic["label"].astype("string").str.strip().eq(label)
            & geographic["measure"].astype("string").str.strip().str.casefold().eq(
                measure.casefold()
            )
        ].copy()
        matches = matches.loc[matches["numeric_value"].notna()]
        if matches.empty:
            raise ValueError(
                f"Could not find ACS context value: "
                f"table={table_id}, category={category}, label={label}, "
                f"measure={measure}"
            )
        row = matches.iloc[0]
        numeric_value = row["numeric_value"]
        profile_values[field_name] = numeric_value
        context_rows.append({
            "year": year,
            "geography": geography,
            "variable": field_name,
            "table_id": table_id,
            "category": category,
            "label": label,
            "measure": measure,
            "value": row["value"],
            "numeric_value": numeric_value,
            "source_file": row["source_file"],
        })

    profile = pd.DataFrame([profile_values])
    context_long = pd.DataFrame.from_records(
        context_rows,
        columns=[
            "year",
            "geography",
            "variable",
            "table_id",
            "category",
            "label",
            "measure",
            "value",
            "numeric_value",
            "source_file",
        ],
    )
    return profile, context_long


def write_acs_context(
    long_path: Path,
    wide_output: Path,
    long_output: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Write one wide row and one compact long table for Illinois ACS context."""
    profile, context_long = extract_acs_context(long_path)
    wide_output.parent.mkdir(parents=True, exist_ok=True)
    long_output.parent.mkdir(parents=True, exist_ok=True)
    profile.to_csv(wide_output, index=False)
    context_long.to_csv(long_output, index=False)
    return profile, context_long


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract a compact Illinois ACS contextual profile."
    )
    parser.add_argument(
        "--long",
        type=Path,
        default=Path("data/processed/acs_illinois_long.csv"),
    )
    parser.add_argument(
        "--wide-output",
        type=Path,
        default=Path("data/processed/acs_illinois_context_profile.csv"),
    )
    parser.add_argument(
        "--long-output",
        type=Path,
        default=Path("data/processed/acs_illinois_context_long.csv"),
    )
    args = parser.parse_args()

    profile, context_long = write_acs_context(
        args.long,
        args.wide_output,
        args.long_output,
    )
    print(
        f"Saved one Illinois ACS profile ({len(profile.columns)} columns) to "
        f"{args.wide_output}"
    )
    print(
        f"Saved {len(context_long)} compact context variables to {args.long_output}"
    )


if __name__ == "__main__":
    main()
