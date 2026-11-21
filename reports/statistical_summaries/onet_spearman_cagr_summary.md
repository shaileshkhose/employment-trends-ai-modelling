# Spearman associations: selected O*NET features and employment CAGR

## Interpretation

Spearman rank correlation is used because the relationship may be monotonic without being linear and employment growth can contain outliers.

The tested outcome is coverage-qualified occupation employment CAGR. The O*NET features are static occupation characteristics. These results are 
**associations, not evidence that AI or an O*NET feature caused employment 
gains or losses**.

## Results

| Feature | Conceptual group | Scale | n | Spearman rho | p-value | Interpretation |
|---|---|---|---:|---:|---:|---|
| `onet_essential_skills__2_a_2_b_active_learning__lv` | Cognitive abilities | Level | 531 | 0.3655 | 3.174e-18 | Association; not causal evidence |
| `onet_essential_skills__2_a_2_a_critical_thinking__lv` | Cognitive abilities | Level | 531 | 0.3522 | 5.963e-17 | Association; not causal evidence |
| `onet_essential_skills__2_a_1_c_writing__lv` | Cognitive abilities | Level | 531 | 0.3301 | 5.739e-15 | Association; not causal evidence |
| `onet_essential_skills__2_a_1_a_reading_comprehension__lv` | Cognitive abilities | Level | 531 | 0.3051 | 6.615e-13 | Association; not causal evidence |
| `onet_work_activities__4_a_2_b_1_making_decisions_and_solving_problems__lv` | Problem solving | Level | 529 | 0.2561 | 2.284e-09 | Association; not causal evidence |
| `onet_work_activities__4_a_2_a_4_analyzing_data_or_information__lv` | Computer and information-processing activities | Level | 523 | 0.2282 | 1.317e-07 | Association; not causal evidence |
| `onet_essential_skills__2_a_1_e_mathematics__lv` | Cognitive abilities | Level | 528 | 0.1768 | 4.402e-05 | Association; not causal evidence |
| `onet_work_activities__4_a_3_b_1_working_with_computers__lv` | Computer and information-processing activities | Level | 514 | 0.1508 | 0.0006013 | Association; not causal evidence |

## Draft-reading guidance

- A positive rho indicates occupations with higher feature ranks tend to 
have higher CAGR ranks.
- A negative rho indicates the ranks tend to move in opposite directions.
- Magnitude is descriptive; p-values do not establish causal effects.
- Multiple feature tests should be interpreted as exploratory and adjusted 
for multiple comparisons if the values are used for formal inference.
- P-values were not treated as proof of practical significance.
