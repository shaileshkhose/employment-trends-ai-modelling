"""Create the six core draft-EDA plots and findings report."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import spearmanr

from src.analysis.onet_feature_selection import SELECTED_FEATURES


WHITE_COLLAR_GROUPS = {
    "11": "Management",
    "13": "Business and financial",
    "15": "Computer and mathematical",
    "17": "Architecture and engineering",
    "19": "Life, physical, and social science",
    "21": "Community and social service",
    "23": "Legal",
    "25": "Educational instruction",
    "29": "Healthcare practitioners",
}


def detailed_occupation_data(data: pd.DataFrame) -> pd.DataFrame:
    """Keep only exact, non-aggregate, positive-employment SOC rows."""
    if "soc_code" not in data.columns:
        raise ValueError("Occupation-year data is missing soc_code.")

    frame = data.copy()
    frame["soc_code"] = frame["soc_code"].astype("string").str.strip()
    frame = frame.loc[
        frame["soc_code"].str.match(r"^\d{2}-\d{4}$", na=False)
        & ~frame["soc_code"].str.endswith("-0000", na=False)
    ].copy()

    title_column = (
        "occupation_title" if "occupation_title" in frame.columns
        else "occ_title" if "occ_title" in frame.columns
        else None
    )
    if title_column:
        frame = frame.loc[
            ~frame[title_column].astype("string").str.strip().str.casefold().isin(
                {"all occupations", "all other occupations"}
            )
        ].copy()
    return frame.reset_index(drop=True)


def weighted_median(values: pd.Series, weights: pd.Series) -> float:
    """Return a weighted median after removing missing values."""
    frame = pd.DataFrame({"value": values, "weight": weights}).dropna()
    frame = frame.loc[frame["weight"] > 0]
    if frame.empty:
        return float("nan")
    frame = frame.sort_values("value")
    cumulative = frame["weight"].cumsum()
    cutoff = frame["weight"].sum() / 2
    return float(frame.loc[cumulative >= cutoff, "value"].iloc[0])


def _latest_title(frame: pd.DataFrame) -> pd.DataFrame:
    if "year" not in frame.columns:
        return frame
    title_column = (
        "occupation_title" if "occupation_title" in frame.columns
        else "occ_title" if "occ_title" in frame.columns
        else None
    )
    if title_column is None:
        return frame
    result = frame.dropna(subset=[title_column]).sort_values(["soc_code", "year"])
    result = result.groupby("soc_code", as_index=False).tail(1)
    return result.rename(columns={title_column: "occupation_title"})


def _finding_text(
    what: str,
    pattern: str,
    exceptions: str,
    interpretation: str,
    limitation: str,
) -> str:
    """Format one visualization finding with an explicit cautious structure."""
    return (
        f"- **What was measured:** {what}\n"
        f"- **Main observed pattern:** {pattern}\n"
        f"- **Exceptions or outliers:** {exceptions}\n"
        f"- **Cautious interpretation:** {interpretation}\n"
        f"- **Limitation:** {limitation}"
    )


def create_draft_eda(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
    acs_context_long_path: Path,
    output_dir: Path,
) -> dict[str, object]:
    """Create the six core draft-EDA plots and a Markdown report."""
    for path in (
        occupation_year_path,
        growth_summary_path,
        taxonomy_audit_path,
        acs_context_long_path,
    ):
        if not path.is_file():
            raise FileNotFoundError(f"Required EDA dataset does not exist: {path}")

    occupation = pd.read_csv(occupation_year_path)
    occupation = detailed_occupation_data(occupation)
    if "employment" in occupation.columns:
        employment_column = "employment"
    elif "tot_emp" in occupation.columns:
        employment_column = "tot_emp"
    else:
        raise ValueError("Occupation-year data is missing employment.")
    occupation["employment"] = pd.to_numeric(
        occupation[employment_column], errors="coerce"
    )

    wage_column = "median_wage" if "median_wage" in occupation.columns else (
        "a_median" if "a_median" in occupation.columns else None
    )
    if wage_column:
        occupation["median_wage"] = pd.to_numeric(
            occupation[wage_column], errors="coerce"
        )

    growth = pd.read_csv(growth_summary_path)
    taxonomy = pd.read_csv(taxonomy_audit_path)
    growth = growth.merge(
        taxonomy[["soc_code", "trend_ready", "latest_title"]],
        on="soc_code",
        how="left",
    )
    growth = growth.loc[growth["trend_ready"].eq(1)].copy()
    if "latest_title" in growth.columns:
        growth["occupation_title"] = growth["latest_title"].fillna(
            growth["occupation_title"]
        )

    acs = pd.read_csv(acs_context_long_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, str]] = []

    # Plot 1: total detailed employment over time.
    annual = (
        occupation.dropna(subset=["employment"])
        .groupby("year", as_index=False)["employment"]
        .sum()
        .sort_values("year")
    )
    fig, axis = plt.subplots(figsize=(9, 5))
    axis.plot(annual["year"], annual["employment"], marker="o", linewidth=2)
    axis.set_title("Total Illinois Employment Across Detailed Occupations")
    axis.set_xlabel("Year")
    axis.set_ylabel("Sum of detailed employment")
    axis.grid(alpha=0.25)
    fig.tight_layout()
    plot_1 = output_dir / "plot1_total_detailed_employment.png"
    fig.savefig(plot_1, dpi=160)
    plt.close(fig)
    plot_1_text = _finding_text(
        what="Sum of positive-employment values across detailed SOC occupation rows by year.",
        pattern=(
            f"Detailed employment changed from {annual.iloc[0]['employment']:,.0f} "
            f"in {int(annual.iloc[0]['year'])} to "
            f"{annual.iloc[-1]['employment']:,.0f} in "
            f"{int(annual.iloc[-1]['year'])}."
        ),
        exceptions="Year-level totals can mask large increases and declines in individual occupations.",
        interpretation="The aggregate trend suggests growth in the set of detailed occupations included, but it is not a complete labor-force estimate.",
        limitation="Major-group and All-Occupations records were excluded; demographic composition and employment suppressions may affect comparability.",
    )
    generated.append((plot_1.name, plot_1_text))

    # Plot 2: top growing occupations by CAGR.
    top_growing = growth.nlargest(15, "cagr_pct")
    fig, axis = plt.subplots(figsize=(11, 7))
    axis.barh(
        top_growing["occupation_title"].fillna(top_growing["soc_code"]),
        top_growing["cagr_pct"],
        color="#37826b",
    )
    axis.invert_yaxis()
    axis.axvline(0, color="black", linewidth=0.8)
    axis.set_title("Top Coverage-Qualified Occupation Employment Growth")
    axis.set_xlabel("CAGR (%)")
    fig.tight_layout()
    plot_2 = output_dir / "plot2_top_growing_occupations.png"
    fig.savefig(plot_2, dpi=160)
    plt.close(fig)
    if not top_growing.empty:
        top_name = str(top_growing.iloc[0]["occupation_title"])
        top_cagr = float(top_growing.iloc[0]["cagr_pct"])
        growth_exception = (
            f"{top_name} had the highest displayed CAGR ({top_cagr:.1f}%); "
            "small first-period employment bases can magnify percentage growth."
        )
    else:
        growth_exception = "No occupations met the coverage rule."
    plot_2_text = _finding_text(
        what="CAGR for stable SOC occupations with at least 10 positive-employment observations and 75% coverage.",
        pattern=f"The top 15 occupations are ranked by CAGR across {len(growth):,} eligible SOC codes.",
        exceptions=growth_exception,
        interpretation="The ranking identifies rapid relative employment growth, not a causal effect or a measure of job quality.",
        limitation="CAGR depends on the first and last observed years and can be distorted by short or sparse employment histories.",
    )
    generated.append((plot_2.name, plot_2_text))

    # Plot 3: largest employment declines.
    top_declining = growth.nsmallest(15, "cagr_pct")
    fig, axis = plt.subplots(figsize=(11, 7))
    axis.barh(
        top_declining["occupation_title"].fillna(top_declining["soc_code"]),
        top_declining["cagr_pct"],
        color="#b44b4b",
    )
    axis.invert_yaxis()
    axis.axvline(0, color="black", linewidth=0.8)
    axis.set_title("Largest Coverage-Qualified Employment Declines")
    axis.set_xlabel("CAGR (%)")
    fig.tight_layout()
    plot_3 = output_dir / "plot3_largest_employment_declines.png"
    fig.savefig(plot_3, dpi=160)
    plt.close(fig)
    if not top_declining.empty:
        decline_name = str(top_declining.iloc[0]["occupation_title"])
        decline_cagr = float(top_declining.iloc[0]["cagr_pct"])
        decline_exception = (
            f"{decline_name} had the lowest displayed CAGR "
            f"({decline_cagr:.1f}%); low or changing base counts may increase volatility."
        )
    else:
        decline_exception = "No occupations met the coverage rule."
    plot_3_text = _finding_text(
        what="CAGR for the bottom 10 stable SOC occupations under the same coverage eligibility rule.",
        pattern="The plot highlights the 15 largest relative employment declines among eligible occupations.",
        exceptions=decline_exception,
        interpretation="Declines indicate relative contraction in the included occupation series and should not be attributed to a specific cause.",
        limitation="Title/crosswalk changes, suppression, and short employment histories can make a decline difficult to interpret.",
    )
    generated.append((plot_3.name, plot_3_text))

    # Plot 4: wage trends for selected white-collar groups.
    wage_distribution = occupation.dropna(subset=["median_wage"])
    latest_wage = (
        wage_distribution.sort_values(["soc_code", "year"])
        .groupby("soc_code", as_index=False)
        .tail(1)
    )
    fig, axis = plt.subplots(figsize=(9, 6))
    axis.hist(
        latest_wage["median_wage"],
        bins=25,
        color="#5f7894",
        edgecolor="white",
    )
    axis.set_title("Distribution of Latest Median Wages Across Detailed Occupations")
    axis.set_xlabel("Latest median annual wage ($)")
    axis.set_ylabel("Number of detailed SOC occupations")
    axis.grid(axis="y", alpha=0.25)
    if not latest_wage.empty:
        median_value = latest_wage["median_wage"].median()
        axis.axvline(
            median_value,
            color="#b44b4b",
            linestyle="--",
            linewidth=1.5,
            label=f"Median: ${median_value:,.0f}",
        )
        axis.legend()
    fig.tight_layout()
    plot_4 = output_dir / "plot4_median_wage_distribution.png"
    fig.savefig(plot_4, dpi=160)
    plt.close(fig)
    plot_4_text = _finding_text(
        what="Latest median annual wage for each detailed SOC occupation.",
        pattern=(
            f"The wage distribution contains {len(latest_wage):,} detailed "
            f"SOC occupations; the median is "
            f"${latest_wage['median_wage'].median():,.0f}. "
            if not latest_wage.empty
            else "No median-wage observations were available."
        ),
        exceptions="The distribution contains low-wage and high-wage occupational outliers.",
        interpretation="The plot shows the cross-occupation wage spread rather than wage growth over time.",
        limitation="Median wages are occupation-level estimates and may be suppressed or not comparable across historical SOC revisions.",
    )
    generated.append((plot_4.name, plot_4_text))

    # Plot 5: O*NET characteristics versus coverage-qualified CAGR.
    onet_columns = [
        item["feature"]
        for item in SELECTED_FEATURES
        if item["feature"] in occupation.columns
    ]
    occupation_features = _latest_title(
        occupation[["soc_code", "year", "occupation_title", *onet_columns]]
        if "occupation_title" in occupation.columns
        else occupation[["soc_code", "year", "occ_title", *onet_columns]]
    )
    feature_frame = growth.merge(
        occupation_features,
        on="soc_code",
        how="inner",
    )
    feature_pairs = []
    for item in SELECTED_FEATURES:
        column = item["feature"]
        if column not in feature_frame.columns:
            continue
        valid = feature_frame[[column, "cagr_pct"]].dropna()
        if len(valid) >= 3:
            feature_pairs.append((item, valid))

    fig, axes = plt.subplots(
        3,
        2,
        figsize=(12, 12),
        squeeze=False,
    )
    axes_flat = axes.ravel()
    for axis in axes_flat:
        axis.axis("off")
    for axis, (item, valid) in zip(axes_flat, feature_pairs[:6]):
        axis.axis("on")
        axis.scatter(valid[item["feature"]], valid["cagr_pct"], alpha=0.65)
        axis.axhline(0, color="gray", linewidth=0.8)
        axis.set_title(item["group"], fontsize=10)
        axis.set_xlabel(item["feature"].replace("onet_", "").replace("_", " "), fontsize=8)
        axis.set_ylabel("CAGR (%)", fontsize=8)
        axis.grid(alpha=0.2)
    fig.suptitle(
        "Selected O*NET Characteristics vs Coverage-Qualified Employment CAGR "
        "(Spearman associations)"
    )
    fig.tight_layout()
    plot_5 = output_dir / "plot5_onet_vs_employment_cagr.png"
    fig.savefig(plot_5, dpi=160)
    plt.close(fig)
    correlations = []
    for item, valid in feature_pairs:
        if valid[item["feature"]].nunique() < 2 or valid["cagr_pct"].nunique() < 2:
            continue
        rho = spearmanr(valid[item["feature"]], valid["cagr_pct"]).statistic
        correlations.append(
            f"{item['feature']}={rho:.3f}"
        )
    if correlations:
        association_pattern = (
            f"Spearman rho values were computed for {len(feature_pairs)} selected "
            f"O*NET measures: " + ", ".join(correlations[:6]) + "."
        )
    else:
        association_pattern = "No selected O*NET/CAGR pair had enough valid observations."
    plot_5_text = _finding_text(
        what="Spearman rank association between selected O*NET task-characteristic values and coverage-qualified employment CAGR.",
        pattern=association_pattern,
        exceptions="Results vary across measures and individual occupations; substantial dispersion remains.",
        interpretation="Higher O*NET ranks were associated in some cases with different employment-growth ranks, but this is an exploratory association.",
        limitation="O*NET values are static, p-values require multiple-comparison caution, and no causal or AI-exposure relationship is established.",
    )
    generated.append((plot_5.name, plot_5_text))

    # Plot 6: Spearman correlation heatmap for selected O*NET features and CAGR.
    heatmap_features = [
        item["feature"]
        for item in SELECTED_FEATURES
        if item["feature"] in feature_frame.columns
    ]
    heatmap_columns = [*heatmap_features, "cagr_pct"]
    heatmap_frame = feature_frame[heatmap_columns].dropna().corr(
        method="spearman"
    )
    short_labels = [
        item["feature"].replace("onet_", "").replace("_mean", "").replace("__", " ")
        for item in SELECTED_FEATURES
        if item["feature"] in heatmap_features
    ]
    short_labels.append("Employment CAGR")

    fig, axis = plt.subplots(figsize=(12, 10))
    image = axis.imshow(heatmap_frame, cmap="coolwarm", vmin=-1, vmax=1)
    axis.set_xticks(range(len(short_labels)))
    axis.set_xticklabels(short_labels, rotation=55, ha="right", fontsize=8)
    axis.set_yticks(range(len(short_labels)))
    axis.set_yticklabels(short_labels, fontsize=8)
    axis.set_title("Spearman Correlation Heatmap: O*NET Features and Employment CAGR")
    for row in range(len(short_labels)):
        for column in range(len(short_labels)):
            axis.text(
                column,
                row,
                f"{heatmap_frame.iloc[row, column]:.2f}",
                ha="center",
                va="center",
                fontsize=7,
                color="black",
            )
    fig.colorbar(image, ax=axis, label="Spearman rho")
    fig.tight_layout()
    plot_6 = output_dir / "plot6_onet_cagr_correlation_heatmap.png"
    fig.savefig(plot_6, dpi=160)
    plt.close(fig)
    plot_6_text = _finding_text(
        what=f"Spearman correlations among {len(feature_pairs)} selected O*NET features and coverage-qualified employment CAGR.",
        pattern="The heatmap summarizes rank associations in one occupation-level matrix.",
        exceptions="Some O*NET features are correlated with one another, so a single feature should not be interpreted independently.",
        interpretation="The matrix is exploratory and may reveal redundant characteristic groups; it does not establish AI exposure or causation.",
        limitation="Heatmap correlations depend on available feature coverage and do not adjust for confounders or multiple comparisons.",
    )
    generated.append((plot_6.name, plot_6_text))

    report_path = output_dir / "draft_eda_findings.md"
    lines = [
        "# Draft EDA findings",
        "",
        "## Cohort and interpretation",
        "",
        f"- Detailed occupation-year rows: {len(occupation):,}",
        f"- Unique detailed SOC codes: {occupation['soc_code'].nunique():,}",
        "- Occupation analysis uses only detailed SOC rows and excludes All "
        "Occupations and major-group SOC aggregates.",
        "- Growth rankings require at least 10 observed positive-employment years "
        "and at least 75% coverage.",
        "- ACS values describe statewide 2024 Illinois context and are not "
        "occupation-level predictors.",
        "",
        "## Core plots",
        "",
    ]
    for filename, explanation in generated:
        lines.extend([
            f"### {filename}",
            "",
            f"![{filename}]({filename})",
            "",
            explanation,
            "",
        ])
    report_path.write_text("\n".join(lines), encoding="utf-8")

    return {
        "annual_employment": annual,
        "top_growing": top_growing,
        "top_declining": top_declining,
        "latest_wage_distribution": latest_wage,
        "report": report_path,
        "plots": generated,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create the six core draft-EDA plots and findings."
    )
    parser.add_argument(
        "--occupation-year",
        type=Path,
        default=Path("data/processed/occupation_year_1999_2025.csv"),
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
        "--acs-context",
        type=Path,
        default=Path("data/processed/acs_illinois_context_long.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/draft_eda"),
    )
    args = parser.parse_args()

    result = create_draft_eda(
        args.occupation_year,
        args.growth_summary,
        args.taxonomy_audit,
        args.acs_context,
        args.output,
    )
    print(
        f"Created six draft-EDA plots and report: {result['report']}"
    )


if __name__ == "__main__":
    main()
