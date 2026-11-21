"""Generate exploratory plots and a draft findings report."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def endpoint_changes(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate occupation-level endpoint employment and median-wage changes."""
    changes = []
    for soc_code, occupation in data.groupby("soc_code"):
        occupation = occupation.sort_values("year")
        first = occupation.iloc[0]
        last = occupation.iloc[-1]
        employment_change = pd.NA
        wage_change = pd.NA
        if pd.notna(first["tot_emp"]) and first["tot_emp"] != 0 and pd.notna(last["tot_emp"]):
            employment_change = (last["tot_emp"] - first["tot_emp"]) / first["tot_emp"] * 100
        if pd.notna(first["a_median"]) and first["a_median"] != 0 and pd.notna(last["a_median"]):
            wage_change = (last["a_median"] - first["a_median"]) / first["a_median"] * 100
        changes.append({
            "soc_code": soc_code,
            "occ_title": last["occ_title"] if pd.notna(last["occ_title"]) else last["occ_title"],
            "employment_change_pct": employment_change,
            "wage_change_pct": wage_change,
        })
    result = pd.DataFrame(changes)
    result["employment_change_pct"] = pd.to_numeric(
        result["employment_change_pct"], errors="coerce"
    )
    result["wage_change_pct"] = pd.to_numeric(
        result["wage_change_pct"], errors="coerce"
    )
    return result.dropna(subset=["employment_change_pct"], how="all")


def create_eda(data: pd.DataFrame, output_dir: Path) -> list[tuple[str, str]]:
    """Create focused analytical plots and text explanations."""
    output_dir.mkdir(parents=True, exist_ok=True)
    plots: list[tuple[str, str]] = []

    annual = data.groupby("year").agg(
        employment=("tot_emp", "sum"),
        median_wage=("a_median", "median"),
    )
    fig, (employment_axis, wage_axis) = plt.subplots(2, 1, figsize=(9, 8), sharex=True)
    employment_axis.plot(annual.index, annual["employment"], marker="o")
    employment_axis.set_title("Detailed Illinois employment, 1999–2025")
    employment_axis.set_ylabel("Employment (sum of detailed occupations)")
    employment_axis.grid(alpha=0.25)
    wage_axis.plot(annual.index, annual["median_wage"], marker="o", color="#8c5a2b")
    wage_axis.set_title("Median of occupation median wages")
    wage_axis.set_xlabel("Year")
    wage_axis.set_ylabel("Annual median wage ($)")
    wage_axis.grid(alpha=0.25)
    fig.tight_layout()
    trend_path = output_dir / "analytical_employment_wage_trends.png"
    fig.savefig(trend_path, dpi=160)
    plt.close(fig)
    plots.append((
        trend_path.name,
        f"Detailed-employment endpoint direction: "
        f"{annual['employment'].iloc[-1]:,.0f} in {annual.index[-1]} versus "
        f"{annual['employment'].iloc[0]:,.0f} in {annual.index[0]}. "
        "This is a sum of detailed occupations and should not be interpreted as "
        "Illinois's complete workforce.",
    ))

    changes = endpoint_changes(data)
    ranked = pd.concat([
        changes.nsmallest(8, "employment_change_pct"),
        changes.nlargest(8, "employment_change_pct"),
    ]).drop_duplicates("soc_code").sort_values("employment_change_pct")
    fig, axis = plt.subplots(figsize=(10, 7))
    colors = ["#b44b4b" if value < 0 else "#37826b" for value in ranked["employment_change_pct"]]
    axis.barh(ranked["occ_title"].fillna(ranked["soc_code"]), ranked["employment_change_pct"], color=colors)
    axis.axvline(0, color="black", linewidth=0.8)
    axis.set_title("Largest detailed-SOC employment changes, 1999–2025")
    axis.set_xlabel("Change in employment (%)")
    fig.tight_layout()
    change_path = output_dir / "largest_employment_changes.png"
    fig.savefig(change_path, dpi=160)
    plt.close(fig)
    if not ranked.empty:
        gain = changes.loc[changes["employment_change_pct"].idxmax()]
        loss = changes.loc[changes["employment_change_pct"].idxmin()]
        change_text = (
            f"Largest increase: {gain['occ_title']} "
            f"({gain['employment_change_pct']:.1f}%); largest decrease: "
            f"{loss['occ_title']} ({loss['employment_change_pct']:.1f}%). "
            "Endpoint comparisons do not identify the timing or cause of change."
        )
    else:
        change_text = "No valid occupation-level employment changes were available."
    plots.append((change_path.name, change_text))

    category_columns = [
        "onet_essential_skills_importance_mean",
        "onet_knowledge_importance_mean",
        "onet_work_activities_importance_mean",
    ]
    for category_column in category_columns:
        if category_column not in data.columns:
            continue
        frame = data.groupby("soc_code", as_index=False).first()
        frame = frame.drop(
            columns=["employment_change_pct", "wage_change_pct"],
            errors="ignore",
        )
        frame = frame.merge(
            changes[["soc_code", "employment_change_pct"]],
            on="soc_code",
            how="inner",
        ).dropna(subset=[category_column, "employment_change_pct"])
        if len(frame) < 3:
            continue
        correlation = frame[category_column].corr(frame["employment_change_pct"])
        fig, axis = plt.subplots(figsize=(8, 5))
        axis.scatter(frame[category_column], frame["employment_change_pct"], alpha=0.65)
        axis.axhline(0, color="gray", linewidth=0.8)
        axis.set_title(f"{category_column.replace('_', ' ').replace('onet ', 'O*NET ')}")
        axis.set_xlabel(category_column)
        axis.set_ylabel("Employment change, 1999–2025 (%)")
        axis.grid(alpha=0.25)
        fig.tight_layout()
        slug = category_column.replace("onet_", "").replace("_mean", "")
        plot_path = output_dir / f"onet_{slug}_vs_employment_change.png"
        fig.savefig(plot_path, dpi=160)
        plt.close(fig)
        plots.append((
            plot_path.name,
            f"The Pearson correlation across {len(frame)} detailed occupations is "
            f"{correlation:.3f}. It is descriptive, not causal.",
        ))

    return plots


