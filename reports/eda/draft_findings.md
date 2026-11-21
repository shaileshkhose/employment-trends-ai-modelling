# Analytical EDA and draft findings

## Cohort

- Year range: 1999–2025
- Detailed SOC rows: 20,216
- Unique detailed SOC occupations: 1,021
- Criterion: exact matching `occ_code == soc_code`, non-major-group SOC codes, and matched O*NET data.

## Draft findings

- Sum of detailed employment changed from 5,115,390 in 1999 to 6,059,240 in 2025.
- The largest endpoint employment increase is First-Line Supervisors of Correctional Officers (2283.3%).
- The largest endpoint employment decrease is Telephone Operators (-98.4%).
- O*NET importance/level measures are static profiles; they do not establish employment-year causal effects.
- The ACS 2024 snapshot applies only to 2024 rows and should not be used as a historical 1999–2025 state-level demographic series.

## Exploratory plots

### analytical_employment_wage_trends.png

![analytical_employment_wage_trends.png](analytical_employment_wage_trends.png)

Detailed-employment endpoint direction: 6,059,240 in 2025 versus 5,115,390 in 1999. This is a sum of detailed occupations and should not be interpreted as Illinois's complete workforce.

### largest_employment_changes.png

![largest_employment_changes.png](largest_employment_changes.png)

Largest increase: First-Line Supervisors of Correctional Officers (2283.3%); largest decrease: Telephone Operators (-98.4%). Endpoint comparisons do not identify the timing or cause of change.

### onet_essential_skills_importance_vs_employment_change.png

![onet_essential_skills_importance_vs_employment_change.png](onet_essential_skills_importance_vs_employment_change.png)

The Pearson correlation across 643 detailed occupations is 0.143. It is descriptive, not causal.

### onet_knowledge_importance_vs_employment_change.png

![onet_knowledge_importance_vs_employment_change.png](onet_knowledge_importance_vs_employment_change.png)

The Pearson correlation across 643 detailed occupations is 0.154. It is descriptive, not causal.

### onet_work_activities_importance_vs_employment_change.png

![onet_work_activities_importance_vs_employment_change.png](onet_work_activities_importance_vs_employment_change.png)

The Pearson correlation across 643 detailed occupations is 0.148. It is descriptive, not causal.

## Limitations and next analysis

- 1997–1998 are excluded from the profile-compatible cohort.
- Total employment is the sum of selected detailed rows and not a full-state labor-force estimate.
- SOC/O*NET systems changed across the period; verify crosswalk stability before formal longitudinal inference.
- ACS values are a 2024 5-year estimate snapshot, not annual ACS observations.
- Next stage can test time-aware employment trends and associations after crosswalk and denominator review.
