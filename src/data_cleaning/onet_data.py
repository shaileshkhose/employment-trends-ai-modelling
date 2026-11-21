"""Prepare O*NET skill, knowledge, and activity features for employment analysis."""

import argparse
import re
from pathlib import Path

import pandas as pd

FEATURE_FILES = {
    "essential_skills": "Essential Skills.xlsx",
    "knowledge": "Knowledge.xlsx",
    "work_activities": "Work Activities.xlsx",
}
FEATURE_COLUMNS = [
    "onet_soc_code",
    "title",
    "element_id",
    "element_name",
    "scale_id",
    "data_value",
    "recommend_suppress",
    "not_relevant",
]


def _column_name(column: object) -> str:
    value = str(column).strip().lower().replace("o*net", "onet")
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")


def normalize_soc_code(values: pd.Series) -> pd.Series:
    """Map O*NET extension codes and BLS SOC codes to six-digit SOC keys."""
    codes = values.astype("string").str.strip()
    matched = codes.str.extract(r"^(\d{2}-\d{4})(?:\.\d{2})?$", expand=False)
    return matched.astype("string")


def _slug(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def _read_feature_file(path: Path, category: str) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"O*NET {category} file does not exist: {path}")

    frame = pd.read_excel(path)
    frame.columns = [_column_name(column) for column in frame.columns]
    missing = set(FEATURE_COLUMNS).difference(frame.columns)
    if missing:
        raise ValueError(
            f"{path.name} is missing required columns: {', '.join(sorted(missing))}"
        )

    frame = frame[FEATURE_COLUMNS].copy()
    frame["soc_code"] = normalize_soc_code(frame["onet_soc_code"])
    invalid_codes = frame["soc_code"].isna()
    if invalid_codes.any():
        examples = frame.loc[invalid_codes, "onet_soc_code"].head(5).tolist()
        raise ValueError(
            f"{path.name} contains {int(invalid_codes.sum())} invalid O*NET SOC "
            f"codes; examples: {examples}"
        )

    frame["scale_id"] = frame["scale_id"].astype("string").str.strip().str.upper()
    frame = frame.loc[frame["scale_id"].isin({"IM", "LV"})].copy()
    frame["data_value"] = pd.to_numeric(frame["data_value"], errors="coerce")

    suppressed = frame["recommend_suppress"].astype("string").str.strip().str.upper()
    not_relevant = frame["not_relevant"].astype("string").str.strip().str.upper()
    frame.loc[suppressed.eq("Y") | not_relevant.eq("Y"), "data_value"] = pd.NA
    frame = frame.dropna(subset=["data_value"])
    if frame.empty:
        raise ValueError(f"{path.name} has no usable importance or level scores.")

    frame["element_id"] = frame["element_id"].astype("string").str.strip()
    frame["element_name"] = frame["element_name"].astype("string").str.strip()
    frame["title"] = frame["title"].astype("string").str.strip()
    frame["feature_name"] = (
        f"onet_{category}__"
        + frame["element_id"].map(_slug)
        + "_"
        + frame["element_name"].map(_slug)
        + "__"
        + frame["scale_id"].str.lower()
    )
    return frame


def _category_features(frame: pd.DataFrame, category: str) -> pd.DataFrame:
    profile = (
        frame.groupby("soc_code", as_index=False)
        .agg(
            onet_profile_count=("onet_soc_code", "nunique"),
            onet_title=(
                "title",
                lambda titles: titles.mode().iloc[0] if not titles.mode().empty else pd.NA,
            ),
        )
    )

    per_element = (
        frame.groupby(
            ["soc_code", "element_id", "element_name", "scale_id", "feature_name"],
            as_index=False,
        )["data_value"]
        .mean()
    )
    element_wide = per_element.pivot(
        index="soc_code", columns="feature_name", values="data_value"
    ).reset_index()
    element_wide.columns.name = None

    category_average = (
        per_element.groupby(["soc_code", "scale_id"])["data_value"]
        .mean()
        .unstack("scale_id")
        .rename(
            columns={
                "IM": f"onet_{category}_importance_mean",
                "LV": f"onet_{category}_level_mean",
            }
        )
    )
    category_average.columns.name = None
    combined = profile.merge(element_wide, on="soc_code", validate="one_to_one")
    combined = combined.merge(
        category_average, on="soc_code", validate="one_to_one"
    )
    return combined


