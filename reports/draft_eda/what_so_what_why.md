# Draft findings: What / So What / Why

## Plot 1: Illinois employment trend

### What

The plot measures the sum of positive employment estimates across detailed 
SOC occupations in each year from 1999 through 2025.

### So What

The detailed occupation total provides a broad description of employment 
growth in the included occupations, rather than a complete Illinois labor 
force estimate.

### Why

Year-to-year changes may reflect business cycles, population and labor 
demand, technology adoption, SOC/crosswalk changes, and data suppression.

### Limitations

The sum can hide offsets between growing and declining occupations and 
should not be interpreted as a complete labor-force or causal trend.

## Plot 2: Top 15 fastest-growing occupations

### What

This plot ranks stable SOC occupations by employment CAGR after requiring 
at least 10 positive-employment observations and at least 75% coverage.

### So What

Transportation attendants, except flight attendants and baggage porters leads the displayed set at 
20.45% CAGR. Other high-growth occupations also 
appear, but percentage rankings are especially sensitive to low starting 
employment counts.

### Why

Potential drivers include local or national demand, demographic change, 
regulation, technology adoption, and the expansion or contraction of specific 
industries. These files do not identify the driver.

### Limitations

CAGR does not measure annual stability or absolute employment, and small 
occupations can create extreme percentages.

## Plot 3: Top 15 declining occupations

### What

This plot ranks the 15 stable, coverage-qualified SOC occupations with the 
lowest CAGR.

### So What

Photographic Process Workers and Processing Machine Operators has the lowest displayed CAGR 
(-28.33%).

### Why

Declines may reflect automation, outsourcing, industry restructuring, changing 
regulation, demographic shifts, or changes in occupational definitions.

### Limitations

A negative CAGR is not proof of AI displacement, and crosswalk changes or 
suppression can distort the historical series.

## Plot 4: Median-wage distribution

### What

The plot measures the latest available median annual wage across detailed SOC 
occupations.

### So What

The latest-wage distribution has a median of $60,210 across 
1,015 detailed SOC occupations.

### Why

Wage dispersion may reflect education, skill requirements, experience, licensing, 
industry mix, and labor scarcity.

### Limitations

Median wages are occupation-level estimates, not individual wages, and may be 
missing or not comparable across historical taxonomy revisions.

## Plot 5: O*NET characteristic versus employment growth

### What

The plot compares a selected O*NET task/skill characteristic with coverage-
qualified employment CAGR using Spearman rank association.

### So What

The strongest available association is 
onet_essential_skills__2_a_2_b_active_learning__lv (rho = 0.365), but 
substantial dispersion remains.

### Why

A positive association could reflect complementarity between skill-intensive 
work and technology or demand for occupations that use cognitive/analytical 
tasks. It could also reflect confounding from occupation type, wage, industry, 
or historical demand.

### Limitations

O*NET values are static occupation characteristics. Spearman rho does not 
estimate causation or validated AI exposure, and outliers may influence the 
pattern.

## Plot 6: O*NET/CAGR correlation heatmap

### What

The heatmap measures pairwise Spearman associations among selected O*NET 
features and employment CAGR.

### So What

The matrix shows which skill and work-activity measures move together and 
which have stronger rank associations with growth.

### Why

Many O*NET skills and work activities describe overlapping occupational 
capacities, so strong correlations among features may indicate shared task 
dimensions rather than separate explanations.

### Limitations

The heatmap does not control for confounders or correct for multiple 
comparisons. It should not be interpreted as an AI exposure or causality map.

## ACS context

The compact ACS context includes one Illinois 2024 profile. It is used only 
to describe education, income, age, and demographic context, not to predict 
occupation-level employment. For example, median household income is 
$83,390 in the supplied context.

## Overall cautious conclusion

Employment change varied substantially across Illinois occupations. Several 
skill and work-activity measures are positively associated with employment 
growth, which may be consistent with technology complementing skilled work, 
but the evidence does not establish AI causation or identify displaced 
occupations.
