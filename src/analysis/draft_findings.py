"""Write evidence-based What/So What/Why findings for the six draft plots."""

import argparse
from pathlib import Path

import pandas as pd


def write_draft_findings(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
    spearman_summary_path: Path,
    acs_context_path: Path,
    output_path: Path,
) -> Path:
    """Create a concise What/So What/Why narrative grounded in the outputs."""
    occupation = pd.read_csv(occupation_year_path)
    growth = pd.read_csv(growth_summary_path)
    taxonomy = pd.read_csv(taxonomy_audit_path)
    spearman = pd.read_csv(spearman_summary_path)
    acs = pd.read_csv(acs_context_path)

    growth = growth.merge(
        taxonomy[["soc_code", "trend_ready", "latest_title"]],
        on="soc_code",
        how="left",
    )
    growth = growth.loc[growth["trend_ready"].eq(1)].copy()
    growth["occupation_title"] = growth["latest_title"].fillna(
        growth["occupation_title"]
    )

    top_growth = growth.nlargest(15, "cagr_pct")
    top_decline = growth.nsmallest(15, "cagr_pct")
    strongest = spearman.sort_values(
        "absolute_spearman_rho" if "absolute_spearman_rho" in spearman.columns
        else "spearman_rho",
        ascending=False,
    ).iloc[0]

    latest_wage = (
        occupation.dropna(subset=["median_wage"])
        .sort_values(["soc_code", "year"])
        .groupby("soc_code", as_index=False)
        .tail(1)
    )
    wage_median = (
        latest_wage["median_wage"].median()
        if not latest_wage.empty
        else float("nan")
    )

    growth_leader = top_growth.iloc[0]
    decline_leader = top_decline.iloc[0]

    acs_context = acs.iloc[0].to_dict() if not acs.empty else {}

    lines = [
        "# Draft findings: What / So What / Why",
        "",
        "## Plot 1: Illinois employment trend",
        "",
        "### What",
        "",
        "The plot measures the sum of positive employment estimates across detailed ",
        "SOC occupations in each year from 1999 through 2025.",
        "",
        "### So What",
        "",
        "The detailed occupation total provides a broad description of employment ",
        "growth in the included occupations, rather than a complete Illinois labor ",
        "force estimate.",
        "",
        "### Why",
        "",
        "Year-to-year changes may reflect business cycles, population and labor ",
        "demand, technology adoption, SOC/crosswalk changes, and data suppression.",
        "",
        "### Limitations",
        "",
        "The sum can hide offsets between growing and declining occupations and ",
        "should not be interpreted as a complete labor-force or causal trend.",
        "",
        "## Plot 2: Top 15 fastest-growing occupations",
        "",
        "### What",
        "",
        "This plot ranks stable SOC occupations by employment CAGR after requiring ",
        "at least 10 positive-employment observations and at least 75% coverage.",
        "",
        "### So What",
        "",
        f"{growth_leader['occupation_title']} leads the displayed set at ",
        f"{growth_leader['cagr_pct']:.2f}% CAGR. Other high-growth occupations also ",
        "appear, but percentage rankings are especially sensitive to low starting ",
        "employment counts.",
        "",
        "### Why",
        "",
        "Potential drivers include local or national demand, demographic change, ",
        "regulation, technology adoption, and the expansion or contraction of specific ",
        "industries. These files do not identify the driver.",
        "",
        "### Limitations",
        "",
        "CAGR does not measure annual stability or absolute employment, and small ",
        "occupations can create extreme percentages.",
        "",
        "## Plot 3: Top 15 declining occupations",
        "",
        "### What",
        "",
        "This plot ranks the 15 stable, coverage-qualified SOC occupations with the ",
        "lowest CAGR.",
        "",
        "### So What",
        "",
        f"{decline_leader['occupation_title']} has the lowest displayed CAGR ",
        f"({decline_leader['cagr_pct']:.2f}%).",
        "",
        "### Why",
        "",
        "Declines may reflect automation, outsourcing, industry restructuring, changing ",
        "regulation, demographic shifts, or changes in occupational definitions.",
        "",
        "### Limitations",
        "",
        "A negative CAGR is not proof of AI displacement, and crosswalk changes or ",
        "suppression can distort the historical series.",
        "",
        "## Plot 4: Median-wage distribution",
        "",
        "### What",
        "",
        "The plot measures the latest available median annual wage across detailed SOC ",
        "occupations.",
        "",
        "### So What",
        "",
        f"The latest-wage distribution has a median of ${wage_median:,.0f} across ",
        f"{len(latest_wage):,} detailed SOC occupations.",
        "",
        "### Why",
        "",
        "Wage dispersion may reflect education, skill requirements, experience, licensing, ",
        "industry mix, and labor scarcity.",
        "",
        "### Limitations",
        "",
        "Median wages are occupation-level estimates, not individual wages, and may be ",
        "missing or not comparable across historical taxonomy revisions.",
        "",
        "## Plot 5: O*NET characteristic versus employment growth",
        "",
        "### What",
        "",
        "The plot compares a selected O*NET task/skill characteristic with coverage-",
        "qualified employment CAGR using Spearman rank association.",
        "",
        "### So What",
        "",
        f"The strongest available association is ",
        f"{strongest['feature']} (rho = {strongest['spearman_rho']:.3f}), but ",
        "substantial dispersion remains.",
        "",
        "### Why",
        "",
        "A positive association could reflect complementarity between skill-intensive ",
        "work and technology or demand for occupations that use cognitive/analytical ",
        "tasks. It could also reflect confounding from occupation type, wage, industry, ",
        "or historical demand.",
        "",
        "### Limitations",
        "",
        "O*NET values are static occupation characteristics. Spearman rho does not ",
        "estimate causation or validated AI exposure, and outliers may influence the ",
        "pattern.",
        "",
        "## Plot 6: O*NET/CAGR correlation heatmap",
        "",
        "### What",
        "",
        "The heatmap measures pairwise Spearman associations among selected O*NET ",
        "features and employment CAGR.",
        "",
        "### So What",
        "",
        "The matrix shows which skill and work-activity measures move together and ",
        "which have stronger rank associations with growth.",
        "",
        "### Why",
        "",
        "Many O*NET skills and work activities describe overlapping occupational ",
        "capacities, so strong correlations among features may indicate shared task ",
        "dimensions rather than separate explanations.",
        "",
        "### Limitations",
        "",
        "The heatmap does not control for confounders or correct for multiple ",
        "comparisons. It should not be interpreted as an AI exposure or causality map.",
        "",
        "## ACS context",
        "",
        "The compact ACS context includes one Illinois 2024 profile. It is used only ",
        "to describe education, income, age, and demographic context, not to predict ",
        "occupation-level employment. For example, median household income is ",
        f"${acs_context.get('median_household_income', float('nan')):,.0f} "
        "in the supplied context.",
        "",
        "## Overall cautious conclusion",
        "",
        "Employment change varied substantially across Illinois occupations. Several ",
        "skill and work-activity measures are positively associated with employment ",
        "growth, which may be consistent with technology complementing skilled work, ",
        "but the evidence does not establish AI causation or identify displaced ",
        "occupations.",
        "",
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write What/So What/Why draft findings."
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
        "--spearman",
        type=Path,
        default=Path("reports/statistical_summaries/onet_spearman_cagr_summary.csv"),
    )
    parser.add_argument(
        "--acs-context",
        type=Path,
        default=Path("data/processed/acs_illinois_context.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/draft_eda/what_so_what_why.md"),
    )
    args = parser.parse_args()

    output = write_draft_findings(
        args.occupation_year,
        args.growth_summary,
        args.taxonomy_audit,
        args.spearman,
        args.acs_context,
        args.output,
    )
    print(f"What/So What/Why findings: {output}")


if __name__ == "__main__":
    main()