def create_onet_features(input_dir: Path) -> pd.DataFrame:
    """Build one row per six-digit SOC code from the three O*NET profile files."""
    if not input_dir.is_dir():
        raise FileNotFoundError(f"O*NET input directory does not exist: {input_dir}")

    categories = {
        category: _category_features(
            _read_feature_file(input_dir / filename, category), category
        )
        for category, filename in FEATURE_FILES.items()
    }

    title_rows = pd.concat(
        [
            category_data[["soc_code", "onet_title"]]
            for category_data in categories.values()
        ],
        ignore_index=True,
    )
    titles = (
        title_rows.groupby("soc_code", as_index=False)
        .agg(
            onet_title=(
                "onet_title",
                lambda values: values.mode().iloc[0] if not values.mode().empty else pd.NA,
            )
        )
    )

    combined = categories["essential_skills"].drop(columns="onet_title")
    for category in ("knowledge", "work_activities"):
        next_features = categories[category].drop(
            columns=["onet_profile_count", "onet_title"]
        )
        combined = combined.merge(
            next_features, on="soc_code", how="outer", validate="one_to_one"
        )
    combined = combined.merge(titles, on="soc_code", how="left", validate="one_to_one")

    combined = combined.sort_values("soc_code").reset_index(drop=True)
    if combined["soc_code"].duplicated().any():
        raise ValueError("O*NET feature output has duplicate SOC codes.")
    return combined


def merge_onet_with_bls(
    onet_features: pd.DataFrame, bls_path: Path
) -> tuple[pd.DataFrame, int]:
    """Left-join static O*NET features to the BLS occupation-year history."""
    if not bls_path.is_file():
        raise FileNotFoundError(f"BLS merged file does not exist: {bls_path}")

    bls = pd.read_csv(bls_path, dtype={"occ_code": "string"})
    required = {"occ_code", "year"}
    missing = required.difference(bls.columns)
    if missing:
        raise ValueError(
            f"BLS file is missing required columns: {', '.join(sorted(missing))}"
        )

    bls["soc_code"] = normalize_soc_code(bls["occ_code"])
    if "soc_code" not in onet_features.columns:
        raise ValueError("O*NET features are missing the SOC join key.")

    merged = bls.merge(
        onet_features,
        left_on="soc_code",
        right_on="soc_code",
        how="left",
        validate="many_to_one",
        indicator="_onet_match",
    )
    matched_rows = int(merged["_onet_match"].eq("both").sum())
    return merged.drop(columns="_onet_match"), matched_rows


def process_onet_directory(
    input_dir: Path,
    feature_output: Path,
    bls_path: Path | None = None,
    merged_output: Path | None = None,
) -> tuple[pd.DataFrame, int | None]:
    """Save O*NET feature data and optionally merge it with BLS employment data."""
    features = create_onet_features(input_dir)
    feature_output.parent.mkdir(parents=True, exist_ok=True)
    features.to_csv(feature_output, index=False)

    matched_rows: int | None = None
    if bls_path is not None:
        if merged_output is None:
            raise ValueError("merged_output is required when bls_path is provided.")
        merged, matched_rows = merge_onet_with_bls(features, bls_path)
        merged_output.parent.mkdir(parents=True, exist_ok=True)
        merged.to_csv(merged_output, index=False)
    return features, matched_rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build O*NET occupation features and optionally join BLS data."
    )
    parser.add_argument(
        "--onet-dir",
        type=Path,
        default=Path("data/external/ONET"),
        help="Folder containing Essential Skills, Knowledge, and Work Activities.",
    )
    parser.add_argument(
        "--features-output",
        type=Path,
        default=Path("data/processed/onet_occupation_features.csv"),
        help="Destination for one-row-per-SOC O*NET features.",
    )
    parser.add_argument(
        "--bls",
        type=Path,
        default=Path("data/processed/bls_illinois_merged.csv"),
        help="BLS occupation-year CSV to join.",
    )
    parser.add_argument(
        "--skip-bls-join",
        action="store_true",
        help="Create only the standalone O*NET feature file.",
    )
    parser.add_argument(
        "--merged-output",
        type=Path,
        default=Path("data/processed/bls_onet_merged.csv"),
        help="Destination for the joined BLS and O*NET dataset.",
    )
    args = parser.parse_args()

    bls_path = None if args.skip_bls_join else args.bls
    features, matched_rows = process_onet_directory(
        args.onet_dir,
        args.features_output,
        bls_path=bls_path,
        merged_output=args.merged_output if bls_path is not None else None,
    )
    print(
        f"Saved O*NET features for {len(features):,} SOC occupations to "
        f"{args.features_output}"
    )
    if matched_rows is not None:
        print(
            f"Matched O*NET features to {matched_rows:,} BLS occupation-year "
            f"rows; joined data saved to {args.merged_output}"
        )


if __name__ == "__main__":
    main()
