import pandas as pd


def detect_outliers(df):
    """Detect numerical outliers using the IQR method."""

    results = {}

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        series = df[column].dropna()

        if series.empty:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)

        iqr = q3 - q1

        lower_limit = q1 - 1.5 * iqr
        upper_limit = q3 + 1.5 * iqr

        outliers = series[
            (series < lower_limit) |
            (series > upper_limit)
        ]

        results[column] = {
            "outlier_count": int(len(outliers)),
            "lower_limit": round(float(lower_limit), 2),
            "upper_limit": round(float(upper_limit), 2),
            "outlier_values": outliers.tolist()
        }

    return results
