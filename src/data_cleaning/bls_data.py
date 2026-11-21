"""Import and standardize BLS Occupational Employment and Wage Statistics files."""

import argparse
import re
from pathlib import Path

import pandas as pd

OUTPUT_COLUMNS = [
    "year",
    "occ_code",
    "occ_title",
    "tot_emp",
    "a_mean",
    "a_median",
    "total_emp",
    "source_file",
]
VALUE_COLUMNS = ["tot_emp", "a_mean", "a_median", "total_emp"]


def _numeric_values(values: pd.Series) -> pd.Series:
    cleaned = values.astype("string").str.replace(r"[$,]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def _normalize_headers(columns: pd.Index) -> dict[object, str]:
    normalized = {
        column: re.sub(r"[^a-z0-9]+", "_", str(column).strip().lower()).strip("_")
        for column in columns
    }
    if "occ_title" not in normalized.values() and "occ_titl" in normalized.values():
        old_title = next(column for column, name in normalized.items() if name == "occ_titl")
        normalized[old_title] = "occ_title"
    return normalized


def _file_year(path: Path) -> int | None:
    match = re.search(r"(?:19|20)\d{2}", path.stem)
    return int(match.group()) if match else None


def _edition(path: Path) -> str:
    name = path.stem.lower()
    if "november" in name:
        return "november"
    if "may" in name or re.search(r"(?:^|_)m(?:19|20)\d{2}(?:_|$)", name):
        return "may"
    return "unspecified"


def _select_annual_files(
    files: list[Path], edition_preference: str
) -> list[Path]:
    by_year: dict[int | None, list[Path]] = {}
    for path in files:
        by_year.setdefault(_file_year(path), []).append(path)

    selected: list[Path] = []
    for year, year_files in sorted(
        by_year.items(), key=lambda item: (-1 if item[0] is None else item[0])
    ):
        if edition_preference == "all" or len(year_files) == 1:
            selected.extend(sorted(year_files))
            continue

        preferred = [
            path for path in year_files if _edition(path) == edition_preference
        ]
        if not preferred:
            preferred = [
                path for path in year_files if _edition(path) == "unspecified"
            ]
        if len(preferred) == 1:
            selected.extend(preferred)
            continue
        if not preferred:
            raise ValueError(
                f"Multiple BLS files for {year} but none match the "
                f"{edition_preference!r} edition preference: "
                f"{[path.name for path in year_files]}"
            )
        raise ValueError(
            f"Multiple BLS files for {year} match the "
            f"{edition_preference!r} edition preference: "
            f"{[path.name for path in preferred]}"
        )
    return selected


def _read_data_sheet(path: Path) -> pd.DataFrame:
    try:
        workbook = pd.ExcelFile(path)
    except (ImportError, ValueError) as error:
        raise ValueError(f"Could not open BLS workbook {path}: {error}") from error

    with workbook:
        for sheet_name in workbook.sheet_names:
            headers = pd.read_excel(workbook, sheet_name=sheet_name, nrows=0)
            normalized = set(_normalize_headers(headers.columns).values())
            if {"occ_code", "occ_title"}.issubset(normalized):
                frame = pd.read_excel(workbook, sheet_name=sheet_name)
                frame.columns = list(_normalize_headers(frame.columns).values())
                break
        else:
            raise ValueError(
                f"No data worksheet with occupation code and title columns "
                f"was found in {path}"
            )

    return frame


def _filter_state(frame: pd.DataFrame, state_code: str, path: Path) -> pd.DataFrame:
    state_column = next(
        (column for column in ("prim_state", "st") if column in frame.columns), None
    )
    if state_column is not None:
        matches = frame[state_column].astype("string").str.strip().str.upper().eq(
            state_code.upper()
        )
    elif "state" in frame.columns:
        state_names = {"IL": "ILLINOIS"}
        state_name = state_names.get(state_code.upper(), state_code.upper())
        matches = (
            frame["state"].astype("string").str.strip().str.upper().isin(
                {state_code.upper(), state_name}
            )
        )
    elif "area_title" in frame.columns:
        state_names = {"IL": "ILLINOIS"}
        state_name = state_names.get(state_code.upper(), state_code.upper())
        matches = frame["area_title"].astype("string").str.strip().str.upper().eq(
            state_name
        )
        if "area_type" in frame.columns:
            matches &= frame["area_type"].astype("string").str.strip().eq("2")
    else:
        raise ValueError(
            f"Cannot filter {path.name} to {state_code}: no state identifier column."
        )

    filtered = frame.loc[matches].copy()
    if filtered.empty:
        raise ValueError(f"No {state_code} rows were found in {path.name}.")

    if "naics" in filtered.columns:
        cross_industry = filtered["naics"].astype("string").str.strip().isin(
            {"0", "0.0"}
        )
        if cross_industry.any():
            filtered = filtered.loc[cross_industry].copy()
    elif "i_group" in filtered.columns:
        cross_industry = (
            filtered["i_group"].astype("string").str.strip().str.lower()
            == "cross-industry"
        )
        if cross_industry.any():
            filtered = filtered.loc[cross_industry].copy()

    return filtered


def read_bls_workbook(path: Path, state_code: str = "IL") -> pd.DataFrame:
    """Read one BLS workbook and return the requested, standardized fields."""
    frame = _read_data_sheet(path)
    frame = _filter_state(frame, state_code, path)

    if "year" not in frame.columns:
        inferred_year = _file_year(path)
        if inferred_year is None:
            raise ValueError(
                f"{path.name} has no year column and its filename has no four-digit year."
            )
        frame["year"] = inferred_year
    else:
        year_values = pd.to_numeric(frame["year"], errors="coerce")
        missing_year = year_values.isna()
        inferred_year = _file_year(path)
        if missing_year.any() and inferred_year is None:
            raise ValueError(
                f"{path.name} has missing/non-numeric year values and no year in its filename."
            )
        if inferred_year is not None:
            year_values = year_values.fillna(inferred_year)
        frame["year"] = year_values
        if frame["year"].isna().any():
            raise ValueError(f"Could not determine year for every row in {path.name}.")

    if "tot_emp" not in frame.columns and "total_emp" not in frame.columns:
        raise ValueError(
            f"{path.name} has neither a 'tot_emp' nor a 'total_emp' employment column."
        )
    if "tot_emp" in frame.columns and "total_emp" in frame.columns:
        employment = _numeric_values(frame["tot_emp"])
        total_employment = _numeric_values(frame["total_emp"])
        both_present = employment.notna() & total_employment.notna()
        if not employment.loc[both_present].equals(
            total_employment.loc[both_present]
        ):
            raise ValueError(
                f"{path.name} has conflicting 'tot_emp' and 'total_emp' values."
            )
        frame["tot_emp"] = employment.fillna(total_employment)
        frame["total_emp"] = total_employment.fillna(employment)
    elif "tot_emp" in frame.columns:
        frame["tot_emp"] = _numeric_values(frame["tot_emp"])
        frame["total_emp"] = frame["tot_emp"]
    else:
        frame["total_emp"] = _numeric_values(frame["total_emp"])
        frame["tot_emp"] = frame["total_emp"]

    for column in ("a_mean", "a_median"):
        if column not in frame.columns:
            frame[column] = pd.NA

    result = frame[["year", "occ_code", "occ_title", *VALUE_COLUMNS]].copy()
    result["year"] = pd.to_numeric(result["year"], errors="raise").astype(int)
    result["occ_code"] = result["occ_code"].astype("string").str.strip()
    result["occ_title"] = result["occ_title"].astype("string").str.strip()
    invalid_occupation = (
        result["occ_code"].isna()
        | result["occ_code"].eq("")
        | result["occ_title"].isna()
        | result["occ_title"].eq("")
    )
    if invalid_occupation.any():
        raise ValueError(
            f"{path.name} contains {int(invalid_occupation.sum())} rows "
            "with a missing occupation code or title."
        )

    for column in VALUE_COLUMNS:
        result[column] = _numeric_values(result[column])
    result["source_file"] = path.name
    return result[OUTPUT_COLUMNS]


def merge_bls_directory(
    input_dir: Path,
    output_path: Path,
    state_code: str = "IL",
    edition_preference: str = "may",
) -> pd.DataFrame:
    """Read BLS Excel workbooks in a folder and save their annual records."""
    if edition_preference not in {"may", "november", "all"}:
        raise ValueError("edition_preference must be 'may', 'november', or 'all'.")
    if not input_dir.is_dir():
        raise FileNotFoundError(f"BLS input directory does not exist: {input_dir}")

    files = sorted(
        path
        for path in input_dir.iterdir()
        if path.is_file() and path.suffix.lower() in {".xls", ".xlsx"}
    )
    if not files:
        raise FileNotFoundError(f"No .xls or .xlsx BLS workbooks found in {input_dir}")

    selected_files = _select_annual_files(files, edition_preference)
    records = [read_bls_workbook(path, state_code) for path in selected_files]
    merged = pd.concat(records, ignore_index=True)
    merged = merged.sort_values(["year", "occ_code", "source_file"]).reset_index(
        drop=True
    )

    duplicate_keys = merged.duplicated(["year", "occ_code"], keep=False)
    if duplicate_keys.any():
        examples = (
            merged.loc[duplicate_keys, ["year", "occ_code", "source_file"]]
            .head(5)
            .to_dict("records")
        )
        raise ValueError(
            "Merged BLS data has duplicate occupation/year records. "
            "Check edition selection and source worksheets. "
            f"Examples: {examples}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output_path, index=False)
    return merged


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge Illinois BLS employment and wage workbooks."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("data/external/BLS"),
        help="Folder containing BLS .xls/.xlsx workbooks.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/bls_illinois_merged.csv"),
        help="Destination CSV path.",
    )
    parser.add_argument(
        "--state-code",
        default="IL",
        help="State/territory postal code to retain (default: IL).",
    )
    parser.add_argument(
        "--edition-preference",
        choices=("may", "november", "all"),
        default="may",
        help="Choose one annual edition when multiple exist (default: may).",
    )
    args = parser.parse_args()

    merged = merge_bls_directory(
        args.input_dir,
        args.output,
        state_code=args.state_code,
        edition_preference=args.edition_preference,
    )
    print(
        f"Saved {len(merged):,} rows for {args.state_code.upper()} "
        f"({merged['year'].min()}-{merged['year'].max()}) to {args.output}"
    )


if __name__ == "__main__":
    main()
