# Illinois ACS workforce context

- Geography: Illinois
- ACS vintage: 2024
- Scope: statewide 2024 ACS 5-year context

## Interpretation

These values describe Illinois as a whole. They are not occupation-level 
attributes and should not be interpreted as distinct values for individual 
occupations.

The merged file repeats this statewide profile for 2024 rows. Repeated 
constants must not be used as predictors of occupation-level employment 
changes.

## Compact source profile

- Compact wide profile: `data/processed/acs_illinois_context_profile.csv`
- Compact long profile: `data/processed/acs_illinois_context_long.csv`
- One statewide profile row with 23 columns
- 21 selected demographic, income, education, and geographic context variables
- No selected context values are null

## Available ACS tables

- `ACSDP5Y2024`
- `ACSST5Y2024`

## Use in analysis

- Use BLS + O*NET for occupation-level employment and wage analysis.
- Use ACS here for statewide demographic, income, education, and geographic 
context.
- Do not regress occupation-level outcomes on repeated 2024 statewide constants.
