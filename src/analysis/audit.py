"""Audit the merged BLS, O*NET, and ACS dataset without changing source data."""

from pathlib import Path
import json
import numbers

import pandas as pd


def audit_merged_dataset(data: pd.DataFrame) -> dict[str, object]:
    """Calculate source-structure, key, coverage, and missing-value indicators."""
    if "year" not in data.columns:
        raise ValueError("Merged dataset is missing the 'year' column.")

    soc_missing = int(data["soc_code"].isna().sum()) if "soc_code" in data else len(data)
    soc_missing_pct = soc_missing / len(data) * 100 if len(data) else 0.0
    duplicate_year_occ = (
        int(data.duplicated(["year", "occ_code"]).sum())
        if {"year", "occ_code"}.issubset(data.columns)
        else None
    )
    duplicate_year_soc = (
        int(data.duplicated(["year", "soc_code"]).sum())
        if {"year", "soc_code"}.issubset(data.columns)
        else None
    )

    exact_soc = (
        int(
            data["occ_code"].astype("string").str.strip()
            .eq(data["soc_code"].astype("string").str.strip())
            .sum()
        )
        if {"occ_code", "soc_code"}.issubset(data.columns)
        else 0
    )

    if "soc_code" in data.columns:
        by_year = data.groupby("year").agg(
            rows=("year", "size"),
            soc_matched=("soc_code", "count"),
        )
    else:
        by_year = data.groupby("year").agg(
            rows=("year", "size"),
            soc_matched=("year", "size"),
        )
    by_year["soc_missing"] = by_year["rows"] - by_year["soc_matched"]
    by_year["soc_missing_pct"] = (
        by_year["soc_missing"] / by_year["rows"] * 100
    ).round(2)

    missing_columns = (
        data.isna().mean().mul(100).sort_values(ascending=False)
        .where(lambda values: values >= 5)
        .dropna()
        .round(2)
        .to_dict()
    )

    acs_columns = [column for column in data.columns if column.startswith("acs_")]
    acs_empty = sum(
        data[column].notna().sum() == 0 for column in acs_columns
    )
    acs_populated = sum(
        data[column].notna().sum() > 0 for column in acs_columns
    )
    acs_population = sum(
        data[column].notna().sum() for column in acs_columns
        if data[column].notna().sum() > 0
    )
    acs_occupancy_pct = (
        acs_population / (len(data) * acs_populated)
        if len(data) and acs_populated
        else 0.0
    )
    acs_constant_columns = sum(
        data[column].dropna().nunique() <= 1
        for column in acs_columns
        if data[column].notna().sum() > 0
    )

    return {
        "rows": int(len(data)),
        "columns": int(len(data.columns)),
        "year_min": int(data["year"].min()),
        "year_max": int(data["year"].max()),
        "year_count": int(data["year"].nunique()),
        "soc_missing_rows": soc_missing,
        "soc_missing_pct": round(soc_missing_pct, 2),
        "duplicate_year_occ_rows": duplicate_year_occ,
        "duplicate_year_soc_rows": duplicate_year_soc,
        "exact_occupation_soc_rows": exact_soc,
        "onet_columns": int(sum(column.startswith("onet_") for column in data.columns)),
        "acs_columns": int(sum(column.startswith("acs_") for column in data.columns)),
        "acs_empty_columns": acs_empty,
        "acs_populated_columns": acs_populated,
        "acs_variable_population_pct": round(acs_occupancy_pct * 100, 2),
        "acs_constant_populated_columns": acs_constant_columns,
        "missing_columns_5pct_or_more": missing_columns,
        "by_year": by_year.reset_index().to_dict("records"),
    }


def write_audit(data: pd.DataFrame, output_dir: Path) -> tuple[Path, Path]:
    """Write machine-readable JSON and human-readable Markdown audit reports."""
    audit = audit_merged_dataset(data)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "merged_audit.json"
    json_path.write_text(
        json.dumps(
            audit,
            indent=2,
            default=lambda value: (
                int(value)
                if isinstance(value, numbers.Integral)
                else float(value)
                if isinstance(value, numbers.Real)
                else str(value)
            ),
        ),
        encoding="utf-8",
    )

    md_path = output_dir / "merged_audit.md"
    lines = [
        "# Merged dataset audit",
        "",
        "## Scope and structure",
        "",
        f"- Rows: {audit['rows']:,}",
        f"- Columns: {audit['columns']:,}",
        f"- Years: {audit['year_min']}–{audit['year_max']} "
        f"({audit['year_count']} years)",
        f"- O*NET feature columns: {audit['onet_columns']:,}",
        f"- ACS feature columns: {audit['acs_columns']:,}",
        f"- ACS entirely empty columns: {audit['acs_empty_columns']:,}",
        f"- ACS populated columns: {audit['acs_populated_columns']:,}",
        f"- Populated ACS variable cells: "
        f"{audit['acs_variable_population_pct']:.2f}% of possible variable/cell space",
        f"- Populated ACS columns with one unique value: "
        f"{audit['acs_constant_populated_columns']:,}",
        "",
        "## SOC compatibility",
        "",
        f"- Missing SOC codes: {audit['soc_missing_rows']:,} "
        f"({audit['soc_missing_pct']:.2f}%)",
        f"- Duplicate year/occupation rows: {audit['duplicate_year_occ_rows']:,}",
        f"- Duplicate year/SOC rows: {audit['duplicate_year_soc_rows']:,}",
        f"- Rows where occupation code exactly equals SOC code: "
        f"{audit['exact_occupation_soc_rows']:,}",
        "",
        "The 1997–1998 files use legacy occupation classification codes and have no "
        "direct SOC match. From 1999 onward, the supplied merged file shows complete "
        "SOC matching. The core O*NET analysis therefore uses 1999–2025.",
        "",
        "## Coverage by year",
        "",
        "| Year | Rows | SOC matched | SOC missing | SOC missing % |",
        "|---:|---:|---:|---:|---:|",
    ]
    for row in audit["by_year"]:
        lines.append(
            f"| {row['year']} | {row['rows']:,} | {row['soc_matched']:,} | "
            f"{row['soc_missing']:,} | {row['soc_missing_pct']:.2f}% |"
        )

    lines.extend(["", "## Major missingness (5% or more)", ""])
    if audit["missing_columns_5pct_or_more"]:
        for column, percent in audit["missing_columns_5pct_or_more"].items():
            lines.append(f"- `{column}`: {percent:.2f}%")
    else:
        lines.append("- No columns exceed 5% missingness.")

    lines.extend([
        "",
        "## Audit conclusion",
        "",
        "The full 1997–2025 file is retained for historical audit and reporting. "
        "The analytical cohort is limited to detailed SOC rows for 1999–2025 with "
        "matched O*NET profiles. This avoids treating legacy non-SOC codes or "
        "occupation aggregate rows as O*NET-compatible occupations.",
        "",
        "## ACS interpretation",
        "",
        "ACS values are repeated statewide Illinois context for their matching year.",
        "They are not occupation-specific predictors. Occupation-level analysis uses "
        "BLS employment/wage outcomes with O*NET attributes only.",
        "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path
