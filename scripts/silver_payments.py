from pathlib import Path
import pandas as pd

# Locate the project root directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Define Bronze input datasets
PAYMENTS_FILE = (
    PROJECT_DIR / "data" / "bronze" / "olist"
    / "olist_order_payments_dataset.csv"
)

ORDERS_FILE = (
    PROJECT_DIR / "data" / "bronze" / "olist"
    / "olist_orders_dataset.csv"
)

# Define Silver output and logs directories
SILVER_DIR = PROJECT_DIR / "data" / "silver" / "olist"
LOG_DIR = PROJECT_DIR / "logs"

# Create output directories if they do not exist
SILVER_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Read payment and order datasets as strings
payments = pd.read_csv(PAYMENTS_FILE, dtype="string")
orders = pd.read_csv(ORDERS_FILE, dtype="string")

print("PAYMENTS DATA QUALITY REPORT")
print("=" * 50)

# Define required payment columns
required_columns = [
    "order_id",
    "payment_sequential",
    "payment_type",
    "payment_installments",
    "payment_value"
]

# Identify missing required columns
missing_columns = [
    column for column in required_columns
    if column not in payments.columns
]

# Stop processing if required columns are missing
if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# Count missing order identifiers
missing_order_ids = payments["order_id"].isna().sum()

# Check duplicate payment sequence identifiers within orders
duplicate_payments = payments.duplicated(
    subset=["order_id", "payment_sequential"]
).sum()

# Convert payment amounts to numeric values
payments["payment_value"] = pd.to_numeric(
    payments["payment_value"],
    errors="coerce"
)

# Convert installment counts to numeric values
payments["payment_installments"] = pd.to_numeric(
    payments["payment_installments"],
    errors="coerce"
)

# Count missing or invalid converted values
invalid_payment_values = payments["payment_value"].isna().sum()

invalid_installments = (
    payments["payment_installments"].isna().sum()
)

# Identify payments referencing nonexistent orders
valid_order_ids = set(orders["order_id"].dropna())

orphan_payments = payments[
    payments["order_id"].notna()
    & ~payments["order_id"].isin(valid_order_ids)
]

# Generate data quality metrics
quality_report = {
    "total_payments": len(payments),
    "missing_order_ids": int(missing_order_ids),
    "duplicate_payments": int(duplicate_payments),
    "invalid_payment_values": int(invalid_payment_values),
    "invalid_installments": int(invalid_installments),
    "orphan_payments": len(orphan_payments)
}

# Display validation results
print("\nValidation results:")

for metric, value in quality_report.items():
    print(f"{metric}: {value}")

# Save validated payment data
OUTPUT_FILE = SILVER_DIR / "payments_validated.csv"

payments.to_csv(OUTPUT_FILE, index=False)

# Save orphan payment records
ORPHAN_FILE = LOG_DIR / "orphan_payments.csv"

orphan_payments.to_csv(ORPHAN_FILE, index=False)

# Save quality report
REPORT_FILE = LOG_DIR / "payments_quality_report.csv"

pd.DataFrame([quality_report]).to_csv(
    REPORT_FILE,
    index=False
)

print("\nPayment validation completed!")
print("Validated dataset:", OUTPUT_FILE)
print("Quality report:", REPORT_FILE)