# Draft findings by research question

## Research Question 1: Which Illinois occupations experienced the largest growth and decline since 1999?

### Measurement

Coverage-qualified CAGR was calculated for stable SOC occupations with at least 
10 positive-employment observations and at least 75% coverage.

### Largest growth

| Rank | SOC | Occupation | CAGR | Observed years | Coverage |
|---:|---|---|---:|---:|---:|
| 1 | `39-6032` | Transportation attendants, except flight attendants and baggage porters | 20.45% | 11 | 1.00 |
| 2 | `29-2092` | Hearing Aid Specialists | 13.35% | 13 | 1.00 |
| 3 | `13-1131` | Fundraisers | 12.84% | 14 | 1.00 |
| 4 | `31-9011` | Massage Therapists | 12.53% | 26 | 0.96 |
| 5 | `15-1032` | Computer software engineers, systems software | 12.49% | 11 | 1.00 |
| 6 | `29-2057` | Ophthalmic Medical Technicians | 12.41% | 14 | 1.00 |
| 7 | `19-3021` | Market research analysts | 12.32% | 11 | 1.00 |
| 8 | `29-1011` | Chiropractors | 11.47% | 26 | 0.96 |
| 9 | `39-6012` | Concierges | 11.31% | 26 | 0.96 |
| 10 | `13-1081` | Logisticians | 11.18% | 22 | 1.00 |

### Largest decline

| Rank | SOC | Occupation | CAGR | Observed years | Coverage |
|---:|---|---|---:|---:|---:|
| 1 | `51-9151` | Photographic Process Workers and Processing Machine Operators | -28.33% | 13 | 0.93 |
| 2 | `51-7032` | Patternmakers, Wood | -18.27% | 10 | 0.77 |
| 3 | `47-5081` | Helpers--Extraction Workers | -17.66% | 22 | 1.00 |
| 4 | `43-2021` | Telephone Operators | -15.92% | 23 | 0.92 |
| 5 | `51-2091` | Fiberglass Laminators and Fabricators | -15.76% | 16 | 0.80 |
| 6 | `51-4199` | Metal Workers and Plastic Workers, All Other | -15.75% | 22 | 1.00 |
| 7 | `53-4099` | Rail Transportation Workers, All Other | -15.72% | 13 | 0.81 |
| 8 | `53-7199` | Material Moving Workers, All Other | -15.26% | 19 | 0.90 |
| 9 | `51-4194` | Tool Grinders, Filers, and Sharpeners | -15.09% | 22 | 0.92 |
| 10 | `39-9099` | Personal Care and Service Workers, All Other | -14.70% | 20 | 0.91 |

### Interpretation

Employment growth and decline vary substantially across occupations. These 
rankings describe relative historical changes, not causes, future guarantees, 
or complete Illinois labor-force totals.

### Limitation

CAGR endpoints can be sensitive to small starting employment counts, missing 
years, title/crosswalk changes, and suppressed values.

## Research Question 2: Are occupations with stronger O*NET skill requirements associated with higher employment growth?

The strongest exploratory association in the stable coverage cohort is 
**onet_essential_skills__2_a_2_b_active_learning__lv (rho = 0.365)**.

This association is based on Spearman rank correlation with coverage-qualified 
employment CAGR. A positive value means occupations with higher feature ranks 
tended to have higher growth ranks. It does not establish that skill requirements 
caused employment growth.

### Limitations

- O*NET values are static occupation characteristics.
- Relationships may be confounded by occupation type, wage level, time period, 
and historical demand shocks.
- Multiple feature tests require cautious interpretation.
- P-values do not establish causation or practical AI exposure.

## Research Question 3: Which occupations appear most vulnerable to AI-related disruption?

**Draft answer:** no occupation is classified as AI-vulnerable from these 
files alone. The O*NET data supplied here does not contain a documented 
AI-exposure score, routine/repetitive measure, or validated task-substitution 
instrument.

The watchlist below is a transparent screening exercise only:

- It includes stable SOC occupations with negative employment CAGR.
- It ranks them using percentile ranks of selected reading, writing, critical 
thinking, data-analysis, and computer-work levels.
- It is not a composite AI-exposure score.

### Potential monitoring watchlist

| Rank | SOC | Occupation | CAGR | O*NET task rank mean |
|---:|---|---|---:|---:|
| 1 | `25-1054` | Physics Teachers, Postsecondary | -2.15% | 0.971 |
| 2 | `19-3011` | Economists | -0.85% | 0.956 |
| 3 | `19-2099` | Physical Scientists, All Other | -3.70% | 0.954 |
| 4 | `13-2099` | Financial Specialists, All Other | -2.13% | 0.950 |
| 5 | `19-3022` | Survey Researchers | -4.90% | 0.945 |
| 6 | `17-2131` | Materials Engineers | -3.87% | 0.944 |
| 7 | `19-2021` | Atmospheric and Space Scientists | -2.63% | 0.939 |
| 8 | `25-1042` | Biological Science Teachers, Postsecondary | -0.48% | 0.931 |
| 9 | `25-1064` | Geography Teachers, Postsecondary | -1.55% | 0.929 |
| 10 | `25-1082` | Library Science Teachers, Postsecondary | -1.57% | 0.925 |
| 11 | `17-2199` | Engineers, All Other | -6.64% | 0.923 |
| 12 | `25-1032` | Engineering Teachers, Postsecondary | -2.02% | 0.922 |
| 13 | `17-2141` | Mechanical Engineers | -0.27% | 0.917 |
| 14 | `19-3099` | Social Scientists and Related Workers, All Other | -0.67% | 0.913 |
| 15 | `17-2081` | Environmental Engineers | -0.31% | 0.912 |
| 16 | `23-1021` | Administrative Law Judges, Adjudicators, and Hearing Officers | -0.07% | 0.912 |
| 17 | `25-1061` | Anthropology and Archeology Teachers, Postsecondary | -4.34% | 0.909 |
| 18 | `17-2041` | Chemical Engineers | -5.47% | 0.905 |
| 19 | `19-2031` | Chemists | -2.12% | 0.905 |
| 20 | `13-1051` | Cost Estimators | -2.67% | 0.901 |

### AI-vulnerability limitations

- Language/computer task intensity does not measure task substitutability.
- Negative employment growth may reflect demand, demographics, crosswalk 
changes, or unrelated shocks.
- A final answer requires a validated AI exposure or task-automation 
instrument plus routine-task and technology-skill measures.
- The watchlist should be used for further review, not as a displacement list.

## Scope

All three answers use the 1999–2025 detailed-SOC cohort, latest available 
SOC titles, and coverage-qualified growth. ACS values are not used to 
estimate occupation-level employment trends.