def write_findings(data: pd.DataFrame, output_dir: Path) -> Path:
    """Write a Markdown report linking the plots to draft findings."""
    output_dir.mkdir(parents=True, exist_ok=True)
    plots = create_eda(data, output_dir)
    annual = data.groupby("year")["tot_emp"].sum()
    changes = endpoint_changes(data)

    lines = [
        "# Analytical EDA and draft findings",
        "",
        "## Cohort",
        "",
        f"- Year range: {int(data['year'].min())}–{int(data['year'].max())}",
        f"- Detailed SOC rows: {len(data):,}",
        f"- Unique detailed SOC occupations: {data['soc_code'].nunique():,}",
        "- Criterion: exact matching `occ_code == soc_code`, non-major-group SOC "
        "codes, and matched O*NET data.",
        "",
        "## Draft findings",
        "",
        f"- Sum of detailed employment changed from {annual.iloc[0]:,.0f} in "
        f"{annual.index[0]} to {annual.iloc[-1]:,.0f} in {annual.index[-1]}.",
    ]
    if not changes.empty:
        largest_gain = changes.loc[changes["employment_change_pct"].idxmax()]
        largest_loss = changes.loc[changes["employment_change_pct"].idxmin()]
        lines.append(
            f"- The largest endpoint employment increase is "
            f"{largest_gain['occ_title']} ({largest_gain['employment_change_pct']:.1f}%)."
        )
        lines.append(
            f"- The largest endpoint employment decrease is "
            f"{largest_loss['occ_title']} ({largest_loss['employment_change_pct']:.1f}%)."
        )
    lines.extend([
        "- O*NET importance/level measures are static profiles; they do not establish "
        "employment-year causal effects.",
        "- The ACS 2024 snapshot applies only to 2024 rows and should not be used as "
        "a historical 1999–2025 state-level demographic series.",
        "",
        "## Exploratory plots",
        "",
    ])
    for filename, explanation in plots:
        lines.extend([
            f"### {filename}",
            "",
            f"![{filename}]({filename})",
            "",
            explanation,
            "",
        ])

    lines.extend([
        "## Limitations and next analysis",
        "",
        "- 1997–1998 are excluded from the profile-compatible cohort.",
        "- Total employment is the sum of selected detailed rows and not a full-state "
        "labor-force estimate.",
        "- SOC/O*NET systems changed across the period; verify crosswalk stability "
        "before formal longitudinal inference.",
        "- ACS values are a 2024 5-year estimate snapshot, not annual ACS observations.",
        "- Next stage can test time-aware employment trends and associations after "
        "crosswalk and denominator review.",
        "",
    ])
    report_path = output_dir / "draft_findings.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def write_acs_context(
    profile_path: Path,
    long_path: Path,
    output_dir: Path,
) -> Path | None:
    """Write a separate statewide Illinois ACS context section."""
    if not profile_path.is_file() or not long_path.is_file():
        return None

    profile = pd.read_csv(profile_path)
    long = pd.read_csv(long_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "acs_illinois_context.md"

    year = int(profile["year"].iloc[0]) if not profile.empty else None
    geography = (
        str(profile["geography"].iloc[0]) if not profile.empty else "Illinois"
    )
    lines = [
        "# Illinois ACS workforce context",
        "",
        f"- Geography: {geography}",
        f"- ACS vintage: {year}",
        "- Scope: statewide 2024 ACS 5-year context",
        "",
        "## Interpretation",
        "",
        "These values describe Illinois as a whole. They are not occupation-level ",
        "attributes and should not be interpreted as distinct values for individual ",
        "occupations.",
        "",
        "The merged file repeats this statewide profile for 2024 rows. Repeated ",
        "constants must not be used as predictors of occupation-level employment ",
        "changes.",
        "",
        "## Source profile",
        "",
    ]

    population_columns = []
    for column in profile.columns:
        if not column.startswith("acs_"):
            continue
        value = profile.loc[profile.index[0], column]
        if pd.notna(value):
            population_columns.append((column, value))

    lines.append(f"- Populated ACS profile values: {len(population_columns):,}")
    lines.append(
        "- Each populated profile value is statewide and should be treated as a "
        "context variable."
    )
    lines.extend([
        "",
        "## Available ACS tables",
        "",
    ])
    if "table_id" in long.columns:
        table_ids = sorted(long["table_id"].dropna().astype(str).unique())
        lines.extend(f"- `{table_id}`" for table_id in table_ids)
    lines.extend([
        "",
        "## Use in analysis",
        "",
        "- Use BLS + O*NET for occupation-level employment and wage analysis.",
        "- Use ACS here for statewide demographic, income, education, and geographic ",
        "context.",
        "- Do not regress occupation-level outcomes on repeated 2024 statewide constants.",
        "",
    ])
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path
