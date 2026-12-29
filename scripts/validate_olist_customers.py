# Import libraries for working with file paths and CSV data
from pathlib import Path
import pandas as pd

# Locate the main project folder (two levels above this script)
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Define the path to the Bronze Olist customer dataset
INPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "bronze"
    / "olist"
    / "olist_customers_dataset.csv"
)

# Define the Silver output folder and create it if it doesn't exist
OUTPUT_DIR = PROJECT_DIR / "data" / "silver" / "olist"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Read the Bronze CSV and load all columns as pandas string data
# dtype="string" helps preserve identifiers as text
customers = pd.read_csv(INPUT_FILE, dtype="string")

# Display the heading for the customer data quality report
print("CUSTOMER DATA QUALITY REPORT")
print("=" * 50)

# Count and display the total number of customer records
print("Total records:", len(customers))

# Define the columns that must exist in the customer dataset
required_columns = [
    "customer_id",
    "customer_unique_id",
    "customer_city",
    "customer_state"
]

# Check which required columns are missing from the DataFrame
# List comprehension creates a list of columns that were not found
missing_columns = [
    column
    for column in required_columns
    if column not in customers.columns
]

# Stop execution if any required columns are missing
if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# Count missing (null) values in the customer_id column
missing_customer_ids = customers["customer_id"].isna().sum()

# Count missing (null) values in the customer_unique_id column
missing_unique_ids = (
    customers["customer_unique_id"].isna().sum()
)

# Display the number of missing customer identifiers
print("Missing customer IDs:", missing_customer_ids)
print("Missing unique customer IDs:", missing_unique_ids)

# Count repeated customer_id values (excluding the first occurrence)
duplicate_customer_ids = (
    customers["customer_id"].duplicated().sum()
)

# Display the number of duplicate customer IDs
print("Duplicate customer IDs:", duplicate_customer_ids)

# Count distinct customer_unique_id values, excluding missing values
# This helps identify the number of unique customer entities
unique_customers = (
    customers["customer_unique_id"].nunique()
)

# Display the total number of distinct customers
print("Distinct customer entities:", unique_customers)

# Clean city names by removing surrounding spaces and using title case
# Example: "  sao paulo " becomes "Sao Paulo"
customers["customer_city"] = (
    customers["customer_city"]
    .str.strip()
    .str.title()
)

# Clean state codes by removing surrounding spaces and converting to uppercase
# Example: " sp " becomes "SP"
customers["customer_state"] = (
    customers["customer_state"]
    .str.strip()
    .str.upper()
)

# Create a Boolean column indicating whether customer_city is missing
# True = missing city, False = city is present
customers["city_missing"] = (
    customers["customer_city"].isna()
)

# Create a Boolean column indicating whether customer_state is missing
# True = missing state, False = state is present
customers["state_missing"] = (
    customers["customer_state"].isna()
)

# Define the destination file for the validated Silver customer data
OUTPUT_FILE = OUTPUT_DIR / "customers_validated.csv"

# Save the validated DataFrame as CSV without the pandas row index
customers.to_csv(OUTPUT_FILE, index=False)

# Display a completion message and the location of the saved file
print("\nCustomer validation completed.")
print("Output:", OUTPUT_FILE)