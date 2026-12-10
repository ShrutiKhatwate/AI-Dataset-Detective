import pandas as pd


def get_numeric_columns(df):
    """Return all numerical columns."""
    return df.select_dtypes(include="number").columns.tolist()


def get_categorical_columns(df):
    """Return all categorical columns."""
    return df.select_dtypes(
        include=["object", "category", "string", "bool"]
    ).columns.tolist()


def profile_dataset(df):
    """Generate a detailed dataset profile."""

    numeric_columns = get_numeric_columns(df)
    categorical_columns = get_categorical_columns(df)

    profile = {
        # Basic information
        "rows": len(df),
        "columns": len(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),

        # Column information
        "data_types": df.dtypes.astype(str).to_dict(),
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,

        # Missing values by column
        "missing_by_column": (
            df.isna().sum().astype(int).to_dict()
        ),

        # Unique values
        "unique_values": df.nunique(dropna=True).to_dict(),

        # Numerical statistics
        "numeric_summary": (
            df[numeric_columns].describe().round(2).to_dict()
            if numeric_columns else {}
        ),

        # Categorical statistics
        "categorical_summary": (
            df[categorical_columns].describe().to_dict()
            if categorical_columns else {}
        )
    }

    return profile