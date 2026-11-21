# Formal data-quality report: Occupation year analysis

## Dataset dimensions

- Rows: 20,216
- Columns: 18
- Years covered: 1999–2025 (27 years)

## Missing values

- Missing cells: 39,116
- Missing-cell percentage: 10.7495%

## Duplicate checks

- Exact duplicate rows: 0
- Duplicate `year + occ_code` rows: N/A (occ_code not in dataset)
- Duplicate `year + soc_code` rows: 0

## SOC code quality

- Missing SOC values: 0 (0.0000%)
- Invalid SOC format values: 0
- Empty SOC values: 0
- Invalid occupation-code format values: N/A (occ_code not in dataset)
- Exact occupation/SOC matches: N/A (occ_code/soc_code not in dataset)

## O*NET merge coverage

- O*NET feature columns: 12
- O*NET-matched rows: 17,219 (85.1751%)

## ACS variable coverage

- ACS feature columns: 0
- Entirely empty ACS columns: 0
- Populated ACS columns: 0
- Populated ACS cells: 0
- Populated ACS variable/cell coverage: 0.0000%
- Populated ACS columns with one unique value: 0

ACS is a statewide Illinois 2024 context and is not occupation-specific.

## SOC and O*NET coverage by year

| Year | Rows | SOC matched | SOC missing | SOC missing % | O*NET matched | O*NET coverage % |
|---:|---:|---:|---:|---:|---:|---:|
| 1999 | 658 | 658 | 0 | 0.00% | 563 | 85.56% |
| 2000 | 688 | 688 | 0 | 0.00% | 585 | 85.03% |
| 2001 | 689 | 689 | 0 | 0.00% | 587 | 85.20% |
| 2002 | 674 | 674 | 0 | 0.00% | 573 | 85.01% |
| 2003 | 676 | 676 | 0 | 0.00% | 577 | 85.36% |
| 2004 | 764 | 764 | 0 | 0.00% | 615 | 80.50% |
| 2005 | 753 | 753 | 0 | 0.00% | 608 | 80.74% |
| 2006 | 752 | 752 | 0 | 0.00% | 610 | 81.12% |
| 2007 | 772 | 772 | 0 | 0.00% | 623 | 80.70% |
| 2008 | 755 | 755 | 0 | 0.00% | 609 | 80.66% |
| 2009 | 764 | 764 | 0 | 0.00% | 616 | 80.63% |
| 2010 | 761 | 761 | 0 | 0.00% | 633 | 83.18% |
| 2011 | 759 | 759 | 0 | 0.00% | 631 | 83.14% |
| 2012 | 776 | 776 | 0 | 0.00% | 647 | 83.38% |
| 2013 | 784 | 784 | 0 | 0.00% | 657 | 83.80% |
| 2014 | 784 | 784 | 0 | 0.00% | 654 | 83.42% |
| 2015 | 778 | 778 | 0 | 0.00% | 651 | 83.68% |
| 2016 | 781 | 781 | 0 | 0.00% | 651 | 83.35% |
| 2017 | 771 | 771 | 0 | 0.00% | 642 | 83.27% |
| 2018 | 759 | 759 | 0 | 0.00% | 631 | 83.14% |
| 2019 | 751 | 751 | 0 | 0.00% | 676 | 90.01% |
| 2020 | 752 | 752 | 0 | 0.00% | 678 | 90.16% |
| 2021 | 774 | 774 | 0 | 0.00% | 712 | 91.99% |
| 2022 | 765 | 765 | 0 | 0.00% | 702 | 91.76% |
| 2023 | 760 | 760 | 0 | 0.00% | 696 | 91.58% |
| 2024 | 757 | 757 | 0 | 0.00% | 694 | 91.68% |
| 2025 | 759 | 759 | 0 | 0.00% | 698 | 91.96% |

## Interpretation

- 1997–1998 use legacy occupation codes and are not directly compatible with current O*NET SOC keys.
- The 1999–2025 analytical cohort is the defensible occupation-level period.
- ACS values are sparse, repeated statewide constants and should not be used as occupation-level predictors.

Full per-column missingness and uniqueness results are in `occupation_year_analysis_column_quality.csv`.
