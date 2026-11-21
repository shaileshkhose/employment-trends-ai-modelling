"""Spearman associations between selected O*NET features and employment growth."""

import argparse
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

from src.analysis.onet_feature_selection import SELECTED_FEATURES


def calculate_spearman_summaries(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
) -> pd.DataFrame:
    """Calculate per-feature Spearman associations with coverage-qualified CAGR."""
    for path in (
        occupation_year_path,
        growth_summary_path,
        taxonomy_audit_path,
    ):
        if not path.is_file():
            raise FileNotFoundError(f"Required analysis file does not exist: {path}")

    occupation = pd.read_csv(occupation_year_path)
    growth = pd.read_csv(growth_summary_path)
    taxonomy = pd.read_csv(taxonomy_audit_path)

    required_growth = {"soc_code", "cagr_pct", "observed_years", "coverage_ratio"}
    missing_growth = required_growth.difference(growth.columns)
    if missing_growth:
        raise ValueError(
            f"Growth summary is missing required columns: "
            f"{', '.join(sorted(missing_growth))}"
        )

    growth = growth.merge(
        taxonomy[["soc_code", "trend_ready", "latest_title"]],
        on="soc_code",
        how="left",
        validate="many_to_one",
    )
    growth = growth.loc[growth["trend_ready"].eq(1)].copy()

    feature_columns = [
        item["feature"]
        for item in SELECTED_FEATURES
        if item["feature"] in occupation.columns
    ]
    if not feature_columns:
        raise ValueError("No selected O*NET features were found in occupation-year data.")

    occupation_features = occupation[
        ["soc_code", *feature_columns]
    ].drop_duplicates("soc_code")
    frame = growth.merge(
        occupation_features,
        on="soc_code",
        how="inner",
        validate="many_to_one",
    )

    records = []
    by_feature = {item["feature"]: item for item in SELECTED_FEATURES}
    for feature in feature_columns:
        valid = frame[[feature, "cagr_pct"]].dropna()
        if len(valid) < 3:
            records.append({
                "feature": feature,
                "conceptual_group": by_feature[feature]["group"],
                "scale": by_feature[feature]["scale"],
                "n": len(valid),
                "spearman_rho": pd.NA,
                "p_value": pd.NA,
                "interpretation": "Insufficient valid observations",
            })
            continue

        result = spearmanr(valid[feature], valid["cagr_pct"])
        rho = float(result.statistic)
        p_value = float(result.pvalue)
        records.append({
            "feature": feature,
            "conceptual_group": by_feature[feature]["group"],
            "scale": by_feature[feature]["scale"],
            "n": len(valid),
            "spearman_rho": rho,
            "p_value": p_value,
            "interpretation": "Association; not causal evidence",
        })

    summary = pd.DataFrame(records)
    summary["spearman_rho"] = pd.to_numeric(
        summary["spearman_rho"], errors="coerce"
    )
    summary["p_value"] = pd.to_numeric(summary["p_value"], errors="coerce")
    summary["absolute_spearman_rho"] = summary["spearman_rho"].abs()
    summary = summary.sort_values(
        ["absolute_spearman_rho", "feature"],
        ascending=[False, True],
        na_position="last",
    ).reset_index(drop=True)
    summary = summary.drop(columns="absolute_spearman_rho")
    return summary


def write_spearman_report(
    occupation_year_path: Path,
    growth_summary_path: Path,
    taxonomy_audit_path: Path,
    output_dir: Path,
) -> tuple[pd.DataFrame, Path, Path]:
    """Write a CSV and Markdown report for O*NET-CAGR Spearman associations."""
    summary = calculate_spearman_summaries(
        occupation_year_path,
        growth_summary_path,
        taxonomy_audit_path,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "onet_spearman_cagr_summary.csv"
    md_path = output_dir / "onet_spearman_cagr_summary.md"
    summary.to_csv(csv_path, index=False)

    lines = [
        "# Spearman associations: selected O*NET features and employment CAGR",
        "",
        "## Interpretation",
        "",
        "Spearman rank correlation is used because the relationship may be monotonic "
        "without being linear and employment growth can contain outliers.",
        "",
        "The tested outcome is coverage-qualified occupation employment CAGR. "
        "The O*NET features are static occupation characteristics. These results are ",
        "**associations, not evidence that AI or an O*NET feature caused employment ",
        "gains or losses**.",
        "",
        "## Results",
        "",
        "| Feature | Conceptual group | Scale | n | Spearman rho | p-value | Interpretation |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for _, row in summary.iterrows():
        rho = "N/A" if pd.isna(row["spearman_rho"]) else f"{row['spearman_rho']:.4f}"
        p_value = "N/A" if pd.isna(row["p_value"]) else f"{row['p_value']:.4g}"
        lines.append(
            f"| `{row['feature']}` | {row['conceptual_group']} | {row['scale']} | "
            f"{int(row['n'])} | {rho} | {p_value} | "
            f"{row['interpretation']} |"
        )

    lines.extend([
        "",
        "## Draft-reading guidance",
        "",
        "- A positive rho indicates occupations with higher feature ranks tend to ",
        "have higher CAGR ranks.",
        "- A negative rho indicates the ranks tend to move in opposite directions.",
        "- Magnitude is descriptive; p-values do not establish causal effects.",
        "- Multiple feature tests should be interpreted as exploratory and adjusted ",
        "for multiple comparisons if the values are used for formal inference.",
        "- P-values were not treated as proof of practical significance.",
        "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return summary, csv_path, md_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate selected O*NET Spearman associations with employment CAGR."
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
        "--output",
        type=Path,
        default=Path("reports/statistical_summaries"),
    )
    args = parser.parse_args()

    summary, csv_path, md_path = write_spearman_report(
        args.occupation_year,
        args.growth_summary,
        args.taxonomy_audit,
        args.output,
    )
    print(f"Spearman summary CSV: {csv_path}")
    print(f"Spearman summary report: {md_path}")
    print(f"Tested {len(summary)} selected O*NET features")


if __name__ == "__main__":
    main()
