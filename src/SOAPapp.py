import streamlit as st
import polars as pl
from datetime import datetime, timedelta
from main import run_pysoap_engine # We'll tweak your main logic slightly to be 'UI friendly'

st.set_page_config(page_title="PySoap Dashboard", layout="wide")

st.title("🧼 PySoap: Automated Data Sanitization")
st.markdown("Upload your raw data to apply **TTL Scrubber** and **High-Speed Deduplication**.")

# --- SIDEBAR: USER CONFIGURATION ---
st.sidebar.header("Pipeline Settings")
ttl_days = st.sidebar.slider("TTL Threshold (Days)", 1, 1000, 365)
dedupe_cols = st.sidebar.multiselect(
    "Deduplication Keys",
    ["id", "name", "email", "status"],
    default=["id"]
)

# --- FILE UPLOADER ---
uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

if uploaded_file:
    # 1. READ DATA
    raw_df = pl.read_csv(uploaded_file)

    # 2. SHOW PREVIEW
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Raw Data Preview")
        st.dataframe(raw_df.head(10), use_container_width=True)

    # 3. RUN PIPELINE
    if st.button("🚀 Run PySoap Engine"):
        # We simulate the engine run here for the UI
        cutoff_date = datetime.now().date() - timedelta(days=ttl_days)

        # Transformation logic (Optimized with Polars)
        processed_df = (
            raw_df.with_columns(pl.col("last_accessed").str.to_date("%Y-%m-%d", strict=False))
            .unique(subset=dedupe_cols)
            .filter(pl.col("last_accessed") >= cutoff_date)
        )

        # 4. SHOW RESULTS & METRICS
        with col2:
            st.subheader("Cleaned Data Preview")
            st.dataframe(processed_df.head(10), use_container_width=True)

        # Metrics Row
        m1, m2, m3 = st.columns(3)
        m1.metric("Original Rows", len(raw_df))
        m2.metric("Cleaned Rows", len(processed_df))
        m3.metric("Records Removed", len(raw_df) - len(processed_df), delta_color="inverse")

        # DOWNLOAD BUTTON
        csv_data = processed_df.write_csv()
        st.download_button(
            label="📥 Download Cleaned CSV",
            data=csv_data,
            file_name="pysoap_cleaned_data.csv",
            mime="text/csv"
        )