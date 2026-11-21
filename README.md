# employment-trends-ai-modelling
Modeling Employment Trends and AI-Driven White-Collar Job Displacement in Illinois

# Project Overview
This project investigates Illinois employment trends and explores how AI exposure relates to changes in white-collar occupations. The analysis combines employment statistics, occupational characteristics, and workforce demographics. AI exposure is not treated as proof that a job will be displaced.

# Objectives

* Analyze employment trends in Illinois
* Measure AI exposure of white-collar occupations
* Identify occupations at risk of displacement
* Build predictive models for employment changes

# Milestones
* Repository Setup
* Data Acquisition
* Exploratory Data Analysis
* Model Development
* Final Report
* Class Presentation

# Data sources and planned coverage

The planned sources are Bureau of Labor Statistics (BLS) employment statistics,
O*NET occupational characteristics, and American Community Survey (ACS) workforce
demographics. Before submission, record the exact table/file names, download dates,
geographic coverage, and source URLs. The repository currently contains no usable
source datasets, so the analysis pipeline does not claim data-derived findings yet.

* BLS Occupational Employment and Wage Statistics: <https://www.bls.gov/oes/>
* O*NET database: <https://www.onetcenter.org/database.html>
* U.S. Census Bureau ACS data: <https://www.census.gov/programs-surveys/acs/data.html>

# Research Questions

1) Which occupations are growing or shrinking?
2) Which jobs have high AI exposure?
3) Can AI exposure predict employment decline?

# Recommended Data Sources
## Primary Sources

1) Bureau of Labor Statistics (BLS)
    * Employment trends
    * Occupational Employment Statistics

2) O*NET (Occupational Information Network)

      O*NET is a U.S. Department of Labor database that provides detailed information about occupations. It is often used to study automation and AI exposure because it describes what workers actually do in their jobs. (https://www.onetonline.org/)
    * Job tasks and skills
    * AI/automation susceptibility indicators

4) American Community Survey (ACS)

    ACS is conducted by the U.S. Census Bureau and provides annual demographic and workforce statistics.
    Website: https://www.census.gov/programs-surveys/acs
    * Demographics
    * Income
    * Education
    * Geographic distribution

# How They Fit Together

A strong project workflow could be:

BLS Employment Data

        +
O*NET Occupational Characteristics

        +
ACS Demographic Data

        ↓
Merged Analytical Dataset

        ↓
Model Employment Trends

        ↓
Identify Occupations Most Vulnerable to AI

# Reproducible Python workflow

The pipeline is divided into data preparation, visualization/reporting, and a
command-line entry point. Input CSVs must be standardized as follows:

* `employment.csv`: `soc_code`, `year`, `employment`; optional `occupation_title`.
* `onet.csv`: `soc_code`; optional `ai_exposure` (numeric source scale).
* `acs.csv` (optional): `soc_code`, optional `year`, and demographic measures.

Column names are normalized to lowercase with underscores. SOC codes are read as
text to preserve their formatting. Employment must contain a unique row per
occupation and year; O*NET and ACS merge keys must be unique. Ambiguous duplicate
keys or missing required columns cause an explicit error instead of silently
duplicating records.

Install the declared dependencies and run the complete workflow from the repository
root:

```powershell
python -m pip install -e .
python -m src.main --employment data/raw/employment.csv --onet data/raw/onet.csv --acs data/raw/acs.csv
```

Omit `--acs` if that source is not yet available. Outputs are written to
`reports/figures/`: the merged `analysis_data.csv`, exploratory plot PNGs, and
`draft_eda.md`. To run the focused tests:

```powershell
python -m unittest discover -s tests
```

The generated draft report includes missingness and duplicate checks, plots with
data-derived descriptions, draft limitations, and next-step modeling/dashboard
plans. It does not replace the course-required R Markdown and PDF deliverables;
those still need to be prepared from the verified project data. Keep data source
metadata and preprocessing decisions with the submitted report for reproducibility.

## Importing BLS Excel workbooks

`src/data_cleaning/bls_data.py` reads `.xls` and `.xlsx` workbooks from
`data/external/BLS`, skips non-data tabs such as `Field Descriptions`, filters to
Illinois, and combines the annual records into
`data/processed/bls_illinois_merged.csv`:

```powershell
python -m src.data_cleaning.bls_data
```

