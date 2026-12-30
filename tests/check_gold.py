import numpy as np
import pandas as pd

SILVER = "data/silver/olist/"
orders = pd.read_csv(SILVER + "orders_validated.csv")
customers = pd.read_csv(SILVER + "customers_validated.csv")
payments = pd.read_csv(SILVER + "payments_validated.csv")
gold = pd.read_csv("data/gold/customer360.csv").set_index("customer_unique_id")

# Attach the unique customer ID to every order
om = orders.merge(customers[["customer_id", "customer_unique_id"]],
                  on="customer_id", how="left", validate="many_to_one")
assert om["customer_unique_id"].notna().all(), "Orders without a customer"
assert payments["order_id"].isin(orders["order_id"]).all(), "Payments without an order"

# Recalculate each customer's orders and spending from Silver
paid = payments.groupby("order_id")["payment_value"].sum()
om["paid"] = om["order_id"].map(paid).fillna(0)
expected = om.groupby("customer_unique_id").agg(
    orders=("order_id", "nunique"), spend=("paid", "sum"))

assert set(expected.index) == set(gold.index), "Customer lists differ"
expected = expected.reindex(gold.index)

# Compare with Gold
bad_orders = (gold["total_orders"] != expected["orders"]).sum()
bad_spend = (~np.isclose(gold["total_spending"].fillna(0), expected["spend"],
                         rtol=0, atol=0.01)).sum()
print("Customers with wrong order count:", bad_orders)
print("Customers with wrong spending:", bad_spend)