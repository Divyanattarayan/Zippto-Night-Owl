import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

# Load datasets
orders = pd.read_csv(RAW_DIR / "orders.csv")
customers = pd.read_csv(RAW_DIR / "customers.csv")
stores = pd.read_csv(RAW_DIR / "stores.csv")
riders = pd.read_csv(RAW_DIR / "riders.csv")

print("\n========== M1 FINAL DATA QUALITY VALIDATION ==========")

# 1. Missing values
print("\n1. MISSING VALUES IN ORDERS")
missing = orders.isnull().sum()
print(missing[missing > 0] if missing.any() else "No missing values found.")

# 2. Invalid numeric values
print("\n2. INVALID NUMERIC VALUES")

numeric_columns = [
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes"
]

for col in numeric_columns:
    orders[col] = pd.to_numeric(orders[col], errors="coerce")
    invalid = orders[col].isnull().sum()
    print(f"{col}: {invalid} missing or non-numeric values")

# 3. Invalid order statuses
print("\n3. ORDER STATUS VALIDATION")
valid_statuses = {"DELIVERED", "REFUNDED", "CANCELLED"}
invalid_status = ~orders["status"].isin(valid_statuses)
print("Invalid status rows:", invalid_status.sum())

# 4. Unmatched customer IDs
print("\n4. CUSTOMER ID VALIDATION")
customer_ids = set(customers["customer_id"].dropna())
order_customer_ids = orders["customer_id"].dropna()

unmatched_customers = ~order_customer_ids.isin(customer_ids)
print("Unmatched customer IDs:", unmatched_customers.sum())

# 5. Unmatched store IDs
print("\n5. STORE ID VALIDATION")
store_ids = set(stores["store_id"].dropna())
order_store_ids = orders["store_id"].dropna()

unmatched_stores = ~order_store_ids.isin(store_ids)
print("Unmatched store IDs:", unmatched_stores.sum())

# 6. Unmatched rider IDs
print("\n6. RIDER ID VALIDATION")
rider_ids = set(riders["rider_id"].dropna())
order_rider_ids = orders["rider_id"].dropna()

unmatched_riders = ~order_rider_ids.isin(rider_ids)
print("Unmatched rider IDs:", unmatched_riders.sum())

# 7. Delivered orders with missing rider IDs
print("\n7. DELIVERED ORDERS WITH MISSING RIDER IDs")
delivered_missing_rider = (
    (orders["status"] == "DELIVERED") &
    (orders["rider_id"].isna())
)
print("Rows:", delivered_missing_rider.sum())

# 8. Duplicate store/customer/rider reference IDs
print("\n8. REFERENCE TABLE ID DUPLICATES")

for name, df, key in [
    ("Customers", customers, "customer_id"),
    ("Stores", stores, "store_id"),
    ("Riders", riders, "rider_id")
]:
    print(f"{name}: {df[key].duplicated().sum()} duplicate IDs")
    # 9. Investigate unmatched customer IDs
print("\n9. UNMATCHED CUSTOMER ID INVESTIGATION")

unmatched_rows = orders[
    ~orders["customer_id"].isin(customer_ids)
]

print("\nUnmatched records by test flag:")
print(unmatched_rows["is_test"].value_counts(dropna=False))

print("\nUnmatched records by order status:")
print(unmatched_rows["status"].value_counts(dropna=False))

print("\nUnmatched records by test flag and status:")
print(
    unmatched_rows.groupby(
        ["is_test", "status"],
        dropna=False
    ).size()
)

# 10. Investigate missing delivery times
print("\n10. MISSING DELIVERY TIME INVESTIGATION")

print(
    orders[orders["delivered_minutes"].isna()]
    ["status"]
    .value_counts(dropna=False)
)

print("\n========== VALIDATION COMPLETED ==========")