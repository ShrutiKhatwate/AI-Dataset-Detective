import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.figure_factory as ff

from modules.profiler import profile_dataset

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Dataset Detective",
    page_icon="🔎",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.main-title {
    font-size: 38px;
    font-weight: bold;
    color: #38BDF8;
}
.subtitle {
    font-size: 17px;
    color: gray;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<p class="main-title">🔎 AI Dataset Detective</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Your intelligent data analysis and cleaning assistant</p>',
    unsafe_allow_html=True
)

st.divider()

# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "📂 Upload your dataset",
    type=["csv", "xlsx", "xls"]
)

if uploaded_file is None:
    st.info("Please upload a CSV or Excel dataset to begin.")
    st.stop()

# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

try:
    if uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    if df.empty:
        st.error("The uploaded dataset is empty.")
        st.stop()

    st.success("Dataset uploaded successfully!")

except Exception as error:
    st.error(f"File loading error: {error}")
    st.stop()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🔎 Navigation")

section = st.sidebar.radio(
    "Choose Analysis",
    [
        "Dashboard",
        "Dataset Preview",
        "Data Profiling",
        "Data Quality",
        "Missing Values",
        "Outlier Detection",
        "Data Visualization",
        "Correlation Analysis",
        "Data Cleaning",
        "Download Results"
    ]
)

# --------------------------------------------------
# COMMON DATA
# --------------------------------------------------

numeric_columns = df.select_dtypes(
    include=np.number
).columns.tolist()

categorical_columns = df.select_dtypes(
    include=["object", "category", "string"]
).columns.tolist()

missing_total = int(df.isna().sum().sum())
duplicate_total = int(df.duplicated().sum())

# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if section == "Dashboard":

    st.header("📊 Dataset Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Rows", len(df))
    col2.metric("Total Columns", len(df.columns))
    col3.metric("Missing Values", missing_total)
    col4.metric("Duplicate Rows", duplicate_total)

    st.divider()

    st.subheader("Dataset Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Numerical Columns**")
        st.write(len(numeric_columns))

        st.write("**Categorical Columns**")
        st.write(len(categorical_columns))

    with col2:
        st.write("**Memory Usage**")
        memory = df.memory_usage(deep=True).sum() / 1024
        st.write(f"{memory:.2f} KB")

        st.write("**Dataset Shape**")
        st.write(df.shape)

    st.subheader("Column Information")

    info_df = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isna().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(info_df, use_container_width=True)

# --------------------------------------------------
# DATASET PREVIEW
# --------------------------------------------------

elif section == "Dataset Preview":

    st.header("📋 Dataset Preview")

    st.write("First 10 rows")
    st.dataframe(df.head(10), use_container_width=True)

    st.write("Last 10 rows")
    st.dataframe(df.tail(10), use_container_width=True)

    st.subheader("Complete Dataset")

    st.dataframe(df, use_container_width=True)

# --------------------------------------------------
# DATA PROFILING
# --------------------------------------------------

elif section == "Data Profiling":

    st.header("📈 Dataset Profiling")

    result = profile_dataset(df)

    st.metric("Total Rows", result["rows"])
    st.metric("Total Columns", result["columns"])
    st.metric("Missing Values", result["missing_values"])

    st.subheader("Data Types")

    dtype_df = pd.DataFrame({
        "Column": result["data_types"].keys(),
        "Data Type": result["data_types"].values()
    })

    st.dataframe(dtype_df, use_container_width=True)

    if numeric_columns:

        st.subheader("Numerical Statistics")

        st.dataframe(
            df[numeric_columns].describe().T,
            use_container_width=True
        )

    if categorical_columns:

        st.subheader("Categorical Statistics")

        st.dataframe(
            df[categorical_columns].describe().T,
            use_container_width=True
        )

# --------------------------------------------------
# DATA QUALITY
# --------------------------------------------------

