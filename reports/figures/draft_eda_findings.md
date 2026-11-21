# Draft EDA findings

## Cohort and interpretation

- Detailed occupation-year rows: 20,216
- Unique detailed SOC codes: 1,021
- Occupation analysis uses only detailed SOC rows and excludes All Occupations and major-group SOC aggregates.
- Growth rankings require at least 10 observed positive-employment years and at least 75% coverage.
- ACS values describe statewide 2024 Illinois context and are not occupation-level predictors.

## Core plots

### plot1_total_detailed_employment.png

![plot1_total_detailed_employment.png](plot1_total_detailed_employment.png)

- **What was measured:** Sum of positive-employment values across detailed SOC occupation rows by year.
- **Main observed pattern:** Detailed employment changed from 5,115,390 in 1999 to 6,059,240 in 2025.
- **Exceptions or outliers:** Year-level totals can mask large increases and declines in individual occupations.
- **Cautious interpretation:** The aggregate trend suggests growth in the set of detailed occupations included, but it is not a complete labor-force estimate.
- **Limitation:** Major-group and All-Occupations records were excluded; demographic composition and employment suppressions may affect comparability.

### plot2_top_growing_occupations.png

![plot2_top_growing_occupations.png](plot2_top_growing_occupations.png)

- **What was measured:** CAGR for stable SOC occupations with at least 10 positive-employment observations and 75% coverage.
- **Main observed pattern:** The top 15 occupations are ranked by CAGR across 646 eligible SOC codes.
- **Exceptions or outliers:** Transportation attendants, except flight attendants and baggage porters had the highest displayed CAGR (20.5%); small first-period employment bases can magnify percentage growth.
- **Cautious interpretation:** The ranking identifies rapid relative employment growth, not a causal effect or a measure of job quality.
- **Limitation:** CAGR depends on the first and last observed years and can be distorted by short or sparse employment histories.

### plot3_largest_employment_declines.png

![plot3_largest_employment_declines.png](plot3_largest_employment_declines.png)

- **What was measured:** CAGR for the bottom 10 stable SOC occupations under the same coverage eligibility rule.
- **Main observed pattern:** The plot highlights the 15 largest relative employment declines among eligible occupations.
- **Exceptions or outliers:** Photographic Process Workers and Processing Machine Operators had the lowest displayed CAGR (-28.3%); low or changing base counts may increase volatility.
- **Cautious interpretation:** Declines indicate relative contraction in the included occupation series and should not be attributed to a specific cause.
- **Limitation:** Title/crosswalk changes, suppression, and short employment histories can make a decline difficult to interpret.

### plot4_median_wage_distribution.png

![plot4_median_wage_distribution.png](plot4_median_wage_distribution.png)

- **What was measured:** Latest median annual wage for each detailed SOC occupation.
- **Main observed pattern:** The wage distribution contains 1,015 detailed SOC occupations; the median is $60,210. 
- **Exceptions or outliers:** The distribution contains low-wage and high-wage occupational outliers.
- **Cautious interpretation:** The plot shows the cross-occupation wage spread rather than wage growth over time.
- **Limitation:** Median wages are occupation-level estimates and may be suppressed or not comparable across historical SOC revisions.

### plot5_onet_vs_employment_cagr.png

![plot5_onet_vs_employment_cagr.png](plot5_onet_vs_employment_cagr.png)

- **What was measured:** Spearman rank association between selected O*NET task-characteristic values and coverage-qualified employment CAGR.
- **Main observed pattern:** Spearman rho values were computed for 8 selected O*NET measures: onet_essential_skills__2_a_1_a_reading_comprehension__lv=0.305, onet_essential_skills__2_a_1_c_writing__lv=0.330, onet_essential_skills__2_a_2_a_critical_thinking__lv=0.352, onet_essential_skills__2_a_2_b_active_learning__lv=0.365, onet_essential_skills__2_a_1_e_mathematics__lv=0.177, onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv=0.228.
- **Exceptions or outliers:** Results vary across measures and individual occupations; substantial dispersion remains.
- **Cautious interpretation:** Higher O*NET ranks were associated in some cases with different employment-growth ranks, but this is an exploratory association.
- **Limitation:** O*NET values are static, p-values require multiple-comparison caution, and no causal or AI-exposure relationship is established.

### plot6_onet_cagr_correlation_heatmap.png

![plot6_onet_cagr_correlation_heatmap.png](plot6_onet_cagr_correlation_heatmap.png)

- **What was measured:** Spearman correlations among 8 selected O*NET features and coverage-qualified employment CAGR.
- **Main observed pattern:** The heatmap summarizes rank associations in one occupation-level matrix.
- **Exceptions or outliers:** Some O*NET features are correlated with one another, so a single feature should not be interpreted independently.
- **Cautious interpretation:** The matrix is exploratory and may reveal redundant characteristic groups; it does not establish AI exposure or causation.
- **Limitation:** Heatmap correlations depend on available feature coverage and do not adjust for confounders or multiple comparisons.
