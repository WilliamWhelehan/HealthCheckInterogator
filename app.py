import os
import zipfile
import pandas as pd
import streamlit as st

# Set up page configuration
st.set_page_config(
    page_title="Appian Performance Analyzer", page_icon="📊", layout="wide"
)

st.title("📊 Appian Performance Analyzer")
st.caption(
    "Upload your Appian Health Check ZIP to save it locally and analyze performance."
)

st.divider()

# Ensure the local data directory exists
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# Sidebar for file upload
st.sidebar.header("Data Ingestion")
uploaded_file = st.sidebar.file_uploader(
    "Upload Health Check ZIP", type=["zip"]
)

if uploaded_file is not None:
    # Define the save path within the app's folder structure
    save_path = os.path.join(DATA_DIR, uploaded_file.name)
    
    # Save the file to the data directory (overwrites if it already exists)
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        
    st.sidebar.success(f"✅ File saved to `{save_path}`")

    try:
        # Open the zip file directly from the saved disk location
        with zipfile.ZipFile(save_path, 'r') as z:
            all_files = z.namelist()
            csv_files = [f for f in all_files if f.endswith(".csv")]

            if not csv_files:
                st.error(
                    "No CSV files found in the ZIP. Please ensure this is a valid Appian export."
                )
            else:
                # Let the user select which log/metric file to inspect
                selected_file = st.sidebar.selectbox(
                    "Select a log file to view", csv_files
                )

                # Read ONLY the selected CSV file into a Pandas DataFrame
                with z.open(selected_file) as f:
                    df = pd.read_csv(f)

                # Main Layout: Display Data Insights
                st.header(f"📄 Inspecting: `{selected_file.split('/')[-1]}`")

                # Metrics overview card
                file_size_mb = os.path.getsize(save_path) / (1024 * 1024)
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Rows", f"{df.shape[0]:,}")
                col2.metric("Total Columns", df.shape[1])
                col3.metric("Saved File Size", f"{file_size_mb:.2f} MB")

                # Data Preview Section
                st.subheader("Data Preview (First 10 Rows)")
                st.dataframe(df.head(10), use_container_width=True)

                # Schema Section
                st.subheader("Column Data Types")
                schema_df = pd.DataFrame(
                    {"Data Type": df.dtypes.astype(str)}
                ).reset_index()
                schema_df.columns = ["Column Name", "Data Type"]
                st.table(schema_df)

    except zipfile.BadZipFile:
        st.error("The specified file is not a valid or readable ZIP archive.")
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")
else:
    # Landing state when no file is uploaded
    st.info("💡 Please upload an Appian Health Check ZIP in the sidebar. It will be saved to your local `data/` folder.")