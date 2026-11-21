"""Document and export a manageable, theoretically grounded O*NET feature set."""

import argparse
from pathlib import Path

import pandas as pd


SELECTED_FEATURES = [
    {
        "feature": "onet_essential_skills__2_a_1_a_reading_comprehension__lv",
        "group": "Cognitive abilities",
        "scale": "Level",
        "rationale": "Reading-comprehension demands are relevant to language-based AI because text understanding can assist or reshape document-intensive work.",
    },
    {
        "feature": "onet_essential_skills__2_a_1_c_writing__lv",
        "group": "Cognitive abilities",
        "scale": "Level",
        "rationale": "Writing requirements are relevant to generative-language tools that may complement or substitute for communication-heavy tasks.",
    },
    {
        "feature": "onet_essential_skills__2_a_2_a_critical_thinking__lv",
        "group": "Cognitive abilities",
        "scale": "Level",
        "rationale": "Critical-thinking requirements capture reasoning and judgment, which may reduce or modify AI exposure rather than measure exposure directly.",
    },
    {
        "feature": "onet_essential_skills__2_a_2_b_active_learning__lv",
        "group": "Cognitive abilities",
        "scale": "Level",
        "rationale": "Active learning reflects the ability to acquire new knowledge and adapt as tools and tasks change.",
    },
    {
        "feature": "onet_essential_skills__2_a_1_e_mathematics__lv",
        "group": "Cognitive abilities",
        "scale": "Level",
        "rationale": "Mathematical reasoning is relevant to analytical work and may indicate complementarity with quantitative AI tools.",
    },
    {
        "feature": "onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv",
        "group": "Computer and information-processing activities",
        "scale": "Level",
        "rationale": "Data-analysis activity is directly relevant to AI-assisted pattern recognition, summarization, and decision support.",
    },
    {
        "feature": "onet_work_activities__4_a_3_b_1_working_with_computers__lv",
        "group": "Computer and information-processing activities",
        "scale": "Level",
        "rationale": "Direct computer use may indicate digital task exposure and the potential for software or AI tools to augment or automate work.",
    },
    {
        "feature": "onet_work_activities__4_a_2_b_1_making_decisions_and_solving_problems__lv",
        "group": "Problem solving",
        "scale": "Level",
        "rationale": "Complex problem-solving captures judgment and adaptation that may complement or constrain automated systems.",
    },
]


UNAVAILABLE_CATEGORIES = [
    {
        "group": "Routine or repetitive activities",
        "status": "Not directly represented",
        "reason": "The supplied skills, knowledge, and work-activity files do not provide a standalone routine/repetitive construct.",
    },
    {
        "group": "Technology skills",
        "status": "Not directly represented",
        "reason": "The supplied O*NET Technology Skills file was not included; computer/electronics knowledge and computer work activity are used only as adjacent measures.",
    },
    {
        "group": "Education and experience",
        "status": "Not directly represented",
        "reason": "The supplied O*NET data does not include a source education/experience table in this project snapshot.",
    },
]


def write_feature_selection(
    occupation_year_path: Path,
    output_dir: Path,
) -> tuple[pd.DataFrame, Path, Path]:
    """Validate selected features and write machine-readable and Markdown documentation."""
    if not occupation_year_path.is_file():
        raise FileNotFoundError(
            f"Occupation-year dataset does not exist: {occupation_year_path}"
        )

    data = pd.read_csv(occupation_year_path, nrows=1)
    available = set(data.columns)
    missing = [
        item["feature"]
        for item in SELECTED_FEATURES
        if item["feature"] not in available
    ]
    if missing:
        raise ValueError(
            "Selected O*NET features are missing from the occupation-year data: "
            f"{', '.join(missing)}"
        )

    feature_table = pd.DataFrame(SELECTED_FEATURES)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "selected_onet_features.csv"
    feature_table.to_csv(csv_path, index=False)

    md_path = output_dir / "selected_onet_features.md"
    lines = [
        "# Selected O*NET features for draft BLS analysis",
        "",
        "These variables are **task and work-characteristic measures**, not ",
        "validated AI-exposure scores. Any model correlation is descriptive until ",
        "exposure construction and causal interpretation are supported.",
        "",
        "## Selected manageable feature list",
        "",
        "| Feature | Conceptual group | Scale | Theoretical relevance |",
        "|---|---|---|---|",
    ]
    for item in SELECTED_FEATURES:
        lines.append(
            f"| `{item['feature']}` | {item['group']} | {item['scale']} | "
            f"{item['rationale']} |"
        )

    lines.extend([
        "",
        "## Categories not directly represented",
        "",
    ])
    for item in UNAVAILABLE_CATEGORIES:
        lines.append(
            f"- **{item['group']}** — {item['status']}: {item['reason']}"
        )

    lines.extend([
        "",
        "## Use in draft analysis",
        "",
        "- Use the eight selected level variables for parsimonious EDA.",
        "- Keep O*NET as a static occupation characteristic, not a repeated time-varying predictor.",
        "- Do not label any individual score or category mean as an 'AI exposure score'.",
        "- A future composite could be considered only after defining items, scaling, ",
        "weighting, sensitivity analysis, and external validation.",
        "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return feature_table, csv_path, md_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Document a manageable O*NET feature selection."
    )
    parser.add_argument(
        "--occupation-year",
        type=Path,
        default=Path("data/processed/occupation_year_1999_2025.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/onet_feature_selection"),
    )
    args = parser.parse_args()

    _, csv_path, md_path = write_feature_selection(
        args.occupation_year,
        args.output,
    )
    print(f"Selected feature table: {csv_path}")
    print(f"Feature-selection rationale: {md_path}")


if __name__ == "__main__":
    main()
