"""Create exploratory plots and a concise, data-derived Markdown report."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from src.data_cleaning.data_cleaning import summarize_data_quality


def _occupation_changes(data: pd.DataFrame) -> pd.DataFrame:
    ordered = data.sort_values("year")
    first = ordered.groupby("soc_code", as_index=False).first()
    last = ordered.groupby("soc_code", as_index=False).last()
    changes = first[["soc_code", "employment"]].merge(
        last[["soc_code", "employment"]],
        on="soc_code",
        suffixes=("_first", "_last"),
    )
    changes = changes.loc[changes["employment_first"].ne(0)].copy()
    changes["change_percent"] = (
        (changes["employment_last"] - changes["employment_first"])
        / changes["employment_first"]
        * 100
    )

    if "occupation_title" in ordered.columns:
        titles = (
            ordered.dropna(subset=["occupation_title"])
            .groupby("soc_code")["occupation_title"]
            .last()
        )
        changes["occupation_title"] = changes["soc_code"].map(titles)
    else:
        changes["occupation_title"] = changes["soc_code"]
    return changes.dropna(subset=["change_percent"])


def _save_employment_trend(data: pd.DataFrame, output: Path) -> tuple[Path, str]:
    totals = data.groupby("year")["employment"].sum().sort_index()
    path = output / "employment_trend.png"
    fig, axis = plt.subplots(figsize=(9, 5))
    axis.plot(totals.index, totals.values, marker="o")
    axis.set(title="Total employment in the supplied occupations", xlabel="Year",
             ylabel="Employment (sum of supplied records)")
    axis.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

    if len(totals) == 1:
        explanation = (
            f"Summed employment was {totals.iloc[0]:,.0f} in {totals.index[0]}. "
            "Only one year is available, so a trend cannot yet be assessed."
        )
    else:
        direction = "increased" if totals.iloc[-1] >= totals.iloc[0] else "decreased"
        explanation = (
            f"Summed employment {direction} from {totals.iloc[0]:,.0f} in "
            f"{totals.index[0]} to {totals.iloc[-1]:,.0f} in {totals.index[-1]}. "
            "Interpret this only as a total for the occupations included in the input."
        )
    return path, explanation


def _save_occupation_changes(
    changes: pd.DataFrame, output: Path
) -> tuple[Path, str]:
    ranked = pd.concat([changes.nsmallest(5, "change_percent"),
                        changes.nlargest(5, "change_percent")]).drop_duplicates("soc_code")
    ranked = ranked.sort_values("change_percent")
    labels = ranked["occupation_title"].fillna(ranked["soc_code"])

    path = output / "occupation_changes.png"
    fig, axis = plt.subplots(figsize=(10, max(4, len(ranked) * 0.42)))
    colors = ["#b44b4b" if value < 0 else "#37826b"
              for value in ranked["change_percent"]]
    axis.barh(labels, ranked["change_percent"], color=colors)
    axis.axvline(0, color="black", linewidth=0.8)
    axis.set(title="Largest occupation employment changes",
             xlabel="Change between first and last observed year (%)")
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

    largest_gain = changes.loc[changes["change_percent"].idxmax()]
    largest_loss = changes.loc[changes["change_percent"].idxmin()]
    explanation = (
        f"Across occupations with nonzero starting employment, the largest increase "
        f"was {largest_gain['occupation_title']} "
        f"({largest_gain['change_percent']:.1f}%) and the largest decrease was "
        f"{largest_loss['occupation_title']} "
        f"({largest_loss['change_percent']:.1f}%). These endpoint comparisons do "
        "not describe changes in every intervening year."
    )
    return path, explanation


def _save_ai_exposure_plot(
    changes: pd.DataFrame, data: pd.DataFrame, output: Path
) -> tuple[Path, str] | None:
    if "ai_exposure" not in data.columns:
        return None

    exposure = data.groupby("soc_code")["ai_exposure"].first()
    frame = changes.merge(exposure, on="soc_code").dropna(
        subset=["ai_exposure", "change_percent"]
    )
    frame["ai_exposure"] = pd.to_numeric(frame["ai_exposure"], errors="coerce")
    frame = frame.dropna(subset=["ai_exposure"])
    if len(frame) < 2:
        return None

    correlation = frame["ai_exposure"].corr(frame["change_percent"])
    path = output / "ai_exposure_vs_employment_change.png"
    fig, axis = plt.subplots(figsize=(8, 5))
    axis.scatter(frame["ai_exposure"], frame["change_percent"], alpha=0.7)
    axis.set(title="AI exposure and occupation employment change",
             xlabel="AI exposure (source scale)",
             ylabel="Employment change between first and last observed year (%)")
    axis.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

    if pd.isna(correlation):
        explanation = (
            f"The Pearson correlation is undefined for these {len(frame)} "
            "occupations because AI exposure or employment change has no variation."
        )
    else:
        explanation = (
            f"The Pearson correlation in {len(frame)} occupations is "
            f"{correlation:.3f}. This is descriptive, not causal; confirm the "
            "exposure scale and source methodology before interpreting it."
        )
    return path, explanation


def create_draft_report(
    data: pd.DataFrame,
    output_dir: Path,
    source_files: dict[str, Path] | None = None,
) -> Path:
    """Save plots and a data-quality/findings report based on the provided data."""
    if data.empty:
        raise ValueError("No rows are available for exploratory analysis.")
    required = {"soc_code", "year", "employment"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"Analysis data is missing columns: {', '.join(sorted(missing))}")

    output_dir.mkdir(parents=True, exist_ok=True)
    quality = summarize_data_quality(data)
    changes = _occupation_changes(data)
    plots: list[tuple[str, str]] = []
    trend_path, trend_text = _save_employment_trend(data, output_dir)
    plots.append((trend_path.name, trend_text))

    if not changes.empty:
        change_path, change_text = _save_occupation_changes(changes, output_dir)
        plots.append((change_path.name, change_text))

    ai_plot = _save_ai_exposure_plot(changes, data, output_dir)
    if ai_plot is not None:
        plots.append((ai_plot[0].name, ai_plot[1]))

    report_path = output_dir / "draft_eda.md"
    lines = [
        "# Employment trends and AI exposure: draft exploratory report",
        "",
        "## Motivation",
        "",
        "Employment and occupational-task data can help describe how Illinois "
        "occupations have changed and identify questions for further study of "
        "AI exposure. These descriptive results do not establish that AI caused "
        "employment changes.",
        "",
        "## Data sources and quality",
        "",
        "The project plans to combine Bureau of Labor Statistics employment "
        "statistics, O*NET occupational characteristics, and American Community "
        "Survey workforce demographics using SOC occupation codes. Record the "
        "exact table names, download dates, geographic coverage, and source URLs "
        "before submission; those details are not encoded in the input files.",
        "",
        "Input files used:",
    ]
    if source_files:
        lines.extend(f"- {source}: `{path}`" for source, path in source_files.items())
    else:
        lines.append("- Source file paths were not supplied to the report generator.")
    lines.extend([
        "",
        f"- Rows: {quality['rows']}",
        f"- Columns: {quality['columns']}",
        f"- Occupations: {quality['occupations']}",
        f"- Year range: {quality['year_min']}–{quality['year_max']}",
        f"- Duplicate rows: {quality['duplicate_rows']}",
    ])
    if quality["onet_unmatched_rows"] is not None:
        lines.append(
            f"- Occupation-year rows with no O*NET match: "
            f"{quality['onet_unmatched_rows']}"
        )
    lines.append("- Missing values by column (%):")
    lines.extend(
        f"  - `{column}`: {percent:.2f}%"
        for column, percent in quality["missing_percent"].items()
    )
    lines.extend(["", "## Exploratory plots", ""])
    for filename, explanation in plots:
        lines.extend([f"### {filename}", "", f"![{filename}]({filename})", "",
                      explanation, ""])
    lines.extend([
        "## Final-project plan",
        "",
        "1. Document source tables, download dates, geographic coverage, licensing, "
        "and known limitations; assess missingness and comparability across years.",
        "2. Complete SOC-code harmonization and join validation across BLS, O*NET, "
        "and ACS, including checks for duplicate keys and unmatched occupations.",
        "3. Build occupation-level employment-change outcomes and compare a "
        "historical-trend baseline with a model that includes AI exposure and "
        "relevant occupational or demographic features.",
        "4. Use a time-aware validation strategy, report uncertainty and suitable "
        "metrics, and avoid causal claims from predictive associations.",
        "5. Consider a dashboard to explore employment trends, AI exposure, and "
        "demographic context by occupation and year.",
        "",
        "## Draft limitations",
        "",
        "This report summarizes only the records provided to the pipeline. "
        "Employment totals depend on input coverage; endpoint percentage changes "
        "can hide intermediate trends. AI exposure is not equivalent to job "
        "replacement, and this analysis does not estimate causal effects.",
        "",
    ])
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path
