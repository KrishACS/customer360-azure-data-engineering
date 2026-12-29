# Import libraries for handling file paths and processing CSV data
from pathlib import Path
import pandas as pd

# Find the main project folder by moving two levels up from this script
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Define the paths to the Bronze orders and customers CSV files
ORDERS_FILE = (
    PROJECT_DIR / "data" / "bronze" / "olist"
    / "olist_orders_dataset.csv"
)

CUSTOMERS_FILE = (
    PROJECT_DIR / "data" / "bronze" / "olist"
    / "olist_customers_dataset.csv"
)

# Define folders for cleaned Silver data and data quality reports
SILVER_DIR = PROJECT_DIR / "data" / "silver" / "olist"
LOG_DIR = PROJECT_DIR / "logs"

# Create these folders if they don't already exist
SILVER_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Read both CSV files as pandas DataFrames, treating columns as strings
orders = pd.read_csv(ORDERS_FILE, dtype="string")
customers = pd.read_csv(CUSTOMERS_FILE, dtype="string")

# Display the heading for the order data quality report
print("ORDER DATA QUALITY REPORT")
print("=" * 50)

# List the essential columns that must exist in the orders dataset
required_order_columns = [
    "order_id",
    "customer_id",
    "order_status",
    "order_purchase_timestamp"
]

# Identify any required columns missing from the orders DataFrame
missing_columns = [
    column for column in required_order_columns
    if column not in orders.columns
]

# Stop execution if one or more required columns are missing
if missing_columns:
    raise ValueError(
        f"Missing required order columns: {missing_columns}"
    )

# Count missing order IDs and customer IDs (important business identifiers)
missing_order_ids = orders["order_id"].isna().sum()
missing_customer_ids = orders["customer_id"].isna().sum()

# Count repeated order IDs, excluding the first occurrence
duplicate_order_ids = orders["order_id"].duplicated().sum()

# List the date columns that need to be converted into datetime values
date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

# Convert each available date column from text into datetime values
for column in date_columns:
    if column in orders.columns:
        orders[column] = pd.to_datetime(
            orders[column],
            errors="coerce"  # Invalid or unparseable dates become NaT (missing datetime)
        )

# Create a set of valid customer IDs from the customers dataset
# dropna() removes missing IDs; set() stores unique values for fast lookup
valid_customer_ids = set(
    customers["customer_id"].dropna()
)

# Identify orphan orders: orders whose customer_id is not found in customers
# notna() excludes orders with missing customer IDs from this check
# isin() checks whether each order's customer_id exists in valid_customer_ids
# ~ reverses the result, selecting IDs that are NOT found
# & combines both conditions (both must be True)
orphan_orders = orders[
    orders["customer_id"].notna()
    & ~orders["customer_id"].isin(valid_customer_ids)
]

# Create a dictionary containing the calculated data quality metrics
quality_report = {
    "total_orders": len(orders),
    "missing_order_ids": int(missing_order_ids),
    "missing_customer_ids": int(missing_customer_ids),
    "duplicate_order_ids": int(duplicate_order_ids),
    "orphan_orders": len(orphan_orders)
}

# Display the data quality metrics in the terminal
print("\nValidation results:")

# Loop through each metric and its value in the dictionary
for metric, value in quality_report.items():
    print(f"{metric}: {value}")

# Define the destination file for the validated Silver orders dataset
OUTPUT_FILE = SILVER_DIR / "orders_validated.csv"

# Save the orders DataFrame to Silver without the pandas row index
orders.to_csv(OUTPUT_FILE, index=False)

# Define the output file for orders with customer IDs missing from customers
ORPHAN_FILE = LOG_DIR / "orphan_orders.csv"

# Save orphan orders separately for investigation
orphan_orders.to_csv(ORPHAN_FILE, index=False)

# Define the output file for the order data quality report
REPORT_FILE = LOG_DIR / "orders_quality_report.csv"

# Convert the quality report dictionary into a one-row DataFrame
# Save the report as a CSV file without the pandas row index
pd.DataFrame([quality_report]).to_csv(
    REPORT_FILE,
    index=False
)

# Display completion messages and the saved file locations
print("\nOrder validation completed successfully!")
print("Validated dataset:", OUTPUT_FILE)
print("Quality report:", REPORT_FILE)