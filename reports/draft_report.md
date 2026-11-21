# Employment Trends and AI-Driven Work in Illinois

## 1. Introduction

Artificial intelligence may affect employment through task augmentation,
automation, and new demand for human and technical capabilities. Illinois
workers and occupations face these changes through a mix of existing skills,
industry structure, local labor demand, and occupational task requirements.
This project explores whether employment trends differ across occupations and
whether selected O*NET task characteristics are associated with historical
employment growth.

The analysis is descriptive. It does not estimate that AI caused employment
growth or decline and does not identify an occupation as displaced or protected.

## 2. Data Sources

### Bureau of Labor Statistics

The BLS Occupational Employment and Wage Statistics workbooks provide Illinois
annual occupation employment, mean annual wages, and median annual wages.
The working occupational-year dataset covers 1999–2025 after excluding
1997–1998 legacy codes that could not be matched to SOC identifiers.

### O*NET

The O*NET Essential Skills, Knowledge, Work Activities, and job title files
provide occupational task and skill characteristics. The final draft selects
eight O*NET level measures:

- Reading Comprehension
- Writing
- Critical Thinking
- Active Learning
- Mathematics
- Working with Computers
- Analyzing Data or Information
- Making Decisions and Solving Problems

These are task-characteristic measures, not a validated AI-exposure score.

### American Community Survey

The 2024 ACS 5-year Illinois files provide statewide demographic, education,
income, housing, and geographic context. The compact ACS profile is separate
from the occupation-level analytical dataset and is not used as an
occupation-level predictor.

## 3. Data Quality

The complete merged BLS/O*NET/ACS dataset contains 22,407 rows and 1,244
columns for 1997–2025:

- 1997 and 1998 contain 1,572 unmatched legacy occupation rows.
- No 1999–2025 row is missing its SOC code.
- No exact duplicate rows or duplicate year/occupation-code rows were found.
- O*NET is matched to 17,219 of 22,407 merged rows.
- The 2024 ACS profile contains 648 entirely empty merged-file columns.
- 411 ACS columns contain values in the merged file, but each populated ACS
  variable has one unique value and appears only on 2024 Illinois rows.

The occupation-level analytical dataset is restricted to 1999–2025 detailed
SOC rows. It contains 20,216 rows and 14 columns:

- year
- SOC code
- occupation title
- employment
- mean wage
- median wage
- eight selected O*NET level measures

Aggregate major-group rows and All-Occupations titles were excluded. The
analytical table has no duplicate year/SOC key.

Employment growth is measured only for occupations with at least 10 positive
employment observations and at least 75% coverage over their observed span.

## 4. Exploratory Analysis

### Total Illinois employment trend

Across the detailed occupations included in the analytical set, summed
employment changed from 5,115,390 in 1999 to 6,059,240 in 2025.

This sum includes only selected detailed records and is not an estimate of
Illinois's complete labor force.

![Total detailed employment](<figures/plot1_total_detailed_employment.png>)

### Fastest-growing occupations

The top coverage-qualified growth ranking includes 646 stable SOC occupations.
Examples include Transportation Attendants, except flight attendants and
baggage porters (20.45% CAGR), Hearing Aid Specialists (13.35%), and
Fundraisers (12.84%).

Short starting-period employment counts can make percentage growth large.

![Fastest-growing occupations](<figures/plot2_top_growing_occupations.png>)

### Largest employment declines

Photographic Process Workers and Processing Machine Operators had the lowest
displayed CAGR at -28.33%. Patternmakers, Wood (-18.27%) and Helpers--Extraction
Workers (-17.66%) also appear in the decline ranking.

These patterns are historical associations and do not identify the cause of
decline.

![Largest employment declines](<figures/plot3_largest_employment_declines.png>)

### Median-wage distribution

The latest median-wage distribution spans 1,015 detailed SOC occupations and
has a median occupation wage of approximately $60,210.

![Median-wage distribution](<figures/plot4_median_wage_distribution.png>)

### O*NET characteristics and employment growth

The Spearman exploratory analysis tests eight selected O*NET level measures
against coverage-qualified employment CAGR.

Active Learning had the strongest observed association (rho = 0.365),
followed by Critical Thinking (rho = 0.352), Writing (rho = 0.330), Reading
Comprehension (rho = 0.305), and Making Decisions and Solving Problems
(rho = 0.256).

Positive rank associations may be consistent with AI complementing skilled or
knowledge-intensive work, but the evidence does not establish complementarity
or causation.

![O*NET versus employment CAGR](<figures/plot5_onet_vs_employment_cagr.png>)

![O*NET/CAGR correlation heatmap](<figures/plot6_onet_cagr_correlation_heatmap.png>)

### Illinois ACS context

The 2024 ACS profile provides statewide context:

- Total population: 12,694,798
- Median age: 39.0 years
- Households: 5,036,449
- Median household income: $83,390
- Mean household income: $115,638
- Population 25 years and over: 8,767,004
- Bachelor's degree or higher: 16.0% of the population 25 years and over

ACS is displayed separately from occupation-level correlations.

## 5. Preliminary Findings

1. Employment among the detailed occupation set increased overall, but growth
   and decline varied substantially across SOC occupations.
2. Several cognitive, learning, communication, computer-use, and
   problem-solving O*NET characteristics have positive rank associations with
   historical employment growth.
3. The strongest O*NET-CAGR associations do not measure AI exposure directly.
4. The preliminary task-characteristic index ranks Physicists highest under
   the equal-weight Critical Thinking, Working with Computers, and Active
   Learning components. It is not a validated vulnerability or displacement
   index.

## 6. Limitations

- AI exposure is preliminary and not externally validated.
- Spearman correlations are associations, not causal effects.
- Static O*NET values cannot describe annual task or technology changes.
- ACS values are repeated statewide context, not occupation-specific data.
- BLS data may contain suppressed or unavailable values.
- 1997–1998 use legacy occupation classifications.
- SOC titles and classifications change across years.
- Endpoint and CAGR comparisons can be sensitive to small starting values,
  missing years, and short historical spans.
- The list of selected occupations is not a complete Illinois workforce or
  labor-force estimate.
- The project does not include a routine-task or validated automation
  instrument.

## 7. Future Work

### Data and feature engineering

- Add validated AI-exposure and task-substitution measures.
- Add routine/repetitive task indicators and formal technology-skill variables.
- Review occupational crosswalk stability across 1999–2025.
- Increase ACS temporal coverage if future data downloads include more years.

### Modeling

- Fit occupation-level trend models with time-aware validation.
- Compare baseline employment-growth models with O*NET features.
- Separate substitution-sensitive, complement-sensitive, and neutral tasks.
- Report confidence intervals and uncertainty.
- Avoid causal language unless stronger study design supports it.

### Dashboard

- Add year and occupation filters.
- Separate employment, wage, O*NET, and ACS sections.
- Label the preliminary AI task index as experimental.
- Add coverage and missing-data flags.

## Conclusion

This draft establishes a reproducible BLS/O*NET/ACS workflow and a defensible
1999–2025 occupation-level analytical cohort. Preliminary evidence shows
heterogeneous employment growth and positive rank associations for selected
knowledge-work characteristics. The next stage is to replace the preliminary
index with externally validated AI exposure measures and move from
descriptive associations toward carefully validated predictive and causal
analysis.
