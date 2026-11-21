"""Export the six draft-EDA figures to the recommended reports/figures folder."""

from pathlib import Path

from src.analysis.draft_eda import create_draft_eda


def main() -> None:
    output = Path("reports/figures")
    create_draft_eda(
        Path("data/processed/occupation_year_analysis.csv"),
        Path("data/processed/employment_growth_summary.csv"),
        Path("data/processed/soc_title_consistency_audit.csv"),
        Path("data/processed/acs_illinois_context_long.csv"),
        output,
    )
    print(f"Six draft figures exported to {output}")


if __name__ == "__main__":
    main()
