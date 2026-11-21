# Formal data-quality report: BLS O*NET ACS merged

## Dataset dimensions

- Rows: 22,407
- Columns: 1,244
- Years covered: 1997–2025 (29 years)

## Missing values

- Missing cells: 24,507,881
- Missing-cell percentage: 87.9228%

## Duplicate checks

- Exact duplicate rows: 0
- Duplicate `year + occ_code` rows: 0
- Duplicate `year + soc_code` rows: 1,572

## SOC code quality

- Missing SOC values: 1,572 (7.0157%)
- Invalid SOC format values: 0
- Empty SOC values: 1,572
- Invalid occupation-code format values: 0
- Exact occupation/SOC matches: 20,835

## O*NET merge coverage

- O*NET feature columns: 176
- O*NET-matched rows: 17,219 (76.8465%)

## ACS variable coverage

- ACS feature columns: 1,059
- Entirely empty ACS columns: 648
- Populated ACS columns: 411
- Populated ACS cells: 320,580
- Populated ACS variable/cell coverage: 3.4811%
- Populated ACS columns with one unique value: 411

ACS is a statewide Illinois 2024 context and is not occupation-specific.

## SOC and O*NET coverage by year

| Year | Rows | SOC matched | SOC missing | SOC missing % | O*NET matched | O*NET coverage % |
|---:|---:|---:|---:|---:|---:|---:|
| 1997 | 779 | 0 | 779 | 100.00% | 0 | 0.00% |
| 1998 | 793 | 0 | 793 | 100.00% | 0 | 0.00% |
| 1999 | 680 | 680 | 0 | 0.00% | 563 | 82.79% |
| 2000 | 710 | 710 | 0 | 0.00% | 585 | 82.39% |
| 2001 | 712 | 712 | 0 | 0.00% | 587 | 82.44% |
| 2002 | 697 | 697 | 0 | 0.00% | 573 | 82.21% |
| 2003 | 699 | 699 | 0 | 0.00% | 577 | 82.55% |
| 2004 | 787 | 787 | 0 | 0.00% | 615 | 78.14% |
| 2005 | 776 | 776 | 0 | 0.00% | 608 | 78.35% |
| 2006 | 775 | 775 | 0 | 0.00% | 610 | 78.71% |
| 2007 | 795 | 795 | 0 | 0.00% | 623 | 78.36% |
| 2008 | 778 | 778 | 0 | 0.00% | 609 | 78.28% |
| 2009 | 787 | 787 | 0 | 0.00% | 616 | 78.27% |
| 2010 | 784 | 784 | 0 | 0.00% | 633 | 80.74% |
| 2011 | 782 | 782 | 0 | 0.00% | 631 | 80.69% |
| 2012 | 799 | 799 | 0 | 0.00% | 647 | 80.98% |
| 2013 | 807 | 807 | 0 | 0.00% | 657 | 81.41% |
| 2014 | 807 | 807 | 0 | 0.00% | 654 | 81.04% |
| 2015 | 801 | 801 | 0 | 0.00% | 651 | 81.27% |
| 2016 | 804 | 804 | 0 | 0.00% | 651 | 80.97% |
| 2017 | 794 | 794 | 0 | 0.00% | 642 | 80.86% |
| 2018 | 782 | 782 | 0 | 0.00% | 631 | 80.69% |
| 2019 | 774 | 774 | 0 | 0.00% | 676 | 87.34% |
| 2020 | 775 | 775 | 0 | 0.00% | 678 | 87.48% |
| 2021 | 797 | 797 | 0 | 0.00% | 712 | 89.34% |
| 2022 | 788 | 788 | 0 | 0.00% | 702 | 89.09% |
| 2023 | 783 | 783 | 0 | 0.00% | 696 | 88.89% |
| 2024 | 780 | 780 | 0 | 0.00% | 694 | 88.97% |
| 2025 | 782 | 782 | 0 | 0.00% | 698 | 89.26% |

## Interpretation

- 1997–1998 use legacy occupation codes and are not directly compatible with current O*NET SOC keys.
- The 1999–2025 analytical cohort is the defensible occupation-level period.
- ACS values are sparse, repeated statewide constants and should not be used as occupation-level predictors.

Full per-column missingness and uniqueness results are in `bls_onet_acs_merged_column_quality.csv`.