elif section == "Data Quality":

    st.header("🛡️ Data Quality Analysis")

    quality_df = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isna().sum().values,
        "Missing Percentage": (
            df.isna().mean().values * 100
        ).round(2),
        "Unique Values": df.nunique().values,
        "Data Type": df.dtypes.astype(str).values
    })

    st.dataframe(
        quality_df,
        use_container_width=True
    )

    st.subheader("Quality Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Missing Cells", missing_total)
    col2.metric("Duplicate Rows", duplicate_total)

    complete_cells = df.size - missing_total

    completeness = (
        complete_cells / df.size * 100
        if df.size else 0
    )

    col3.metric("Completeness", f"{completeness:.2f}%")

    st.subheader("Potential Issues")

    if missing_total > 0:
        st.warning("Missing values detected in the dataset.")
    else:
        st.success("No missing values detected.")

    if duplicate_total > 0:
        st.warning(f"{duplicate_total} duplicate rows detected.")
    else:
        st.success("No duplicate rows detected.")

# --------------------------------------------------
# MISSING VALUE ANALYSIS
# --------------------------------------------------

elif section == "Missing Values":

    st.header("🔍 Missing Value Analysis")

    missing_df = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isna().sum().values,
        "Missing Percentage": (
            df.isna().mean().values * 100
        ).round(2)
    })

    missing_df = missing_df[
        missing_df["Missing Values"] > 0
    ]

    if missing_df.empty:

        st.success("Excellent! No missing values found.")

    else:

        st.dataframe(
            missing_df,
            use_container_width=True
        )

        fig = px.bar(
            missing_df,
            x="Column",
            y="Missing Values",
            color="Missing Values",
            title="Missing Values by Column"
        )

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# OUTLIER DETECTION
# --------------------------------------------------