The output contains `year`, `occ_code`, `occ_title`, `tot_emp`, `a_mean`,
`a_median`, and `total_emp`, plus `source_file` for traceability. Older BLS
headers such as `occ_titl` are normalized; when only one employment name is
provided, `tot_emp` and `total_emp` are populated as aliases of that measure.
Years missing from older data rows are inferred from the workbook filename.
When both May and November editions exist for the same year, May is selected by
default to keep one annual record; use `--edition-preference november` to prefer
November. Duplicate occupation/year records are reported as an error rather
than silently discarded.

The workbook's `Field Descriptions` tab defines `occ_code`/`occ_title` as the
occupation code/title, `tot_emp` as estimated employment excluding self-employed
workers, `a_mean` as mean annual wage, and `a_median` as annual median wage.

## Preparing O*NET features for BLS analysis

`src/data_cleaning/onet_data.py` processes `Essential Skills.xlsx`,
`Knowledge.xlsx`, and `Work Activities.xlsx` in `data/external/ONET`. It converts
O*NET extension codes such as `15-1252.00` to the six-digit SOC key `15-1252`,
averages multiple O*NET profiles that share a SOC code, and excludes scores
marked `Recommend Suppress = Y` or `Not Relevant = Y`. The output contains
category-level importance/level means and individual element score columns.

Run the processor from the repository root:

```powershell
python -m src.data_cleaning.onet_data
```

By default this writes `data/processed/onet_occupation_features.csv` and joins
the features to `data/processed/bls_illinois_merged.csv`, writing
`data/processed/bls_onet_merged.csv`. Use `--skip-bls-join` if you only want the
O*NET feature file. The join is by canonical SOC code, not
occupation title. Historical BLS occupation codes that are not six-digit SOC
codes remain unmatched instead of being assigned a guessed crosswalk. The
command reports how many BLS occupation-year rows matched O*NET; compare using
the same SOC classification years before interpreting longitudinal
correlations. With the supplied files, 17,219 of 22,407 BLS rows match; 1997
and 1998 have no direct O*NET matches because their BLS occupation codes use an
older numeric classification. The O*NET file is a single profile snapshot
repeated across BLS years, not a year-specific history of occupational tasks.

## Preparing ACS statewide profiles

`src/data_cleaning/acs_data.py` processes the five Illinois ACS 2024 workbooks in
`data/external/ACS`: demographic/housing estimates, annual income distribution,
educational attainment, mean income, and median income. It creates:

* `data/processed/acs_illinois_profile.csv`: one wide geography/year ACS snapshot.
* `data/processed/acs_illinois_long.csv`: one row per ACS label, category, and
  estimate/percent/margin measure.
* `data/processed/bls_onet_acs_merged.csv`: the existing BLS/O*NET rows repeated
  with ACS 2024 values for the matching year.

Run the processor from the repository root:

```powershell
python -m src.data_cleaning.acs_data
```

ACS does not contain occupation or SOC codes, so it cannot join directly to
O*NET. It joins by geography and year. With the supplied files, only 2024
BLS/O*NET rows receive the Illinois ACS snapshot; 1997–2023 and 2025 remain
explicitly unmatched. Use `--skip-bls-onet-join` to create only the ACS outputs.

## Audit, analytical dataset, and draft EDA

The next-stage workflow separates data audit, analytical-cohort construction,
exploratory analysis, and draft findings:

* `src/analysis/audit.py` summarizes rows, columns, SOC coverage, duplicate
  keys, O*NET/ACS feature coverage, missingness, and yearly SOC matching.
* `src/analysis/analytical_dataset.py` creates the defensible O*NET-compatible
  cohort for 1999–2025: exact occupation/SOC matches, six-digit SOC codes, and
  detailed occupations rather than major-group totals.
* `src/analysis/eda.py` generates employment and wage trends, largest
  occupation-level endpoint changes, and O*NET category correlations.
* `src/analysis/run_analysis.py` runs the complete audit and EDA stage.

The analytical BLS/O*NET dataset excludes ACS columns. ACS is reported separately
in `reports/eda/acs_illinois_context.md` as a statewide Illinois workforce context.
It is not used to predict occupation-level employment because its populated values
are repeated constants on the 2024 rows rather than occupation-specific measures.

Run it from the repository root:

```powershell
python -m src.analysis.run_analysis
```

Outputs are written to `data/processed/bls_onet_analytical_1999_2025.csv`
and `reports/eda/`. The analytical file contains BLS and O*NET variables only;
ACS does not appear as occupation-level predictors.

ACS remains in `reports/eda/acs_illinois_context.md` and in the separate
`bls_onet_acs_merged.csv` source file for statewide 2024 context. The audit
documents the sparse, constant ACS values and that 1997–1998 lack SOC matching.
No causal or predictive conclusion is drawn in this stage.

