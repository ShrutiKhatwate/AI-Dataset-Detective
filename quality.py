import pandas as pd


def calculate_quality_score(df):
    """Calculate a basic dataset quality score out of 100."""

    if df.empty or len(df.columns) == 0:
        return 0

    total_cells = df.size

    if total_cells == 0:
        return 0

    missing = int(df.isna().sum().sum())
    missing_percentage = (missing / total_cells) * 100

    duplicate_percentage = (
        df.duplicated().sum() / len(df)
    ) * 100

    score = 100 - (
        missing_percentage * 0.5
        + duplicate_percentage * 0.5
    )

    return round(max(0, min(100, score)), 2)


def get_quality_details(df):
    """Return detailed data quality information."""

    total_cells = df.size

    if total_cells == 0:
        return {
            "score": 0,
            "missing_values": 0,
            "duplicate_rows": 0,
            "missing_percentage": 0
        }

    missing = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())

    return {
        "score": calculate_quality_score(df),
        "missing_values": missing,
        "duplicate_rows": duplicates,
        "missing_percentage": round(
            missing / total_cells * 100, 2
        )
    }