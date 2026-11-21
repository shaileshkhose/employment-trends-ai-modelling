"""Formal data-quality reporting for source and analytical datasets."""

import argparse
import json
import re
from pathlib import Path

import pandas as pd


def _json_safe(value: object) -> object:
    if hasattr(value, "item"):
        return value.item()
    return value


def calculate_data_quality(
    data: pd.DataFrame,
    dataset_name: str,
) -> dict[str, object]:
    """Return a formal, reproducible data-quality summary."""
    if data.empty:
        raise ValueError(f"{dataset_name} contains no rows.")
    if "year" not in data.columns:
        raise ValueError(f"{dataset_name} is missing required 'year' column.")

    exact_duplicate_rows = int(data.duplicated(keep=False).sum())
    duplicate_year_occ_rows = (
        int(data.duplicated(["year", "occ_code"], keep=False).sum())
        if {"year", "occ_code"}.issubset(data.columns)
        else None
    )
    duplicate_year_soc_rows = (
        int(data.duplicated(["year", "soc_code"], keep=False).sum())
        if {"year", "soc_code"}.issubset(data.columns)
        else None
    )

    if "soc_code" in data.columns:
        soc = data["soc_code"].astype("string").str.strip()
        soc_missing = int(soc.isna().sum())
        valid_soc = soc.str.match(r"^\d{2}-\d{4}$", na=False)
        invalid_soc = int((soc.notna() & ~valid_soc).sum())
        empty_soc = int(soc.isna().sum())
    else:
        soc_missing = len(data)
        invalid_soc = len(data)
        empty_soc = len(data)

    if "occ_code" in data.columns:
        occ = data["occ_code"].astype("string").str.strip()
        invalid_occ_format = int(
            (occ.notna() & ~occ.str.match(r"^(?:\d{2}-\d{4}|[0-9]{5})$", na=False)).sum()
        )
    else:
        invalid_occ_format = None

    exact_soc_match = (
        int(
            data["occ_code"].astype("string").str.strip()
            .eq(data["soc_code"].astype("string").str.strip())
            .sum()
        )
        if {"occ_code", "soc_code"}.issubset(data.columns)
        else None
    )

    onet_columns = [
        column for column in data.columns if str(column).startswith("onet_")
    ]
    if "onet_title" in data.columns:
        onet_matched_rows = int(data["onet_title"].notna().sum())
    elif onet_columns:
        onet_matched_rows = int(
            data[onet_columns].notna().any(axis=1).sum()
        )
    else:
        onet_matched_rows = None

    acs_columns = [
        column for column in data.columns if str(column).startswith("acs_")
    ]
    acs_empty = sum(
        int(data[column].notna().sum()) == 0 for column in acs_columns
    )
    acs_populated = len(acs_columns) - acs_empty
    acs_possible_cells = len(data) * acs_populated
    acs_populated_cells = sum(
        int(data[column].notna().sum()) for column in acs_columns
    )
    acs_coverage_pct = (
        acs_populated_cells / acs_possible_cells * 100
        if acs_possible_cells
        else 0.0
    )
    acs_constant_columns = sum(
        int(data[column].dropna().nunique()) <= 1
        for column in acs_columns
        if int(data[column].notna().sum()) > 0
    )

    by_year = data.groupby("year", dropna=False).agg(
        rows=("year", "size")
    )
    if "soc_code" in data.columns:
        soc_by_year = data.groupby("year")["soc_code"].agg(
            soc_matched="count"
        )
        by_year = by_year.join(soc_by_year)
    else:
        by_year["soc_matched"] = 0
    by_year["soc_missing"] = by_year["rows"] - by_year["soc_matched"]
    by_year["soc_missing_pct"] = (
        by_year["soc_missing"] / by_year["rows"] * 100
    ).round(2)

    if onet_matched_rows is not None:
        if "onet_title" in data.columns:
            onet_by_year = data.groupby("year")["onet_title"].agg(
                onet_matched=lambda values: int(values.notna().sum())
            )
        else:
            onet_by_year = data.groupby("year").apply(
                lambda frame: int(frame[onet_columns].notna().any(axis=1).sum())
            ).rename("onet_matched")
        by_year = by_year.join(onet_by_year)
        by_year["onet_coverage_pct"] = (
            by_year["onet_matched"] / by_year["rows"] * 100
        ).round(2)

    column_quality = []
    for column in data.columns:
        missing = int(data[column].isna().sum())
        populated = int(len(data) - missing)
        unique = int(data[column].nunique(dropna=True))
        column_quality.append({
            "column": str(column),
            "missing": missing,
            "missing_pct": round(missing / len(data) * 100, 4),
            "populated": populated,
            "unique_non_null": unique,
        })

    return {
        "dataset_name": dataset_name,
        "rows": int(len(data)),
        "columns": int(len(data.columns)),
        "year_min": int(data["year"].min()),
        "year_max": int(data["year"].max()),
        "years_covered": int(data["year"].nunique()),
        "total_missing_values": int(data.isna().sum().sum()),
        "missing_cells_pct": round(
            data.isna().sum().sum() / (len(data) * len(data.columns)) * 100,
            4,
        ),
        "exact_duplicate_rows": exact_duplicate_rows,
        "duplicate_year_occ_rows": duplicate_year_occ_rows,
        "duplicate_year_soc_rows": duplicate_year_soc_rows,
        "soc_missing": soc_missing,
        "soc_missing_pct": round(soc_missing / len(data) * 100, 4),
        "invalid_soc_format": invalid_soc,
        "empty_soc_values": empty_soc,
        "invalid_occ_format": invalid_occ_format,
        "exact_soc_matches": exact_soc_match,
        "onet_feature_columns": len(onet_columns),
        "onet_matched_rows": onet_matched_rows,
        "onet_matched_pct": (
            round(onet_matched_rows / len(data) * 100, 4)
            if onet_matched_rows is not None
            else None
        ),
        "acs_feature_columns": len(acs_columns),
        "acs_empty_columns": acs_empty,
        "acs_populated_columns": acs_populated,
        "acs_populated_cells": acs_populated_cells,
        "acs_variable_coverage_pct": round(acs_coverage_pct, 4),
        "acs_constant_populated_columns": acs_constant_columns,
        "by_year": by_year.reset_index().to_dict("records"),
        "column_quality": column_quality,
    }


