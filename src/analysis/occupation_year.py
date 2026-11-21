"""Create a narrow occupation-year table for BLS and O*NET analysis."""

import argparse
from pathlib import Path

import pandas as pd


SELECTED_ONET_FEATURES = [
    "onet_essential_skills__2_a_1_a_reading_comprehension__lv",
    "onet_essential_skills__2_a_1_c_writing__lv",
    "onet_essential_skills__2_a_2_a_critical_thinking__lv",
    "onet_essential_skills__2_a_2_b_active_learning__lv",
    "onet_essential_skills__2_a_1_e_mathematics__lv",
    "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv",
    "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
    "onet_work_activities__4_a_2_b_1_making_decisions_and_solving_problems__lv",
]


def create_occupation_year_dataset(
    merged_path: Path,
    start_year: int = 1999,
    end_year: int = 2025,
) -> pd.DataFrame:
    """Return one row per occupation-year with BLS measures and selected O*NET features."""
    if not merged_path.is_file():
        raise FileNotFoundError(f"Merged dataset does not exist: {merged_path}")

    data = pd.read_csv(merged_path, low_memory=False)
    if "occ_title" in data.columns and "soc_code" in data.columns:
        title_source = data.dropna(subset=["soc_code", "occ_title"]).copy()
        title_source["year"] = pd.to_numeric(title_source["year"], errors="coerce")
        title_source = title_source.dropna(subset=["year"]).sort_values(
            ["soc_code", "year"]
        )
        latest_titles = (
            title_source.groupby("soc_code", as_index=False)
            .tail(1)[["soc_code", "occ_title"]]
            .rename(columns={"occ_title": "latest_occupation_title"})
        )
        data = data.merge(
            latest_titles,
            on="soc_code",
            how="left",
            validate="many_to_one",
        )
        data["occ_title"] = data["latest_occupation_title"].fillna(data["occ_title"])
        data = data.drop(columns="latest_occupation_title")
    required_base = {
        "year",
        "occ_code",
        "occ_title",
        "soc_code",
    }
    missing = required_base.difference(data.columns)
    if missing:
        raise ValueError(
            "Merged dataset is missing required occupation-year columns: "
            f"{', '.join(sorted(missing))}"
        )
    legacy_bls = {"tot_emp", "a_mean", "a_median"}
    standardized_bls = {"employment", "mean_wage", "median_wage"}
    if standardized_bls.issubset(data.columns):
        source_bls = {
            "employment": "employment",
            "mean_wage": "mean_wage",
            "median_wage": "median_wage",
        }
    elif legacy_bls.issubset(data.columns):
        source_bls = {
            "tot_emp": "employment",
            "a_mean": "mean_wage",
            "a_median": "median_wage",
        }
    else:
        raise ValueError(
            "Merged dataset has neither standardized BLS fields "
            "(employment, mean_wage, median_wage) nor legacy fields "
            "(tot_emp, a_mean, a_median)."
        )

    available_features = [
        column for column in SELECTED_ONET_FEATURES if column in data.columns
    ]
    if not available_features:
        raise ValueError("No selected O*NET features were found in the merged dataset.")

    soc_code = data["soc_code"].astype("string").str.strip()
    occ_code = data["occ_code"].astype("string").str.strip()
    detailed = (
        soc_code.str.match(r"^\d{2}-\d{4}$", na=False)
        & soc_code.notna()
        & occ_code.eq(soc_code)
        & ~soc_code.str.endswith("-0000", na=False)
        & data["year"].between(start_year, end_year)
    )
    result = data.loc[detailed, [
        "year",
        "soc_code",
        "occ_title",
        *source_bls,
        *available_features,
    ]].copy()

    result = result.rename(columns={
        "tot_emp": "employment",
        "a_mean": "mean_wage",
        "a_median": "median_wage",
        "employment": "employment",
        "mean_wage": "mean_wage",
        "median_wage": "median_wage",
        "occ_title": "occupation_title",
    })
    for column in ("employment", "mean_wage", "median_wage", *available_features):
        result[column] = pd.to_numeric(result[column], errors="coerce")

    if result.empty:
        raise ValueError("No occupation-year rows remained after filtering.")

    result = result.sort_values(["year", "soc_code"]).reset_index(drop=True)
    duplicate_keys = result.duplicated(["year", "soc_code"], keep=False)
    if duplicate_keys.any():
        examples = (
            result.loc[duplicate_keys, ["year", "soc_code", "occupation_title"]]
            .drop_duplicates()
            .head(5)
            .to_dict("records")
        )
        raise ValueError(
            f"Occupation-year data has duplicate year/SOC keys: {examples}"
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the occupation-year BLS/O*NET analytical table."
    )
    parser.add_argument(
        "--merged",
        type=Path,
        default=Path("data/processed/bls_onet_merged.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/occupation_year_1999_2025.csv"),
    )
    parser.add_argument("--start-year", type=int, default=1999)
    parser.add_argument("--end-year", type=int, default=2025)
    args = parser.parse_args()

    data = create_occupation_year_dataset(
        args.merged,
        start_year=args.start_year,
        end_year=args.end_year,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(args.output, index=False)
    print(
        f"Saved {len(data):,} occupation-year rows and {len(data.columns):,} "
        f"columns to {args.output}"
    )


if __name__ == "__main__":
    main()
