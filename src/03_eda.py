"""Run the draft EDA with recommended reproducible outputs."""

from pathlib import Path

from src.analysis.draft_eda import create_draft_eda
from src.analysis.research_questions import write_research_report
from src.analysis.draft_findings import write_draft_findings
from src.analysis.ai_exposure_indicator import write_preliminary_index


def main() -> None:
    result = create_draft_eda(
        Path("data/processed/occupation_year_analysis.csv"),
        Path("data/processed/employment_growth_summary.csv"),
        Path("data/processed/soc_title_consistency_audit.csv"),
        Path("data/processed/acs_illinois_context_long.csv"),
        Path("reports/draft_eda"),
    )
    print(f"Draft findings: {result['report']}")
    _, _, _, _, research_report = write_research_report(
        Path("data/processed/occupation_year_analysis.csv"),
        Path("data/processed/employment_growth_summary.csv"),
        Path("data/processed/soc_title_consistency_audit.csv"),
        Path("reports/research_questions"),
    )
    print(f"Research questions: {research_report}")
    what_report = write_draft_findings(
        Path("data/processed/occupation_year_analysis.csv"),
        Path("data/processed/employment_growth_summary.csv"),
        Path("data/processed/soc_title_consistency_audit.csv"),
        Path("reports/statistical_summaries/onet_spearman_cagr_summary.csv"),
        Path("data/processed/acs_illinois_context.csv"),
        Path("reports/draft_eda/what_so_what_why.md"),
    )
    print(f"What/So What/Why findings: {what_report}")
    _, _, index_report = write_preliminary_index(
        Path("data/processed/occupation_year_analysis.csv"),
        Path("data/processed/employment_growth_summary.csv"),
        Path("data/processed/soc_title_consistency_audit.csv"),
        Path("reports/ai_exposure_indicator"),
    )
    print(f"Preliminary AI task-characteristic index: {index_report}")


if __name__ == "__main__":
    main()
