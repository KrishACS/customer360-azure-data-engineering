from pathlib import Path
import pandas as pd

# ============================================================
# STEP 1: DEFINE PROJECT DIRECTORIES
# ============================================================

# Find the main Customer360Analytics project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Silver input directory
SILVER_DIR = PROJECT_DIR / "data" / "silver" / "olist"

# Gold output directory
GOLD_DIR = PROJECT_DIR / "data" / "gold"

# Create Gold directory if it doesn't exist
GOLD_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# STEP 2: LOAD SILVER DATASETS
# ============================================================

# Read customer information
customers = pd.read_csv(
    SILVER_DIR / "customers_validated.csv",
    dtype="string"
)

# Read order information
orders = pd.read_csv(
    SILVER_DIR / "orders_validated.csv",
    dtype="string"
)

# Read order item information
items = pd.read_csv(
    SILVER_DIR / "order_items_validated.csv",
    dtype="string"
)

# Read payment information
payments = pd.read_csv(
    SILVER_DIR / "payments_validated.csv",
    dtype="string"
)


# ============================================================
# STEP 3: CONVERT REQUIRED DATA TYPES
# ============================================================

# Convert order purchase timestamps into datetime values
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"],
    errors="coerce"
)

# Convert payment values into numeric values
payments["payment_value"] = pd.to_numeric(
    payments["payment_value"],
    errors="coerce"
)

# Convert order item prices into numeric values
items["price"] = pd.to_numeric(
    items["price"],
    errors="coerce"
)

# Convert freight charges into numeric values
items["freight_value"] = pd.to_numeric(
    items["freight_value"],
    errors="coerce"
)


# ============================================================
# STEP 4: AGGREGATE PAYMENTS BY ORDER
# ============================================================

# One order may have multiple payment records.
#
# Group payments by order_id to calculate the total
# recorded payment amount for each order.

payment_summary = (
    payments
    .groupby("order_id", as_index=False)
    .agg(
        total_payment=("payment_value", "sum")
    )
)


# ============================================================
# STEP 5: AGGREGATE ORDER ITEMS BY ORDER
# ============================================================

# One order may contain multiple products.
#
# Aggregate prices and freight charges separately.

item_summary = (
    items
    .groupby("order_id", as_index=False)
    .agg(
        total_item_value=("price", "sum"),
        total_freight=("freight_value", "sum"),
        item_count=("order_item_id", "count")
    )
)


# ============================================================
# STEP 6: JOIN ORDERS WITH PAYMENTS
# ============================================================

# Merge order-level data with aggregated payments.
#
# how="left" preserves all orders even when
# payment information is unavailable.

orders_enriched = orders.merge(
    payment_summary,
    on="order_id",
    how="left"
)


# ============================================================
# STEP 7: JOIN ORDERS WITH ORDER ITEMS
# ============================================================

# Add aggregated product and freight information.
#
# Because item_summary has one row per order,
# this join should not multiply order records.

orders_enriched = orders_enriched.merge(
    item_summary,
    on="order_id",
    how="left"
)


# ============================================================
# STEP 8: JOIN ORDERS WITH CUSTOMERS
# ============================================================

# Link each order to its customer.
#
# customer_id identifies the customer record attached
# to an individual order.

customer_orders = orders_enriched.merge(
    customers[
        [
            "customer_id",
            "customer_unique_id",
            "customer_city",
            "customer_state"
        ]
    ],
    on="customer_id",
    how="left"
)


# ============================================================
# STEP 9: AGGREGATE TO CUSTOMER LEVEL
# ============================================================

# customer_unique_id identifies the customer entity
# across multiple orders.
#
# Group all orders belonging to the same customer.

customer360 = (
    customer_orders
    .groupby("customer_unique_id", as_index=False)
    .agg(
        total_orders=("order_id", "nunique"),
        total_spending=("total_payment", "sum"),
        total_item_value=("total_item_value", "sum"),
        total_freight=("total_freight", "sum"),
        total_items=("item_count", "sum"),
        first_purchase_date=(
            "order_purchase_timestamp",
            "min"
        ),
        last_purchase_date=(
            "order_purchase_timestamp",
            "max"
        )
    )
)


# ============================================================
# STEP 10: CALCULATE CUSTOMER METRICS
# ============================================================

# Calculate average recorded payment per order.
#
# Avoid division by zero for customers without orders.

customer360["average_order_value"] = (
    customer360["total_spending"]
    / customer360["total_orders"].replace(0, pd.NA)
)


# ============================================================
# STEP 11: VALIDATE THE GOLD DATASET
# ============================================================

# Check for duplicate customer identifiers.
duplicate_customers = (
    customer360["customer_unique_id"]
    .duplicated()
    .sum()
)

print("CUSTOMER 360 GOLD REPORT")
print("=" * 50)

print("Total customer profiles:", len(customer360))
print("Duplicate customer profiles:", duplicate_customers)


# ============================================================
# STEP 12: SAVE THE GOLD DATASET
# ============================================================

OUTPUT_FILE = GOLD_DIR / "customer360.csv"

customer360.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nCustomer 360 Gold layer completed!")
print("Output:", OUTPUT_FILE)

print("\nSample customer profiles:")
print(customer360.head(5))