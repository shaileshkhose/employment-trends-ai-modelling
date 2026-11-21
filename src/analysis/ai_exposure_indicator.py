"""Create a clearly labeled preliminary O*NET task-characteristic index."""

import argparse
from pathlib import Path

import pandas as pd


COMPONENTS = [
    "onet_essential_skills__2_a_2_a_critical_thinking__lv",
    "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
    "onet_essential_skills__2_a_2_b_active_learning__lv",
]

INDEX_NAME = "preliminary_onet_task_index"


def add_preliminary_index(
    occupation_year: pd.DataFrame,
) -> pd.DataFrame:
    """Standardize three O*NET levels to 0-100 and average available components."""
    missing = [column for column in COMPONENTS if column not in occupation_year.columns]
    if missing:
        raise ValueError(
            f"Cannot build preliminary task index; missing columns: "
            f"{', '.join(missing)}"
        )

    result = occupation_year.copy()
    standardized = pd.DataFrame(index=result.index)
    for column in COMPONENTS:
        values = pd.to_numeric(result[column], errors="coerce")
        minimum = values.min()
        maximum = values.max()
        if pd.isna(minimum) or pd.isna(maximum) or maximum == minimum:
            standardized[column] = pd.NA
        else:
            standardized[column] = (values - minimum) / (maximum - minimum) * 100

    result[INDEX_NAME] = standardized.mean(axis=1, skipna=True)
    result["preliminary_index_component_count"] = standardized.notna().sum(axis=1)
    return result


def build_ai_exposure_ranking(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Rank latest occupation-level records by the preliminary task-characteristic index."""
    occupation = pd.read_csv(occupation_year_path)
    growth = pd.read_csv(growth_summary_path)
    taxonomy = pd.read_csv(taxonomy_audit_path)

    required = {
        "year",
        "soc_code",
        "occupation_title",
        "employment",
        *COMPONENTS,
    }
    missing = required.difference(occupation.columns)
    if missing:
        raise ValueError(
            f"Occupation-year dataset is missing index columns: "
            f"{', '.join(sorted(missing))}"
        )

    latest = (
        occupation.sort_values(["soc_code", "year"])
        .groupby("soc_code", as_index=False)
        .tail(1)
    )
    latest = add_preliminary_index(latest)
    latest = latest.dropna(subset=[INDEX_NAME])

    latest = latest.merge(
        growth[["soc_code", "observed_years", "coverage_ratio", "cagr_pct"]],
        on="soc_code",
        how="left",
        validate="many_to_one",
    )
    latest = latest.merge(
        taxonomy[["soc_code", "trend_ready", "latest_title"]],
        on="soc_code",
        how="left",
        validate="many_to_one",
    )
    latest["occupation_title"] = latest["latest_title"].fillna(
        latest["occupation_title"]
    )
    stable = latest.loc[latest["trend_ready"].eq(1)].copy()
    stable = stable.sort_values(
        [INDEX_NAME, "soc_code"],
        ascending=[False, True],
    ).reset_index(drop=True)
    stable["preliminary_index_rank"] = stable[INDEX_NAME].rank(
        ascending=False,
        method="min",
    ).astype(int)
    return latest, stable


def write_preliminary_index(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
    output_dir: Path,
) -> tuple[Path, Path, Path]:
    """Write full and stable ranking CSVs plus a plain-language report."""
    latest, stable = build_ai_exposure_ranking(
        occupation_year_path,
        growth_summary_path,
        taxonomy_audit_path,
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    latest_path = output_dir / "preliminary_onet_task_index_all.csv"
    stable_path = output_dir / "preliminary_onet_task_index_stable.csv"
    report_path = output_dir / "preliminary_onet_task_index.md"
    latest.to_csv(latest_path, index=False)
    stable.to_csv(stable_path, index=False)

    top = stable.head(15)
    lines = [
        "# Preliminary O*NET task-characteristic index",
        "",
        "## Important scope statement",
        "",
        "This is **not a validated AI exposure or displacement score**. It is a ",
        "descriptive 0-100 percentile-style index built only from selected O*NET ",
        "task characteristics.",
        "",
        "The final project should refine this with a validated AI/task-substitution ",
        "source, routine-task measures, and external model evidence.",
        "",
        "## Components",
        "",
        "- Critical Thinking level",
        "- Working with Computers level",
        "- Active Learning level",
        "",
        "Each component is standardized to 0-100 across the latest analytical ",
        "occupation records. The preliminary index is the mean of available component ",
        "scores.",
        "",
        "## Stable-SOC ranking",
        "",
        "| Rank | SOC | Occupation | Preliminary index | Employment CAGR |",
        "|---:|---|---|---:|---:|",
    ]
    for _, row in top.iterrows():
        cagr = (
            f"{row['cagr_pct']:.2f}%"
            if pd.notna(row["cagr_pct"])
            else "N/A"
        )
        lines.append(
            f"| {int(row['preliminary_index_rank'])} | `{row['soc_code']}` | "
            f"{row['occupation_title']} | {row[INDEX_NAME]:.2f} | {cagr} |"
        )

    lines.extend([
        "",
        "## Interpretation and limitations",
        "",
        "- A high index means the occupation has relatively high levels of the three ",
        "selected O*NET characteristics.",
        "- It does not measure task substitutability, probability of automation, or ",
        "future displacement.",
        "- High values may indicate complementarity with AI tools rather than vulnerability.",
        "- The index uses equal component weighting and has not been externally validated.",
        "- Stable-SOC filtering and coverage rules affect which occupations enter the ranking.",
        "",
    ])
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return latest_path, stable_path, report_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a preliminary O*NET task-characteristic index."
    )
    parser.add_argument(
        "--occupation-year",
        type=Path,
        default=Path("data/processed/occupation_year_analysis.csv"),
    )
    parser.add_argument(
        "--growth-summary",
        type=Path,
        default=Path("data/processed/employment_growth_summary.csv"),
    )
    parser.add_argument(
        "--taxonomy-audit",
        type=Path,
        default=Path("data/processed/soc_title_consistency_audit.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/ai_exposure_indicator"),
    )
    args = parser.parse_args()

    _, _, report_path = write_preliminary_index(
        args.occupation_year,
        args.growth_summary,
        args.taxonomy_audit,
        args.output,
    )
    print(f"Preliminary index report: {report_path}")


if __name__ == "__main__":
    main()
