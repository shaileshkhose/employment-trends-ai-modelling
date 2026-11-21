"""Audit SOC taxonomy consistency and standardize titles for trend ranking."""

import argparse
import re
from pathlib import Path

import pandas as pd


def normalize_title(title: object) -> str:
    """Normalize title casing and punctuation for taxonomy-change comparison."""
    if title is None or pd.isna(title):
        return ""
    return re.sub(r"[^a-z0-9]+", " ", str(title).lower()).strip()


def create_taxonomy_tables(
    merged_path: Path,
    minimum_observed_years: int = 10,
    minimum_coverage_ratio: float = 0.75,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Create latest-title, title-consistency, and trend-ready tables."""
    if not merged_path.is_file():
        raise FileNotFoundError(f"Merged dataset does not exist: {merged_path}")

    data = pd.read_csv(merged_path, low_memory=False)
    required = {"year", "occ_code", "soc_code", "occ_title"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(
            f"Merged dataset is missing required taxonomy columns: "
            f"{', '.join(sorted(missing))}"
        )

    data["year"] = pd.to_numeric(data["year"], errors="coerce")
    data["soc_code"] = data["soc_code"].astype("string").str.strip()
    data["occ_code"] = data["occ_code"].astype("string").str.strip()
    data["occ_title"] = data["occ_title"].astype("string").str.strip()

    titled = data.dropna(subset=["soc_code", "occ_title"]).copy()
    if titled.empty:
        raise ValueError("No SOC/title records were available.")

    titled["normalized_title"] = titled["occ_title"].map(normalize_title)
    audit_rows = []
    latest_rows = []

    for soc_code, records in titled.groupby("soc_code", sort=True):
        records = records.dropna(subset=["year"]).sort_values("year")
        raw_titles = records["occ_title"].dropna().drop_duplicates()
        normalized_titles = records["normalized_title"].replace("", pd.NA).dropna().drop_duplicates()

        latest_record = records.loc[
            records["year"].eq(records["year"].max())
        ].dropna(subset=["occ_title"])
        if latest_record.empty:
            continue
        latest_title = str(latest_record.iloc[-1]["occ_title"])
        latest_year = int(latest_record.iloc[-1]["year"])

        title_changes = int(len(normalized_titles) > 1)
        distinct_occ_codes = int(records["occ_code"].dropna().nunique())
        latest_rows.append({
            "soc_code": soc_code,
            "latest_title": latest_title,
            "latest_title_year": latest_year,
            "raw_title_variant_count": int(raw_titles.nunique()),
            "normalized_title_variant_count": int(normalized_titles.nunique()),
            "distinct_occ_code_count": distinct_occ_codes,
            "title_changed": title_changes,
        })

        first_year = int(records["year"].min())
        last_year = int(records["year"].max())
        observed_years = int(records["year"].nunique())
        year_span = last_year - first_year
        coverage_ratio = (
            observed_years / (year_span + 1)
            if year_span >= 0
            else 0.0
        )
        audit_rows.append({
            "soc_code": soc_code,
            "latest_title": latest_title,
            "first_title_year": first_year,
            "last_title_year": last_year,
            "observed_title_years": observed_years,
            "raw_title_variant_count": int(raw_titles.nunique()),
            "normalized_title_variant_count": int(normalized_titles.nunique()),
            "title_changed_normalized": title_changes,
            "distinct_occ_code_count": distinct_occ_codes,
            "coverage_ratio": coverage_ratio,
            "trend_ready": int(
                title_changes == 0
                and observed_years >= minimum_observed_years
                and coverage_ratio >= minimum_coverage_ratio
            ),
        })

    latest = pd.DataFrame(latest_rows).sort_values("soc_code").reset_index(drop=True)
    audit = pd.DataFrame(audit_rows).sort_values(
        ["trend_ready", "normalized_title_variant_count", "soc_code"],
        ascending=[False, True, True],
    ).reset_index(drop=True)

    employment_column = (
        "employment" if "employment" in data.columns
        else "tot_emp" if "tot_emp" in data.columns
        else None
    )
    if employment_column is None:
        trend_ready = data.loc[
            data["soc_code"].isin(
                audit.loc[audit["trend_ready"].eq(1), "soc_code"]
            )
        ].copy()
    else:
        data["employment"] = pd.to_numeric(
            data[employment_column], errors="coerce"
        )
        trend_ready = data.loc[
            data["soc_code"].isin(
                audit.loc[audit["trend_ready"].eq(1), "soc_code"]
            )
            & data["employment"].gt(0)
        ].copy()

    trend_ready = trend_ready.merge(
        latest[["soc_code", "latest_title", "latest_title_year"]],
        on="soc_code",
        how="left",
        validate="many_to_one",
    )
    trend_ready["occupation_title"] = trend_ready["latest_title"]
    trend_ready = trend_ready.drop(
        columns=["latest_title"],
        errors="ignore",
    )
    trend_ready = trend_ready.sort_values(["year", "soc_code"]).reset_index(drop=True)
    if "employment" not in trend_ready and employment_column is not None:
        trend_ready["employment"] = trend_ready[employment_column]

    return latest, audit, trend_ready


def write_taxonomy_tables(
    merged_path: Path,
    output_dir: Path,
    minimum_observed_years: int = 10,
    minimum_coverage_ratio: float = 0.75,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Write latest-title, consistency-audit, and trend-ready tables."""
    latest, audit, trend_ready = create_taxonomy_tables(
        merged_path,
        minimum_observed_years=minimum_observed_years,
        minimum_coverage_ratio=minimum_coverage_ratio,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    latest_path = output_dir / "soc_latest_titles.csv"
    audit_path = output_dir / "soc_title_consistency_audit.csv"
    trend_path = output_dir / "consistent_occupation_year_1999_2025.csv"
    latest.to_csv(latest_path, index=False)
    audit.to_csv(audit_path, index=False)
    trend_ready.to_csv(trend_path, index=False)
    return latest, audit, trend_ready


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit SOC titles and create a consistent trend-ready dataset."
    )
    parser.add_argument(
        "--merged",
        type=Path,
        default=Path("data/processed/bls_onet_acs_merged.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed"),
    )
    parser.add_argument("--minimum-observed-years", type=int, default=10)
    parser.add_argument("--minimum-coverage-ratio", type=float, default=0.75)
    args = parser.parse_args()

    latest, audit, trend_ready = write_taxonomy_tables(
        args.merged,
        args.output,
        minimum_observed_years=args.minimum_observed_years,
        minimum_coverage_ratio=args.minimum_coverage_ratio,
    )
    print(
        f"Latest-title crosswalk: {len(latest):,} SOC codes"
    )
    print(
        f"Trend-ready SOC codes: "
        f"{int(audit['trend_ready'].sum()):,}; rows: {len(trend_ready):,}"
    )


if __name__ == "__main__":
    main()