## Formal data-quality report

`src/analysis/data_quality.py` creates a formal report for the full merged
dataset and the BLS/O*NET 1999–2025 analytical cohort:

```powershell
python -m src.analysis.data_quality
```

For each dataset, the command writes Markdown and JSON summaries plus a
per-column CSV under `reports/data_quality/`. The report documents dimensions,
year coverage, missing cells, exact duplicate rows, occupation-year duplicate
keys, SOC validity and unmatched codes, O*NET merge coverage, and ACS sparsity.

## Occupation-year analytical dataset

`src/analysis/occupation_year.py` creates the narrow BLS/O*NET occupation-year
table requested for occupation-level analysis:

```powershell
python -m src.analysis.occupation_year
```

The output is `data/processed/occupation_year_1999_2025.csv`. It contains
`year`, `soc_code`, `occupation_title`, `employment`, `mean_wage`,
`median_wage`, and selected O*NET skills, knowledge, and work-activity features.
It excludes ACS variables, legacy 1997–1998 rows, major-group SOC aggregates,
and unmatched SOC occupations.

## ACS contextual dataset

`src/analysis/acs_context.py` extracts one compact Illinois 2024 workforce
context profile from the ACS long-format table:

```powershell
python -m src.analysis.acs_context
```

The processor writes `data/processed/acs_illinois_context_profile.csv` with one
row and `data/processed/acs_illinois_context_long.csv` with one row per selected
context variable. The profile includes population, age, race/Hispanic origin,
housing, household/income, and educational-attainment measures. It does not
contain occupation or SOC information and should not be joined repeatedly to
occupation-level rows or used as occupation-level predictors.

## Reduced O*NET feature selection

`src/analysis/onet_feature_selection.py` identifies the summary O*NET variables
already in the occupation-year file and reduces the draft feature set to 12
theoretically meaningful measures:
## Priority 5: eight O*NET features

The final occupation-year file uses eight level measures:
Reading Comprehension, Writing, Critical Thinking, Active Learning,
Mathematics, Working with Computers, Analyzing Data or Information, and
Making Decisions and Solving Problems. The supplied ONET files do not include
a separately maintained Technology Skills table, so no technology-skill
composite is inferred.
## Priority 5: eight O*NET features

The final draft feature set contains exactly eight level measures:
Reading Comprehension, Writing, Critical Thinking, Active Learning,
Mathematics, Working with Computers, Analyzing Data or Information, and
Making Decisions and Solving Problems. A dedicated Technology Skills file was
not supplied, so it is documented as unavailable rather than inferred.

```powershell
python -m src.analysis.onet_feature_selection
```

The command writes `reports/onet_feature_selection/selected_onet_features.csv`
and the rationale report `selected_onet_features.md`. The draft uses essential
skills, knowledge, work activities, reading/writing, critical thinking,
computer/electronics knowledge, data analysis, and working-with-computers
measures. No selected variable is labeled an AI-exposure score.

## BLS variable standardization

`src/analysis/bls_standardization.py` converts suppressed BLS symbols and
text values to numeric or null, renames employment/wage fields to
`employment`, `mean_wage`, and `median_wage`, and adds `bls_quality_flags`.
It checks:

- negative or zero employment/wages;
- missing values;
- years outside 1997–2025;
- employment above 10 million;
- wages above one million.

The module independently compares `tot_emp` and `total_emp`. On the supplied
dataset, both fields have 1,060 missing values, 4,009 unique values, and all
21,347 paired non-null values are exactly equal. Therefore `total_emp` is
removed after successful equality validation. For the 1997–2025 merged source,
the retained employment field is `employment` rather than both duplicate names.

## Coverage-aware employment change

`src/analysis/employment_growth.py` calculates two measures for occupations
with sufficient observed coverage:

* annual percentage change for each consecutive observed year pair;
* compound annual growth rate (CAGR) over the first-to-last observed year span.

The default eligibility threshold is at least 10 positive-employment observations
and at least 75% coverage between the first and last observed year. These
thresholds are configurable. Missing or suppressed employment values are not
interpolated, and non-consecutive year pairs do not create annual changes.

Run:

```powershell
python -m src.analysis.employment_growth
```

Outputs are `data/processed/employment_annual_pct_change.csv` and
`data/processed/employment_growth_summary.csv`.

## Occupational-taxonomy consistency

`src/analysis/occupational_taxonomy.py` uses SOC codes as the analytical
identifier and creates:

* `data/processed/soc_latest_titles.csv`: latest available title for each SOC;
* `data/processed/soc_title_consistency_audit.csv`: raw and normalized title
  variant counts, distinct occupation-code counts, and trend-readiness flags;
* `data/processed/consistent_occupation_year_1999_2025.csv`: trend-ready rows
  with latest titles.

Run:

```powershell
python -m src.analysis.occupational_taxonomy
```

The current audit finds 756 SOC codes with multiple raw occupation titles.
Title matching is also checked after lowercasing and removing punctuation.
The default trend-ready rule requires stable normalized titles, at least 10
title years, and at least 75% title-period coverage. Rankings use the latest
available title, not a mode or a title from an arbitrary year.

## Draft EDA

`src/analysis/draft_eda.py` creates six core draft-analysis plots:

1. Total employment across detailed Illinois occupation records.
2. Top-growing occupations ranked by coverage-qualified CAGR.
3. Largest employment declines using the same eligibility rule.
4. Employment-weighted median wages across selected white-collar groups.
5. Selected O*NET characteristics versus employment CAGR.
6. Illinois ACS demographic, education, income, and age context.

Run:

```powershell
python -m src.analysis.draft_eda
```

Plots and `draft_eda_findings.md` are written to `reports/draft_eda/`.
ACS is intentionally rendered separately from occupation-level correlations.

## Statistical summaries

`src/analysis/statistical_summaries.py` calculates Spearman rank correlations
between each available selected O*NET feature and coverage-qualified occupation
employment CAGR.

Run:

```powershell
python -m src.analysis.statistical_summaries
```

Outputs are written to `reports/statistical_summaries/` as a sortable CSV and
Markdown report. Each result includes sample size, Spearman rho, p-value,
feature group, and a non-causal interpretation. Spearman is appropriate for
monotonic relationships and potential growth outliers. These associations do
not establish that AI caused employment gains or losses.

## Immediate-draft reproducible pipeline

The submission-ready draft structure is available through four numbered scripts:

1. `python -m src.01_validate_data`
2. `python -m src.02_build_analysis_data`
3. `python -m src.03_eda`
4. `python -m src.04_export_figures`

Recommended processed outputs:

* `data/processed/bls_onet_acs_merged.csv`
* `data/processed/occupation_year_analysis.csv`
* `data/processed/acs_illinois_context.csv`

The primary analytical dataset is intentionally narrow:

* `year`
* `soc_code`
* `occupation_title`
* `employment`
* `mean_wage`
* `median_wage`
* 8 selected O*NET cognitive, knowledge, computer-use, and problem-solving level features

The analytical table should remain below 20 columns. It excludes the 1997–1998
legacy SOC period, major-group totals, ACS variables, source provenance fields,
and the duplicate `total_emp` employment field. ACS remains in a single-row
context dataset and is not used to predict occupation-level outcomes.

Figures are exported to `reports/figures/`, and the draft notebook is
`notebooks/project_draft_analysis.ipynb`. ACS remains a separate statewide
context; it is not used as an occupation-level predictor.

## Three draft research questions

`src/analysis/research_questions.py` organizes every submitted finding around:

1. Which Illinois occupations experienced the largest growth and decline since 1999?
2. Are occupations with stronger O*NET skill requirements associated with higher employment growth?
3. Which occupations appear most vulnerable to AI-related disruption?

Run:

```powershell
python -m src.analysis.research_questions
```

The report is written to `reports/research_questions/research_questions.md`.
Question 3 is presented as an explicit monitoring/watchlist exercise, not as
validated AI exposure or displacement evidence.

## What / So What / Why findings

`src/analysis/draft_findings.py` adds an evidence-based narrative for each of
the six charts:

* What was measured
* What pattern was observed
* Why that pattern may exist
* What the finding means cautiously
* What limits the interpretation

The report is written to `reports/draft_eda/what_so_what_why.md`.

## Preliminary AI task-characteristic index

`src/analysis/ai_exposure_indicator.py` creates an equal-weight 0-100
preliminary index from Critical Thinking, Working with Computers, and Active
Learning levels:

```powershell
python -m src.analysis.ai_exposure_indicator
```

Outputs are written to `reports/ai_exposure_indicator/`. This is not a validated
AI exposure or displacement score. It is a descriptive task-characteristic
index that may help rank occupations for further review.

## Draft report

The full draft narrative is in
`reports/draft_report.md`. It covers introduction, data sources, data quality,
exploratory analysis, preliminary findings, limitations, and future work.

# Team Members
1) Casey Hallas
2) Shailesh Khose
3) Jonathan Acheampong
4) Carlos Vera-Esquivel
