# Customer 360 Data Engineering Pipeline

A local Python pipeline that turns the Olist e-commerce datasets into one profile per customer.

## Layers
- **Bronze:** ingests nine raw Olist datasets
- **Silver:** validates customers, orders, order items and payments
- **Gold:** builds the Customer 360 table

## How to run
Run from the project root, with the Olist data in place (not included in this repository):

    python scripts/ingest_olist_bronze.py
    python scripts/validate_olist_customers.py
    python scripts/validate_olist_orders.py
    python scripts/silver_order_items.py
    python scripts/silver_payments.py
    python scripts/build_customer360_gold.py
    python tests/check_gold.py

## Results
- 96,096 unique customers and 99,441 orders
- Silver and Gold payment totals match (16,008,872.12)
- No customers with mismatched order counts or spending

## Next
Azure Databricks (PySpark) and Azure Data Factory (planned)