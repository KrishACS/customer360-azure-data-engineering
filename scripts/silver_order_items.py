# Import Path to work with file and folder locations
from pathlib import Path

# Import pandas to read, validate, and save CSV datasets
import pandas as pd


# __file__ identifies this Python script.
# .resolve() gets its absolute path; .parent.parent moves up two folders.
PROJECT_DIR = Path(__file__).resolve().parent.parent


# Define the location of the Bronze order items CSV file
ORDER_ITEMS_FILE = (
    PROJECT_DIR / "data" / "bronze" / "olist"
    / "olist_order_items_dataset.csv"
)

# Define the location of the Bronze orders CSV file
# This file is used to check whether order items reference existing orders.
ORDERS_FILE = (
    PROJECT_DIR / "data" / "bronze" / "olist"
    / "olist_orders_dataset.csv"
)


# Define where Silver datasets and validation reports will be saved
SILVER_DIR = PROJECT_DIR / "data" / "silver" / "olist"
LOG_DIR = PROJECT_DIR / "logs"

# Create the folders if missing.
# parents=True creates parent folders; exist_ok=True avoids errors if they exist.
SILVER_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)


# Load both CSV files into pandas DataFrames.
# dtype="string" initially reads all columns as text, preserving ID values.
items = pd.read_csv(ORDER_ITEMS_FILE, dtype="string")
orders = pd.read_csv(ORDERS_FILE, dtype="string")


# Print the report heading and a separator containing 50 equal signs
print("ORDER ITEMS DATA QUALITY REPORT")
print("=" * 50)


# List the columns that must exist for order item validation
required_columns = [
    "order_id",
    "order_item_id",
    "product_id",
    "seller_id",
    "shipping_limit_date",
    "price",
    "freight_value"
]


# Use list comprehension to find required columns absent from items.columns.
# Only column names that do not exist in the DataFrame are added to the list.
missing_columns = [
    column for column in required_columns
    if column not in items.columns
]


# If the missing_columns list is not empty, stop with a ValueError.
# The error message identifies which required columns are missing.
if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# isna() identifies missing/null values; sum() counts them.
# Check missing order IDs, product IDs, and seller IDs separately.
missing_order_ids = items["order_id"].isna().sum()
missing_product_ids = items["product_id"].isna().sum()
missing_seller_ids = items["seller_id"].isna().sum()


# Check whether the same order_id and order_item_id combination repeats.
# duplicated() marks repeated combinations after their first occurrence.
# sum() counts how many duplicate combinations were found.
duplicate_order_items = items.duplicated(
    subset=["order_id", "order_item_id"]
).sum()


# Convert price values from strings into numeric values.
# errors="coerce" converts invalid numbers into NaN (missing numeric values).
items["price"] = pd.to_numeric(
    items["price"], errors="coerce"
)

# Convert freight charges into numeric values using the same logic.
items["freight_value"] = pd.to_numeric(
    items["freight_value"], errors="coerce"
)


# Convert shipping deadline strings into datetime values.
# errors="coerce" converts invalid dates into NaT (missing datetime values).
items["shipping_limit_date"] = pd.to_datetime(
    items["shipping_limit_date"],
    errors="coerce"
)


# Count missing values after conversion.
# These counts include original nulls and values that failed conversion.
invalid_prices = items["price"].isna().sum()
invalid_freight = items["freight_value"].isna().sum()
invalid_shipping_dates = items["shipping_limit_date"].isna().sum()


# Get customer-independent order IDs from the orders dataset.
# dropna() removes missing IDs; set() keeps unique IDs for membership checks.
valid_order_ids = set(orders["order_id"].dropna())


# Find orphan order items whose order_id does not exist in the orders dataset.
# notna() selects records with an order ID.
# isin() checks whether that ID exists in valid_order_ids.
# ~ reverses the result to find IDs that do NOT exist.
# & requires both conditions to be True.
orphan_items = items[
    items["order_id"].notna()
    & ~items["order_id"].isin(valid_order_ids)
]


# Create a dictionary containing all calculated data quality metrics.
# len(items) counts total rows; int() converts counts to Python integers.
quality_report = {
    "total_order_items": len(items),
    "missing_order_ids": int(missing_order_ids),
    "missing_product_ids": int(missing_product_ids),
    "missing_seller_ids": int(missing_seller_ids),
    "duplicate_order_items": int(duplicate_order_items),
    "invalid_prices": int(invalid_prices),
    "invalid_freight": int(invalid_freight),
    "invalid_shipping_dates": int(invalid_shipping_dates),
    "orphan_items": len(orphan_items)
}


# Print a heading before displaying the validation results
print("\nValidation results:")

# items() returns each dictionary key and its corresponding value.
# Print every metric name alongside its calculated count.
for metric, value in quality_report.items():
    print(f"{metric}: {value}")


# Define the Silver output filename.
# Save all order item records, including those flagged by quality checks.
# index=False prevents pandas from writing its row index into the CSV.
OUTPUT_FILE = SILVER_DIR / "order_items_validated.csv"
items.to_csv(OUTPUT_FILE, index=False)


# Save orphan records separately for investigation.
# These records are also retained in the main Silver output.
ORPHAN_FILE = LOG_DIR / "orphan_order_items.csv"
orphan_items.to_csv(ORPHAN_FILE, index=False)


# Define the location of the order items quality report
REPORT_FILE = LOG_DIR / "order_items_quality_report.csv"

# [quality_report] creates a list containing one dictionary.
# pd.DataFrame() converts it into a one-row table with metrics as columns.
# to_csv() saves that table as a CSV file without the pandas index.
pd.DataFrame([quality_report]).to_csv(
    REPORT_FILE,
    index=False
)


# Print the completion message and locations of the saved files
print("\nOrder Items validation completed!")
print("Validated dataset:", OUTPUT_FILE)
print("Quality report:", REPORT_FILE)