elif section == "Outlier Detection":

    st.header("🚨 Outlier Detection")

    if not numeric_columns:

        st.info("No numerical columns available.")

    else:

        selected_column = st.selectbox(
            "Select a numerical column",
            numeric_columns
        )

        values = df[selected_column].dropna()

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)

        iqr = q3 - q1

        lower_limit = q1 - 1.5 * iqr
        upper_limit = q3 + 1.5 * iqr

        outliers = values[
            (values < lower_limit) |
            (values > upper_limit)
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric("Outliers", len(outliers))
        col2.metric("Lower Limit", round(lower_limit, 2))
        col3.metric("Upper Limit", round(upper_limit, 2))

        fig = px.box(
            df,
            y=selected_column,
            title=f"Outlier Analysis: {selected_column}"
        )

        st.plotly_chart(fig, use_container_width=True)

        if len(outliers) > 0:
            st.warning("Potential outliers detected.")

            st.dataframe(
                df.loc[outliers.index],
                use_container_width=True
            )
        else:
            st.success("No outliers detected.")

# --------------------------------------------------
# DATA VISUALIZATION
# --------------------------------------------------

elif section == "Data Visualization":

    st.header("📊 Interactive Data Visualization")

    if numeric_columns:

        selected_column = st.selectbox(
            "Select numerical column",
            numeric_columns
        )

        chart_type = st.selectbox(
            "Select chart type",
            [
                "Histogram",
                "Bar Chart",
                "Box Plot",
                "Line Chart"
            ]
        )

        if chart_type == "Histogram":

            fig = px.histogram(
                df,
                x=selected_column,
                title=f"Distribution of {selected_column}"
            )

        elif chart_type == "Bar Chart":

            fig = px.bar(
                df.reset_index(),
                x="index",
                y=selected_column,
                title=f"{selected_column} Bar Chart"
            )

        elif chart_type == "Box Plot":

            fig = px.box(
                df,
                y=selected_column,
                title=f"{selected_column} Box Plot"
            )

        else:

            fig = px.line(
                df,
                y=selected_column,
                title=f"{selected_column} Trend"
            )

        st.plotly_chart(fig, use_container_width=True)

    else:

        st.info("No numerical columns available.")

    if categorical_columns:

        st.subheader("Categorical Data Visualization")

        category = st.selectbox(
            "Select categorical column",
            categorical_columns
        )

        counts = (
            df[category]
            .fillna("Missing")
            .value_counts()
            .head(15)
            .reset_index()
        )

        counts.columns = [category, "Count"]

        fig = px.pie(
            counts,
            names=category,
            values="Count",
            title=f"Distribution of {category}"
        )

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# CORRELATION ANALYSIS
# --------------------------------------------------

elif section == "Correlation Analysis":

    st.header("🔗 Correlation Analysis")

    if len(numeric_columns) < 2:

        st.info("At least two numerical columns are required.")

    else:

        correlation = df[numeric_columns].corr()

        fig = px.imshow(
            correlation,
            text_auto=True,
            color_continuous_scale="RdBu_r",
            title="Correlation Heatmap",
            aspect="auto",
            zmin=-1,
            zmax=1
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Correlation Values")

        st.dataframe(
            correlation,
            use_container_width=True
        )

# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

elif section == "Data Cleaning":

    st.header("🧹 Data Cleaning")

    cleaned_df = df.copy()

    st.subheader("Choose Cleaning Options")

    remove_duplicates = st.checkbox(
        "Remove duplicate rows"
    )

    fill_missing = st.checkbox(
        "Fill missing values"
    )

    drop_missing = st.checkbox(
        "Remove rows containing missing values"
    )

    if fill_missing:

        fill_method = st.selectbox(
            "Select filling method",
            [
                "Mean / Mode",
                "Median / Mode",
                "Zero"
            ]
        )

    if st.button("🚀 Clean Dataset"):

        if remove_duplicates:
            cleaned_df = cleaned_df.drop_duplicates()

        if fill_missing:

            for column in cleaned_df.columns:

                if cleaned_df[column].isna().any():

                    if pd.api.types.is_numeric_dtype(
                        cleaned_df[column]
                    ):

                        if fill_method == "Mean / Mode":
                            value = cleaned_df[column].mean()

                        elif fill_method == "Median / Mode":
                            value = cleaned_df[column].median()

                        else:
                            value = 0

                        cleaned_df[column] = (
                            cleaned_df[column].fillna(value)
                        )

                    else:

                        mode = cleaned_df[column].mode()

                        if not mode.empty:
                            value = mode.iloc[0]
                        else:
                            value = "Unknown"

                        cleaned_df[column] = (
                            cleaned_df[column].fillna(value)
                        )

        if drop_missing:
            cleaned_df = cleaned_df.dropna()

        st.session_state["cleaned_df"] = cleaned_df

        st.success("Dataset cleaning completed!")

        col1, col2 = st.columns(2)

        col1.metric("Original Rows", len(df))
        col2.metric("Cleaned Rows", len(cleaned_df))

        st.subheader("Cleaned Dataset Preview")

        st.dataframe(
            cleaned_df.head(20),
            use_container_width=True
        )

        st.write(
            "Remaining Missing Values:",
            int(cleaned_df.isna().sum().sum())
        )

# --------------------------------------------------
# DOWNLOAD RESULTS
# --------------------------------------------------

elif section == "Download Results":

    st.header("📥 Download Analysis Results")

    result_df = st.session_state.get(
        "cleaned_df",
        df
    )

    st.write("Download your dataset and analysis.")

    csv_data = result_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Dataset as CSV",
        data=csv_data,
        file_name="cleaned_dataset.csv",
        mime="text/csv"
    )

    st.subheader("Download Dataset Profile")

    profile = profile_dataset(result_df)

    profile_df = pd.DataFrame({
        "Column": list(profile["data_types"].keys()),
        "Data Type": list(profile["data_types"].values()),
        "Missing Values": result_df.isna().sum().values,
        "Unique Values": result_df.nunique().values
    })

    st.download_button(
        label="📊 Download Profile as CSV",
        data=profile_df.to_csv(index=False).encode("utf-8"),
        file_name="dataset_profile.csv",
        mime="text/csv"
    )

    st.subheader("Download as Excel")

    import io

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        result_df.to_excel(
            writer,
            sheet_name="Cleaned Data",
            index=False
        )

        profile_df.to_excel(
            writer,
            sheet_name="Dataset Profile",
            index=False
        )

    st.download_button(
        label="📥 Download Excel Report",
        data=excel_buffer.getvalue(),
        file_name="dataset_analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "🔎 AI Dataset Detective | Intelligent Data Analysis Platform"
)