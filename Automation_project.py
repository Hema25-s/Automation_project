import streamlit as st
import pandas as pd
import plotly.express as px
import io

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="MergeX | Smart CSV Merger",
    page_icon="🔗",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #0E1117;
    color: white;
}

.main-title {
    font-size: 42px;
    font-weight: bold;
    color: #00D4FF;
    text-align: center;
}

.subtitle {
    text-align: center;
    color: #AAAAAA;
    font-size: 17px;
}

div[data-testid="stMetric"] {
    background-color: #1C2333;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #303B50;
}

.stButton>button {
    background-color: #00A6D6;
    color: white;
    border-radius: 8px;
    width: 100%;
    height: 45px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">🔗 MergeX</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Smart CSV Merger & Data Integration Platform</div>',
    unsafe_allow_html=True
)

st.write("")

st.info(
    "Upload multiple CSV files, analyze their structure, "
    "merge datasets and download your final file."
)


# ---------------- FILE UPLOAD ----------------

st.sidebar.title("⚙️ MergeX Settings")

st.sidebar.markdown("### Upload Your Datasets")

uploaded_files = st.sidebar.file_uploader(
    "Choose CSV files",
    type=["csv"],
    accept_multiple_files=True
)


if uploaded_files:

    dfs = []
    file_names = []

    # ---------------- READ FILES ----------------

    for file in uploaded_files:

        try:
            df = pd.read_csv(file)

            dfs.append(df)
            file_names.append(file.name)

        except Exception as e:
            st.error(f"Error reading {file.name}: {e}")

    if dfs:

        st.success(f"Successfully loaded {len(dfs)} CSV files!")

        # ---------------- DASHBOARD METRICS ----------------

        total_rows = sum(len(df) for df in dfs)

        total_columns = len(
            set().union(*(set(df.columns) for df in dfs))
        )

        common_columns = set(dfs[0].columns)

        for df in dfs[1:]:
            common_columns &= set(df.columns)

        unique_columns = set().union(
            *(set(df.columns) for df in dfs)
        ) - common_columns

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("📁 Total Files", len(dfs))

        col2.metric("📊 Total Rows", total_rows)

        col3.metric("📌 Unique Columns", total_columns)

        col4.metric("🔗 Common Columns", len(common_columns))


        # ---------------- FILE DETAILS ----------------

        st.markdown("## 📂 Uploaded File Analysis")

        file_details = pd.DataFrame({
            "File Name": file_names,
            "Rows": [len(df) for df in dfs],
            "Columns": [len(df.columns) for df in dfs],
            "Missing Values": [
                int(df.isnull().sum().sum()) for df in dfs
            ]
        })

        st.dataframe(
            file_details,
            use_container_width=True,
            hide_index=True
        )


        # ---------------- COLUMN ANALYSIS ----------------

        st.markdown("## 🔍 Smart Column Detection")

        col1, col2 = st.columns(2)

        with col1:
            st.success("Common Columns")

            st.write(
                ", ".join(sorted(common_columns))
                if common_columns else "No common columns found."
            )

        with col2:
            st.warning("Unique Columns")

            st.write(
                ", ".join(sorted(unique_columns))
                if unique_columns else "No unique columns found."
            )


        # ---------------- DATA PREVIEW ----------------

        st.markdown("## 👀 Dataset Preview")

        selected_file = st.selectbox(
            "Select a file to preview",
            file_names
        )

        selected_index = file_names.index(selected_file)

        st.dataframe(
            dfs[selected_index].head(10),
            use_container_width=True
        )


        # ---------------- MERGE OPTIONS ----------------

        st.markdown("## ⚡ Merge Configuration")

        merge_type = st.radio(
            "Select Merge Strategy",
            [
                "Row-wise Merge",
                "Column-wise Merge"
            ],
            horizontal=True
        )

        if merge_type == "Row-wise Merge":

            st.caption(
                "Combines datasets vertically by stacking rows. "
                "Columns are aligned by column name."
            )

        else:

            st.caption(
                "Combines datasets horizontally by placing "
                "columns side by side. Rows are aligned by index."
            )


        remove_duplicates = st.checkbox(
            "Remove duplicate rows after merging",
            value=False
        )

        if st.button("🚀 Merge My Datasets"):

            with st.spinner("Processing your datasets..."):

                if merge_type == "Row-wise Merge":

                    result = pd.concat(
                        dfs,
                        axis=0,
                        ignore_index=True,
                        sort=False
                    )

                else:

                    result = pd.concat(
                        dfs,
                        axis=1
                    )

                if remove_duplicates:
                    result = result.drop_duplicates()

                st.session_state["merged_data"] = result

            st.success("🎉 Your datasets have been merged successfully!")


        # ---------------- MERGED RESULT ----------------

        if "merged_data" in st.session_state:

            result = st.session_state["merged_data"]

            st.markdown("---")

            st.markdown("## 📈 Merge Results Dashboard")

            col1, col2, col3 = st.columns(3)

            col1.metric("Final Rows", result.shape[0])

            col2.metric("Final Columns", result.shape[1])

            col3.metric(
                "Missing Values",
                int(result.isnull().sum().sum())
            )

            st.markdown("### 📋 Merged Dataset")

            st.dataframe(
                result,
                use_container_width=True
            )


            # ---------------- VISUALIZATION ----------------

            st.markdown("### 📊 Dataset Visualization")

            missing_data = result.isnull().sum()

            missing_data = missing_data[
                missing_data > 0
            ]

            if not missing_data.empty:

                fig = px.bar(
                    x=missing_data.index,
                    y=missing_data.values,
                    labels={
                        "x": "Columns",
                        "y": "Missing Values"
                    },
                    title="Missing Values by Column"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.success(
                    "Excellent! No missing values found."
                )


            # ---------------- DOWNLOAD ----------------

            st.markdown("## 📥 Download Your Dataset")

            csv_data = result.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="⬇️ Download Merged CSV",
                data=csv_data,
                file_name="MergeX_Final_Dataset.csv",
                mime="text/csv"
            )


else:

    st.markdown("## 🌟 Welcome to MergeX")

    st.write(
        "Start by uploading two or more CSV files "
        "using the sidebar."
    )

    st.markdown("""
    ### What can you do with MergeX?

    - 🔗 Combine multiple datasets.
    - 🔍 Identify common and unique columns.
    - 📊 Analyze dataset statistics.
    - 🧹 Remove duplicate records.
    - 📥 Download merged datasets.
    """)


# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown(
    "<center>🚀 MergeX | Built with Python, Pandas & Streamlit</center>",
    unsafe_allow_html=True
)
