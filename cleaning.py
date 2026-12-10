import pandas as pd


def remove_duplicates(df):
    """Remove duplicate rows."""
    return df.drop_duplicates().copy()


def fill_missing_values(df, method="median"):
    """Fill missing numerical and categorical values."""

    cleaned_df = df.copy()

    numeric_columns = cleaned_df.select_dtypes(
        include="number"
    ).columns

    categorical_columns = cleaned_df.select_dtypes(
        include=["object", "category", "string", "bool"]
    ).columns

    for column in numeric_columns:
        if cleaned_df[column].isna().any():

            if method == "median":
                value = cleaned_df[column].median()

            elif method == "mean":
                value = cleaned_df[column].mean()

            else:
                continue

            if pd.notna(value):
                cleaned_df[column] = (
                    cleaned_df[column].fillna(value)
                )

    for column in categorical_columns:
        if cleaned_df[column].isna().any():
            cleaned_df[column] = (
                cleaned_df[column].fillna("Unknown")
            )

    return cleaned_df


def drop_missing_rows(df):
    """Remove rows containing missing values."""
    return df.dropna().copy()