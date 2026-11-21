"""Process Illinois ACS demographic, income, education, and geography downloads."""

import argparse
import re
from pathlib import Path

import pandas as pd

ACS_FILES = {
    "demographics": "ACS Demographic and Housing Estimates.xlsx",
    "annual_income": "Annual Income.xlsx",
    "education": "Education Info.xlsx",
    "mean_income": "Mean Income.xlsx",
    "median_income": "Median Income.xlsx",
}


def _slug(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def _numeric_value(value: object) -> float | None:
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    if text in {"", "(X)", "-", "*****", "N"}:
        return None
    text = text.replace(",", "").replace("$", "").replace("�", "").strip()
    text = text.rstrip("%")
    try:
        return float(text)
    except ValueError:
        return None


def _extract_metadata(path: Path) -> tuple[str | None, str | None, str | None]:
    raw = pd.read_excel(path, sheet_name="Information", header=None)
    text = raw.fillna("").astype(str)

    table_id: str | None = None
    vintage: str | None = None
    geography: str | None = None

    for row in text.itertuples(index=False, name=None):
        values = [str(value).strip() for value in row]
        for index, value in enumerate(values):
            if value.upper().startswith("TABLE ID"):
                next_value = values[index + 1] if index + 1 < len(values) else ""
                table_match = re.match(r"([A-Z0-9]+)", next_value)
                if table_match:
                    table_id = table_match.group(1)
            if value.upper().startswith("VINTAGE"):
                next_value = values[index + 1] if index + 1 < len(values) else ""
                vintage_match = re.search(r"(20\d{2})", next_value)
                if vintage_match:
                    vintage = vintage_match.group(1)
        for value in values:
            table_match = re.search(r"TABLE ID:\s*([A-Z0-9]+)", value, re.I)
            vintage_match = re.search(r"VINTAGE:\s*(20\d{2})", value, re.I)
            if table_match:
                table_id = table_match.group(1)
            if vintage_match:
                vintage = vintage_match.group(1)

    labels = " ".join(
        str(value).strip() for value in text.to_numpy().ravel() if str(value).strip()
    )
    states = {
        "illinois": "Illinois",
    }
    lower_labels = labels.lower()
    for lower_name, display_name in states.items():
        if lower_name in lower_labels:
            geography = display_name
            break

    if vintage is None:
        for value in text.to_numpy().ravel():
            match = re.search(r"\b(20\d{2})\b", str(value))
            if match:
                vintage = match.group(1)
                break

    if geography is None:
        data = pd.read_excel(path, sheet_name="Data", header=None, nrows=2)
        for value in data.to_numpy().ravel():
            if isinstance(value, str) and value.strip():
                candidate = value.strip()
                if candidate not in {"Label"} and not candidate.isupper():
                    geography = candidate
                    break

    return geography, table_id, vintage


def _information_value(raw: pd.DataFrame, label: str) -> object:
    label_row = raw["label"].astype("string").fillna("")
    matches = label_row.str.strip().str.casefold().eq(label.strip().casefold())
    if not matches.any():
        for index, value in label_row.items():
            if label.strip().casefold() in value.casefold():
                return raw.loc[index, raw.columns.drop("label")[0]]
        return pd.NA
    row = raw.loc[matches].iloc[0]
    estimate_columns = [
        column
        for column in raw.columns
        if column != "label" and "estimate" in str(column).lower()
    ]
    for column in estimate_columns:
        value = row[column]
        if pd.notna(value) and str(value).strip() not in {"(X)", ""}:
            return value
    return pd.NA


def flatten_acs_workbook(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Flatten an ACS Data sheet into labels and value/measure records."""
    geography, table_id, vintage = _extract_metadata(path)
    raw = pd.read_excel(path, sheet_name="Data", header=None)

    label_row_index: int | None = None
    for index, row in raw.iterrows():
        first = str(row.iloc[0]).strip().lower() if pd.notna(row.iloc[0]) else ""
        if first == "label":
            label_row_index = index
            break
    if label_row_index is None:
        raise ValueError(f"No ACS 'Label' header was found in {path.name}.")

    category_row = raw.iloc[label_row_index - 1].copy()
    field_row = raw.iloc[label_row_index].copy()
    category_row = category_row.ffill()

    records: list[dict[str, object]] = []
    for index in range(label_row_index + 1, len(raw)):
        label = raw.iloc[index, 0]
        if pd.isna(label) or not str(label).strip():
            continue
        label = str(label).strip()

        if label.lower() in {
            "age by educational attainment",
            "educational attainment",
            "sex and age",
            "household income",
            "household income by race and hispanic or latino origin of householder",
        }:
            continue

        for column in range(1, len(raw.columns)):
            category = str(category_row.iloc[column]).strip()
            field = str(field_row.iloc[column]).strip()
            value = raw.iloc[index, column]
            if pd.isna(value) or not str(value).strip():
                continue
            if field.lower().startswith("margin"):
                measure = "margin_of_error"
            elif "percent" in field.lower():
                measure = "percent"
            elif "estimate" in field.lower():
                measure = "estimate"
            else:
                measure = _slug(field)

            records.append(
                {
                    "year": int(vintage) if vintage else pd.NA,
                    "geography": geography or "Illinois",
                    "table_id": table_id,
                    "category": category or geography or "All",
                    "label": label,
                    "measure": measure,
                    "value": value,
                    "numeric_value": _numeric_value(value),
                    "source_file": path.name,
                }
            )

    long = pd.DataFrame.from_records(
        records,
        columns=[
            "year",
            "geography",
            "table_id",
            "category",
            "label",
            "measure",
            "value",
            "numeric_value",
            "source_file",
        ],
    )
    if long.empty:
        raise ValueError(f"No usable ACS data rows were found in {path.name}.")

    profile_values: dict[str, object] = {
        "year": int(vintage) if vintage else pd.NA,
        "geography": geography or "Illinois",
        "source_file": path.name,
        "table_id": table_id,
    }
    for _, record in long.iterrows():
        column = f"acs_{table_id.lower()}_{_slug(record['category'])}_{_slug(record['label'])}_{record['measure']}"
        profile_values[column] = record["numeric_value"]
    profile = pd.DataFrame([profile_values])
    return profile, long


def create_acs_profiles(
    input_dir: Path,
    profile_output: Path,
    long_output: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Process all ACS workbooks into one row per year/geography plus long records."""
    if not input_dir.is_dir():
        raise FileNotFoundError(f"ACS input directory does not exist: {input_dir}")

    profiles: list[pd.DataFrame] = []
    long_records: list[pd.DataFrame] = []
    found: set[str] = set()
    for category, filename in ACS_FILES.items():
        path = input_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"ACS {category} file does not exist: {path}")
        profile, long = flatten_acs_workbook(path)
        profiles.append(profile)
        long_records.append(long)
        found.add(category)

    profile_values: dict[str, object] = {}
    for profile_frame in profiles:
        for _, row in profile_frame.iterrows():
            if not profile_values:
                profile_values.update(
                    {
                        "year": row["year"],
                        "geography": row["geography"],
                    }
                )
            for column in profile_frame.columns:
                if column not in {"year", "geography", "source_file", "table_id"}:
                    profile_values[column] = row[column]
    profile = pd.DataFrame([profile_values])

    long = pd.concat(long_records, ignore_index=True)
    long = long.sort_values(
        ["year", "geography", "table_id", "category", "label", "measure"]
    ).reset_index(drop=True)

    profile_output.parent.mkdir(parents=True, exist_ok=True)
    long_output.parent.mkdir(parents=True, exist_ok=True)
    profile.to_csv(profile_output, index=False)
    long.to_csv(long_output, index=False)
    return profile, long


def merge_acs_with_bls_onet(
    acs_profile: pd.DataFrame,
    bls_onet_path: Path,
    geography: str,
    output_path: Path,
) -> tuple[pd.DataFrame, int]:
    """Left-join the annual statewide ACS snapshot to BLS/O*NET records."""
    if not bls_onet_path.is_file():
        raise FileNotFoundError(
            f"BLS/O*NET merged file does not exist: {bls_onet_path}"
        )
    bls_onet = pd.read_csv(bls_onet_path)
    if "year" not in bls_onet.columns:
        raise ValueError("BLS/O*NET file is missing required 'year' column.")

    acs = acs_profile.loc[
        acs_profile["geography"].astype("string").str.casefold()
        == geography.casefold()
    ].copy()
    if acs.empty:
        raise ValueError(
            f"No ACS profile was found for geography {geography!r}; available "
            f"values: {acs_profile['geography'].drop_duplicates().tolist()}."
        )
    acs = acs.drop(columns=["geography", "source_file"], errors="ignore")
    acs = acs.rename(columns={"year": "acs_year"})
    acs["year"] = acs["acs_year"]

    merged = bls_onet.merge(
        acs,
        on="year",
        how="left",
        validate="many_to_one",
        indicator="_acs_match",
    )
    matched_rows = int(merged["_acs_match"].eq("both").sum())
    merged = merged.drop(columns="_acs_match")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output_path, index=False)
    return merged, matched_rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Process Illinois ACS downloads and join them to BLS/O*NET data."
    )
    parser.add_argument(
        "--acs-dir",
        type=Path,
        default=Path("data/external/ACS"),
        help="Folder containing the five ACS Illinois workbooks.",
    )
    parser.add_argument(
        "--profile-output",
        type=Path,
        default=Path("data/processed/acs_illinois_profile.csv"),
    )
    parser.add_argument(
        "--long-output",
        type=Path,
        default=Path("data/processed/acs_illinois_long.csv"),
    )
    parser.add_argument(
        "--bls-onet",
        type=Path,
        default=Path("data/processed/bls_onet_merged.csv"),
    )
    parser.add_argument(
        "--merged-output",
        type=Path,
        default=Path("data/processed/bls_onet_acs_merged.csv"),
    )
    parser.add_argument("--geography", default="Illinois")
    parser.add_argument(
        "--skip-bls-onet-join",
        action="store_true",
        help="Create only ACS profile and long-format outputs.",
    )
    args = parser.parse_args()

    profile, _ = create_acs_profiles(
        args.acs_dir, args.profile_output, args.long_output
    )
    print(
        f"Saved ACS profiles for {len(profile):,} geography/year row(s) to "
        f"{args.profile_output}"
    )

    if not args.skip_bls_onet_join:
        merged, matched_rows = merge_acs_with_bls_onet(
            profile,
            args.bls_onet,
            args.geography,
            args.merged_output,
        )
        args.merged_output.parent.mkdir(parents=True, exist_ok=True)
        merged.to_csv(args.merged_output, index=False)
        print(
            f"Matched ACS {args.geography} data to {matched_rows:,} BLS/O*NET "
            f"rows; saved to {args.merged_output}"
        )


if __name__ == "__main__":
    main()
