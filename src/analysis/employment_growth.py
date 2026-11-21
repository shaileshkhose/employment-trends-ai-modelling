"""Coverage-aware employment growth metrics for occupation-level analysis."""

import argparse
from pathlib import Path

import pandas as pd


def calculate_employment_growth(
    occupation_year_path: Path,
    minimum_observed_years: int = 10,
    minimum_coverage_ratio: float = 0.75,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calculate annual percentage changes and coverage-aware occupation CAGR."""
    if not occupation_year_path.is_file():
        raise FileNotFoundError(
            f"Occupation-year dataset does not exist: {occupation_year_path}"
        )
    if minimum_observed_years < 2:
        raise ValueError("minimum_observed_years must be at least 2.")
    if not 0 < minimum_coverage_ratio <= 1:
        raise ValueError("minimum_coverage_ratio must be in the interval (0, 1].")

    data = pd.read_csv(occupation_year_path)
    required = {
        "year",
        "soc_code",
        "occupation_title",
        "employment",
    }
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(
            f"Occupation-year dataset is missing required columns: "
            f"{', '.join(sorted(missing))}"
        )

    data = data.copy()
    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data["employment"] = pd.to_numeric(data["employment"], errors="coerce")
    data = data.dropna(subset=["year", "soc_code", "employment"])
    data["year"] = data["year"].astype(int)
    data = data.loc[data["employment"] > 0].copy()

    if data.empty:
        raise ValueError("No positive employment observations were available.")

    annual_rows = []
    summary_rows = []
    for soc_code, occupation in data.groupby("soc_code", sort=True):
        occupation = occupation.sort_values("year")
        occupation = occupation.drop_duplicates("year", keep="last")
        observed_years = occupation["year"].nunique()
        first_year = int(occupation["year"].min())
        last_year = int(occupation["year"].max())
        year_span = last_year - first_year
        coverage_ratio = (
            observed_years / (year_span + 1)
            if year_span >= 0
            else 0.0
        )

        if (
            observed_years < minimum_observed_years
            or coverage_ratio < minimum_coverage_ratio
        ):
            continue

        title_rows = occupation["occupation_title"].dropna()
        title = str(title_rows.iloc[-1]) if not title_rows.empty else str(soc_code)
        first_employment = float(occupation.iloc[0]["employment"])
        last_employment = float(occupation.iloc[-1]["employment"])
        cagr = (
            (last_employment / first_employment) ** (1 / year_span) - 1
            if year_span > 0
            else pd.NA
        )

        summary_rows.append({
            "soc_code": soc_code,
            "occupation_title": title,
            "observed_years": observed_years,
            "first_year": first_year,
            "last_year": last_year,
            "year_span": year_span,
            "coverage_ratio": coverage_ratio,
            "first_employment": first_employment,
            "last_employment": last_employment,
            "cagr": float(cagr) if pd.notna(cagr) else pd.NA,
            "cagr_pct": float(cagr * 100) if pd.notna(cagr) else pd.NA,
        })

        prior = occupation.iloc[:-1].copy()
        following = occupation.iloc[1:].copy()
        for _, previous_row in prior.iterrows():
            current = following.loc[
                following["year"] == previous_row["year"] + 1
            ]
            if current.empty:
                continue
            current_row = current.iloc[0]
            previous_employment = float(previous_row["employment"])
            current_employment = float(current_row["employment"])
            if previous_employment <= 0:
                continue
            annual_rows.append({
                "year": int(current_row["year"]),
                "soc_code": soc_code,
                "occupation_title": title,
                "previous_year": int(previous_row["year"]),
                "previous_employment": previous_employment,
                "employment": current_employment,
                "annual_pct_change": (
                    (current_employment - previous_employment)
                    / previous_employment
                    * 100
                ),
            })

    summary = pd.DataFrame(summary_rows)
    annual = pd.DataFrame(annual_rows)
    if not summary.empty:
        summary = summary.sort_values(
            ["cagr_pct", "soc_code"],
            ascending=[False, True],
        ).reset_index(drop=True)
    if not annual.empty:
        annual = annual.sort_values(["year", "soc_code"]).reset_index(drop=True)
    return annual, summary


def write_employment_growth(
    occupation_year_path: Path,
    annual_output: Path,
    summary_output: Path,
    minimum_observed_years: int = 10,
    minimum_coverage_ratio: float = 0.75,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Write annual change and occupation summary tables."""
    annual, summary = calculate_employment_growth(
        occupation_year_path,
        minimum_observed_years=minimum_observed_years,
        minimum_coverage_ratio=minimum_coverage_ratio,
    )
    annual_output.parent.mkdir(parents=True, exist_ok=True)
    summary_output.parent.mkdir(parents=True, exist_ok=True)
    annual.to_csv(annual_output, index=False)
    summary.to_csv(summary_output, index=False)
    return annual, summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate coverage-aware annual employment growth and CAGR."
    )
    parser.add_argument(
        "--occupation-year",
        type=Path,
        default=Path("data/processed/occupation_year_1999_2025.csv"),
    )
    parser.add_argument(
        "--annual-output",
        type=Path,
        default=Path("data/processed/employment_annual_pct_change.csv"),
    )
    parser.add_argument(
        "--summary-output",
        type=Path,
        default=Path("data/processed/employment_growth_summary.csv"),
    )
    parser.add_argument("--minimum-observed-years", type=int, default=10)
    parser.add_argument("--minimum-coverage-ratio", type=float, default=0.75)
    args = parser.parse_args()

    annual, summary = write_employment_growth(
        args.occupation_year,
        args.annual_output,
        args.summary_output,
        minimum_observed_years=args.minimum_observed_years,
        minimum_coverage_ratio=args.minimum_coverage_ratio,
    )
    print(
        f"Saved {len(annual):,} consecutive annual occupation changes to "
        f"{args.annual_output}"
    )
    print(
        f"Saved {len(summary):,} coverage-qualified occupation summaries to "
        f"{args.summary_output}"
    )


if __name__ == "__main__":
    main()
