# Import libraries for file paths, timestamps, CSV processing, and logging
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import logging

# Find the project root by moving two levels up from this Python script
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Define the locations of raw CSV files, Bronze output, and logs
SOURCE_DIR = PROJECT_DIR / "data" / "raw" / "olist"
BRONZE_DIR = PROJECT_DIR / "data" / "bronze" / "olist"
LOG_DIR = PROJECT_DIR / "logs"

# Create Bronze and logs folders if they don't already exist
BRONZE_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Configure logging to record timestamps, success messages, and errors
logging.basicConfig(
    filename=LOG_DIR / "bronze_ingestion.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# Find all CSV files in the raw Olist folder and sort them by filename
csv_files = sorted(SOURCE_DIR.glob("*.csv"))

# Stop execution if no CSV files are found
if not csv_files:
    raise FileNotFoundError(
        f"No CSV files found in {SOURCE_DIR}"
    )

# Create an empty list to store the ingestion results for each file
ingestion_results = []

# Process each CSV file one by one
for file_path in csv_files:

    # Try processing the file; handle errors in the except block
    try:
        print(f"Processing: {file_path.name}")

        # Read the current CSV file into a pandas DataFrame
        df = pd.read_csv(file_path)

        # Count the original number of rows before ingestion
        source_count = len(df)

        # Add a column identifying which CSV file each record came from
        df["_source_file"] = file_path.name

        # Add the current UTC ingestion timestamp to every record
        df["_ingestion_timestamp"] = (
            datetime.now(timezone.utc).isoformat()
        )

        # Define the destination path using the original CSV filename
        output_path = BRONZE_DIR / file_path.name

        # Save the DataFrame to Bronze without including the pandas row index
        df.to_csv(output_path, index=False)

        # Read the saved Bronze file and count its rows for validation
        output_count = len(pd.read_csv(output_path))

        # Raise an error if source and Bronze row counts do not match
        if source_count != output_count:
            raise ValueError(
                f"Row count mismatch for {file_path.name}"
            )

        # Write a success message and row counts to the log file
        logging.info(
            "SUCCESS | %s | source=%s | bronze=%s",
            file_path.name,
            source_count,
            output_count
        )

        # Store the successful file's details for the audit report
        ingestion_results.append({
            "file": file_path.name,
            "source_rows": source_count,
            "bronze_rows": output_count,
            "status": "SUCCESS"
        })

        # Display the filename and number of successfully ingested rows
        print(
            f"SUCCESS: {file_path.name} | "
            f"Rows: {source_count}"
        )

    # If processing fails, capture the error and continue with the next file
    except Exception as error:

        # Record the error and its traceback in the log file
        logging.exception(
            "FAILED | %s | %s",
            file_path.name,
            error
        )

        # Store the failed file's details for the audit report
        ingestion_results.append({
            "file": file_path.name,
            "source_rows": None,
            "bronze_rows": None,
            "status": "FAILED"
        })

        # Display the failed filename and error message
        print(f"FAILED: {file_path.name} | {error}")

# Convert the list of ingestion results into a pandas DataFrame
audit_df = pd.DataFrame(ingestion_results)

# Define where the ingestion audit report will be saved
audit_path = LOG_DIR / "bronze_ingestion_audit.csv"

# Save the audit report as CSV without the pandas row index
audit_df.to_csv(audit_path, index=False)

# Display the final ingestion summary in the terminal
print("\nBronze ingestion completed.")
print(audit_df.to_string(index=False))

# Stop with an error status if at least one file failed ingestion
if (audit_df["status"] == "FAILED").any():
    raise SystemExit("One or more files failed ingestion.")