def write_data_quality_report(
    data: pd.DataFrame,
    dataset_name: str,
    output_dir: Path,
) -> tuple[Path, Path, Path]:
    """Write Markdown, JSON, and CSV data-quality outputs."""
    quality = calculate_data_quality(data, dataset_name)
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(
        r"[^a-z0-9]+",
        "_",
        dataset_name.lower().replace("*", ""),
    ).strip("_")

    json_path = output_dir / f"{safe_name}_quality.json"
    json_path.write_text(
        json.dumps(quality, indent=2, default=_json_safe),
        encoding="utf-8",
    )

    column_path = output_dir / f"{safe_name}_column_quality.csv"
    pd.DataFrame(quality["column_quality"]).to_csv(column_path, index=False)

    md_path = output_dir / f"{safe_name}_quality.md"
    duplicate_occ_text = (
        f"{quality['duplicate_year_occ_rows']:,}"
        if quality["duplicate_year_occ_rows"] is not None
        else "N/A (occ_code not in dataset)"
    )
    duplicate_soc_text = (
        f"{quality['duplicate_year_soc_rows']:,}"
        if quality["duplicate_year_soc_rows"] is not None
        else "N/A (soc_code not in dataset)"
    )
    invalid_occ_text = (
        f"{quality['invalid_occ_format']:,}"
        if quality["invalid_occ_format"] is not None
        else "N/A (occ_code not in dataset)"
    )
    exact_soc_text = (
        f"{quality['exact_soc_matches']:,}"
        if quality["exact_soc_matches"] is not None
        else "N/A (occ_code/soc_code not in dataset)"
    )
    lines = [
        f"# Formal data-quality report: {dataset_name}",
        "",
        "## Dataset dimensions",
        "",
        f"- Rows: {quality['rows']:,}",
        f"- Columns: {quality['columns']:,}",
        f"- Years covered: {quality['year_min']}–{quality['year_max']} "
        f"({quality['years_covered']} years)",
        "",
        "## Missing values",
        "",
        f"- Missing cells: {quality['total_missing_values']:,}",
        f"- Missing-cell percentage: {quality['missing_cells_pct']:.4f}%",
        "",
        "## Duplicate checks",
        "",
        f"- Exact duplicate rows: {quality['exact_duplicate_rows']:,}",
        f"- Duplicate `year + occ_code` rows: {duplicate_occ_text}",
        f"- Duplicate `year + soc_code` rows: {duplicate_soc_text}",
        "",
        "## SOC code quality",
        "",
        f"- Missing SOC values: {quality['soc_missing']:,} "
        f"({quality['soc_missing_pct']:.4f}%)",
        f"- Invalid SOC format values: {quality['invalid_soc_format']:,}",
        f"- Empty SOC values: {quality['empty_soc_values']:,}",
        f"- Invalid occupation-code format values: {invalid_occ_text}",
        f"- Exact occupation/SOC matches: {exact_soc_text}",
        "",
        "## O*NET merge coverage",
        "",
        f"- O*NET feature columns: {quality['onet_feature_columns']:,}",
    ]
    if quality["onet_matched_rows"] is not None:
        lines.append(
            f"- O*NET-matched rows: {quality['onet_matched_rows']:,} "
            f"({quality['onet_matched_pct']:.4f}%)"
        )
    else:
        lines.append("- No O*NET indicator columns were available.")

    lines.extend([
        "",
        "## ACS variable coverage",
        "",
        f"- ACS feature columns: {quality['acs_feature_columns']:,}",
        f"- Entirely empty ACS columns: {quality['acs_empty_columns']:,}",
        f"- Populated ACS columns: {quality['acs_populated_columns']:,}",
        f"- Populated ACS cells: {quality['acs_populated_cells']:,}",
        f"- Populated ACS variable/cell coverage: "
        f"{quality['acs_variable_coverage_pct']:.4f}%",
        f"- Populated ACS columns with one unique value: "
        f"{quality['acs_constant_populated_columns']:,}",
        "",
        "ACS is a statewide Illinois 2024 context and is not occupation-specific.",
        "",
        "## SOC and O*NET coverage by year",
        "",
    ])
    headers = "| Year | Rows | SOC matched | SOC missing | SOC missing %"
    separator = "|---:|---:|---:|---:|---:"
    if any("onet_matched" in str(row) for row in quality["by_year"]):
        headers += " | O*NET matched | O*NET coverage %"
        separator += "|---:|---:"
    headers += " |"
    separator += "|"
    lines.extend([headers, separator])

    for row in quality["by_year"]:
        line = (
            f"| {row['year']} | {row['rows']:,} | {row['soc_matched']:,} | "
            f"{row['soc_missing']:,} | {row['soc_missing_pct']:.2f}%"
        )
        if "onet_matched" in row:
            line += f" | {row['onet_matched']:,} | {row['onet_coverage_pct']:.2f}%"
        line += " |"
        lines.append(line)

    lines.extend([
        "",
        "## Interpretation",
        "",
        "- 1997–1998 use legacy occupation codes and are not directly compatible "
        "with current O*NET SOC keys.",
        "- The 1999–2025 analytical cohort is the defensible occupation-level period.",
        "- ACS values are sparse, repeated statewide constants and should not be used "
        "as occupation-level predictors.",
        "",
        "Full per-column missingness and uniqueness results are in "
        f"`{column_path.name}`.",
        "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return md_path, json_path, column_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create formal data-quality reports for merged and analytical datasets."
    )
    parser.add_argument(
        "--merged",
        type=Path,
        default=Path("data/processed/bls_onet_acs_merged.csv"),
    )
    parser.add_argument(
        "--analytical",
        type=Path,
        default=Path("data/processed/bls_onet_analytical_1999_2025.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/data_quality"),
    )
    args = parser.parse_args()

    for path, name in (
        (args.merged, "BLS O*NET ACS merged"),
        (args.analytical, "BLS O*NET analytical 1999 2025"),
    ):
        if not path.is_file():
            raise FileNotFoundError(f"Dataset does not exist: {path}")
        data = pd.read_csv(path, low_memory=False)
        outputs = write_data_quality_report(data, name, args.output)
        print(f"{name}:")
        for output in outputs:
            print(f"  {output}")


if __name__ == "__main__":
    main()
