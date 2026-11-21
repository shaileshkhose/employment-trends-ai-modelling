"""Answer the three draft research questions from validated analytical outputs."""

import argparse
from pathlib import Path

import pandas as pd

from src.analysis.statistical_summaries import calculate_spearman_summaries


WATCHLIST_FEATURES = [
    "onet_essential_skills__2_a_1_a_reading_comprehension__lv",
    "onet_essential_skills__2_a_1_c_writing__lv",
    "onet_essential_skills__2_a_2_a_critical_thinking__lv",
    "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv",
    "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
]


def build_research_answers(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build top growth, top decline, Spearman, and watchlist tables."""
    occupation = pd.read_csv(occupation_year_path)
    growth = pd.read_csv(growth_summary_path)
    taxonomy = pd.read_csv(taxonomy_audit_path)

    required_growth = {"soc_code", "occupation_title", "cagr_pct",
                       "observed_years", "coverage_ratio"}
    missing = required_growth.difference(growth.columns)
    if missing:
        raise ValueError(
            f"Growth summary is missing columns: {', '.join(sorted(missing))}"
        )

    growth = growth.merge(
        taxonomy[["soc_code", "trend_ready", "latest_title"]],
        on="soc_code",
        how="left",
        validate="many_to_one",
    )
    growth = growth.loc[growth["trend_ready"].eq(1)].copy()
    growth["occupation_title"] = growth["latest_title"].fillna(
        growth["occupation_title"]
    )

    top_growth = growth.nlargest(10, "cagr_pct").copy()
    top_decline = growth.nsmallest(10, "cagr_pct").copy()

    spearman = calculate_spearman_summaries(
        occupation_year_path,
        growth_summary_path,
        taxonomy_audit_path,
    )

    latest_features = (
        occupation[["soc_code", "year", *[
            feature for feature in WATCHLIST_FEATURES
            if feature in occupation.columns
        ]]]
        .sort_values(["soc_code", "year"])
        .groupby("soc_code", as_index=False)
        .tail(1)
    )
    watchlist = growth.loc[growth["cagr_pct"] < 0].merge(
        latest_features,
        on="soc_code",
        how="left",
        validate="many_to_one",
    )

    available_watchlist_features = [
        feature for feature in WATCHLIST_FEATURES
        if feature in watchlist.columns
    ]
    if available_watchlist_features:
        rank_columns = []
        for feature in available_watchlist_features:
            rank_column = f"{feature}__rank"
            watchlist[rank_column] = watchlist[feature].rank(
                pct=True,
                ascending=True,
            )
            rank_columns.append(rank_column)
        watchlist["language_computer_task_rank_mean"] = watchlist[
            rank_columns
        ].mean(axis=1)
    else:
        watchlist["language_computer_task_rank_mean"] = pd.NA

    watchlist = watchlist.sort_values(
        ["language_computer_task_rank_mean", "cagr_pct"],
        ascending=[False, True],
    ).head(20)
    return top_growth, top_decline, spearman, watchlist


def write_research_report(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
    output_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, Path]:
    """Write Markdown answers and CSV tables for the three research questions."""
    top_growth, top_decline, spearman, watchlist = build_research_answers(
        occupation_year_path,
        growth_summary_path,
        taxonomy_audit_path,
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    top_growth.to_csv(output_dir / "rq1_top_growth.csv", index=False)
    top_decline.to_csv(output_dir / "rq1_top_decline.csv", index=False)
    spearman.to_csv(output_dir / "rq2_spearman_summary.csv", index=False)
    watchlist.to_csv(output_dir / "rq3_ai_transition_watchlist.csv", index=False)

    strongest = spearman.loc[
        spearman["spearman_rho"].notna()
    ].copy()
    strongest["absolute_spearman_rho"] = strongest["spearman_rho"].abs()
    strongest = strongest.sort_values("absolute_spearman_rho", ascending=False)
    strongest_text = (
        f"{strongest.iloc[0]['feature']} (rho = "
        f"{strongest.iloc[0]['spearman_rho']:.3f})"
        if not strongest.empty
        else "No O*NET feature had sufficient observations"
    )

    lines = [
        "# Draft findings by research question",
        "",
        "## Research Question 1: Which Illinois occupations experienced the largest growth and decline since 1999?",
        "",
        "### Measurement",
        "",
        "Coverage-qualified CAGR was calculated for stable SOC occupations with at least ",
        "10 positive-employment observations and at least 75% coverage.",
        "",
        "### Largest growth",
        "",
        "| Rank | SOC | Occupation | CAGR | Observed years | Coverage |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for rank, (_, row) in enumerate(top_growth.iterrows(), start=1):
        lines.append(
            f"| {rank} | `{row['soc_code']}` | {row['occupation_title']} | "
            f"{row['cagr_pct']:.2f}% | {int(row['observed_years'])} | "
            f"{row['coverage_ratio']:.2f} |"
        )

    lines.extend([
        "",
        "### Largest decline",
        "",
        "| Rank | SOC | Occupation | CAGR | Observed years | Coverage |",
        "|---:|---|---|---:|---:|---:|",
    ])
    for rank, (_, row) in enumerate(top_decline.iterrows(), start=1):
        lines.append(
            f"| {rank} | `{row['soc_code']}` | {row['occupation_title']} | "
            f"{row['cagr_pct']:.2f}% | {int(row['observed_years'])} | "
            f"{row['coverage_ratio']:.2f} |"
        )

    lines.extend([
        "",
        "### Interpretation",
        "",
        "Employment growth and decline vary substantially across occupations. These ",
        "rankings describe relative historical changes, not causes, future guarantees, ",
        "or complete Illinois labor-force totals.",
        "",
        "### Limitation",
        "",
        "CAGR endpoints can be sensitive to small starting employment counts, missing ",
        "years, title/crosswalk changes, and suppressed values.",
        "",
        "## Research Question 2: Are occupations with stronger O*NET skill requirements associated with higher employment growth?",
        "",
        "The strongest exploratory association in the stable coverage cohort is ",
        f"**{strongest_text}**.",
        "",
        "This association is based on Spearman rank correlation with coverage-qualified ",
        "employment CAGR. A positive value means occupations with higher feature ranks ",
        "tended to have higher growth ranks. It does not establish that skill requirements ",
        "caused employment growth.",
        "",
        "### Limitations",
        "",
        "- O*NET values are static occupation characteristics.",
        "- Relationships may be confounded by occupation type, wage level, time period, ",
        "and historical demand shocks.",
        "- Multiple feature tests require cautious interpretation.",
        "- P-values do not establish causation or practical AI exposure.",
        "",
        "## Research Question 3: Which occupations appear most vulnerable to AI-related disruption?",
        "",
        "**Draft answer:** no occupation is classified as AI-vulnerable from these ",
        "files alone. The O*NET data supplied here does not contain a documented ",
        "AI-exposure score, routine/repetitive measure, or validated task-substitution ",
        "instrument.",
        "",
        "The watchlist below is a transparent screening exercise only:",
        "",
        "- It includes stable SOC occupations with negative employment CAGR.",
        "- It ranks them using percentile ranks of selected reading, writing, critical ",
        "thinking, data-analysis, and computer-work levels.",
        "- It is not a composite AI-exposure score.",
        "",
        "### Potential monitoring watchlist",
        "",
        "| Rank | SOC | Occupation | CAGR | O*NET task rank mean |",
        "|---:|---|---|---:|---:|",
    ])
    for rank, (_, row) in enumerate(watchlist.iterrows(), start=1):
        task_rank = row["language_computer_task_rank_mean"]
        task_text = (
            f"{task_rank:.3f}" if pd.notna(task_rank) else "N/A"
        )
        lines.append(
            f"| {rank} | `{row['soc_code']}` | {row['occupation_title']} | "
            f"{row['cagr_pct']:.2f}% | {task_text} |"
        )

    lines.extend([
        "",
        "### AI-vulnerability limitations",
        "",
        "- Language/computer task intensity does not measure task substitutability.",
        "- Negative employment growth may reflect demand, demographics, crosswalk ",
        "changes, or unrelated shocks.",
        "- A final answer requires a validated AI exposure or task-automation ",
        "instrument plus routine-task and technology-skill measures.",
        "- The watchlist should be used for further review, not as a displacement list.",
        "",
        "## Scope",
        "",
        "All three answers use the 1999–2025 detailed-SOC cohort, latest available ",
        "SOC titles, and coverage-qualified growth. ACS values are not used to ",
        "estimate occupation-level employment trends.",
        "",
    ])

    report_path = output_dir / "research_questions.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return top_growth, top_decline, spearman, watchlist, report_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Answer the three draft research questions."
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
        default=Path("reports/research_questions"),
    )
    args = parser.parse_args()

    *_, report_path = write_research_report(
        args.occupation_year,
        args.growth_summary,
        args.taxonomy_audit,
        args.output,
    )
    print(f"Research-question report: {report_path}")


if __name__ == "__main__":
    main()
