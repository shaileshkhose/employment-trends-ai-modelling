"""Load and combine standardized employment, O*NET, and ACS CSV files."""

from pathlib import Path

import pandas as pd


def _read_csv(path: Path, required: set[str], label: str) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"{label} file does not exist: {path}")

    frame = pd.read_csv(path, dtype={"soc_code": "string"})
    frame.columns = (
        frame.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(
            f"{label} CSV is missing required columns: {', '.join(sorted(missing))}"
        )
    if frame.empty:
        raise ValueError(f"{label} CSV contains no rows: {path}")
    return frame


def _normalize_soc(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["soc_code"] = result["soc_code"].astype("string").str.strip()
    invalid = result["soc_code"].isna() | result["soc_code"].eq("")
    if invalid.any():
        raise ValueError(f"Source contains {int(invalid.sum())} rows with no SOC code.")
    return result


def _assert_unique(frame: pd.DataFrame, keys: list[str], label: str) -> None:
    duplicates = frame.duplicated(keys, keep=False)
    if duplicates.any():
        examples = frame.loc[duplicates, keys].head(3).to_dict("records")
        raise ValueError(
            f"{label} has duplicate rows for merge key {keys}; examples: {examples}"
        )


def load_and_merge_data(
    employment_path: Path,
    onet_path: Path,
    acs_path: Path | None = None,
) -> pd.DataFrame:
    """Return one row per occupation-year after validating source merge keys.

    CSVs must use the standardized column names documented in the README.
    """
    employment = _normalize_soc(
        _read_csv(
            employment_path,
            {"soc_code", "year", "employment"},
            "Employment",
        )
    )
    onet = _normalize_soc(_read_csv(onet_path, {"soc_code"}, "O*NET"))

    employment["year"] = pd.to_numeric(employment["year"], errors="coerce")
    employment["employment"] = pd.to_numeric(
        employment["employment"], errors="coerce"
    )
    invalid_employment = employment[["year", "employment"]].isna().any(axis=1)
    if invalid_employment.any():
        raise ValueError(
            f"Employment CSV contains {int(invalid_employment.sum())} rows with "
            "a missing or non-numeric year/employment value."
        )
    employment["year"] = employment["year"].astype(int)
    _assert_unique(employment, ["soc_code", "year"], "Employment")
    _assert_unique(onet, ["soc_code"], "O*NET")

    combined = employment.merge(
        onet, on="soc_code", how="left", validate="many_to_one", indicator="_onet_match"
    )
    combined["onet_matched"] = combined["_onet_match"].eq("both")

    if acs_path is not None:
        acs = _normalize_soc(_read_csv(acs_path, {"soc_code"}, "ACS"))
        keys = ["soc_code"]
        if "year" in acs.columns:
            acs["year"] = pd.to_numeric(acs["year"], errors="coerce")
            invalid_year = acs["year"].isna()
            if invalid_year.any():
                raise ValueError(
                    f"ACS CSV contains {int(invalid_year.sum())} rows with a "
                    "missing or non-numeric year."
                )
            acs["year"] = acs["year"].astype(int)
            if "year" in combined.columns:
                keys.append("year")
        _assert_unique(acs, keys, "ACS")
        combined = combined.merge(
            acs,
            on=keys,
            how="left",
            validate="many_to_one",
            suffixes=("", "_acs"),
        )

    combined = combined.drop(columns="_onet_match")
    return combined.sort_values(["soc_code", "year"]).reset_index(drop=True)


def summarize_data_quality(data: pd.DataFrame) -> dict[str, object]:
    """Calculate concise, reproducible quality indicators for the merged data."""
    missing_percent = (
        data.isna().mean().mul(100).round(2).sort_values(ascending=False).to_dict()
    )
    return {
        "rows": int(len(data)),
        "columns": int(len(data.columns)),
        "duplicate_rows": int(data.duplicated().sum()),
        "onet_unmatched_rows": (
            int((~data["onet_matched"]).sum()) if "onet_matched" in data.columns else None
        ),
        "missing_percent": missing_percent,
        "year_min": int(data["year"].min()) if not data.empty else None,
        "year_max": int(data["year"].max()) if not data.empty else None,
        "occupations": int(data["soc_code"].nunique()),
    }
