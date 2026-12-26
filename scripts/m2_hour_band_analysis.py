import pandas as pd
import json
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

ORDERS_FILE = BASE_DIR / "data" / "processed" / "cleaned_delivered_orders.csv"
STORES_FILE = BASE_DIR / "data" / "raw" / "stores.csv"
RIDER_FILE = BASE_DIR / "data" / "raw" / "cost_rider_by_hour.csv"
COST_FILE = BASE_DIR / "data" / "raw" / "cost_sheet.json"

OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

orders = pd.read_csv(ORDERS_FILE)
stores = pd.read_csv(STORES_FILE)
rider_cost = pd.read_csv(RIDER_FILE)
print("Rider cost columns:", rider_cost.columns.tolist())
print(rider_cost.head())

with open(COST_FILE, "r") as file:
    cost_sheet = json.load(file)

print("Orders loaded:", len(orders))
print("Stores loaded:", len(stores))

# --------------------------------------------------
# 3. PREPARE DATA
# --------------------------------------------------

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

orders["order_hour"] = orders["created_at_ist"].dt.hour

launch_date = pd.Timestamp("2026-09-28")

orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

# Use authoritative city names from stores.csv
store_city_map = stores.set_index("store_id")["city"]

orders["city"] = orders["store_id"].map(store_city_map)

if orders["city"].isna().any():
    raise ValueError("Some orders could not be mapped to a city.")

# --------------------------------------------------
# 4. DEFINE HOUR BANDS
# --------------------------------------------------

def get_hour_band(hour):

    if 0 <= hour <= 3:
        return "00:00-03:59"

    elif 4 <= hour <= 5:
        return "04:00-05:59"

    elif 6 <= hour <= 21:
        return "06:00-21:59"

    else:
        return "22:00-23:59"


orders["hour_band"] = orders["order_hour"].apply(get_hour_band)

# --------------------------------------------------
# 5. CALCULATE REVENUE AND VARIABLE COSTS
# --------------------------------------------------

# Remove existing rider-cost columns before merging
orders = orders.drop(
    columns=["hour", "rider_cost_per_order"],
    errors="ignore"
)

# Merge authoritative rider costs
orders = orders.merge(
    rider_cost,
    left_on="order_hour",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

if orders["rider_cost_per_order"].isna().any():
    raise ValueError("Missing rider cost for some orders.")

orders["net_revenue"] = (
    0.22 * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["packaging_cost"] = 7.0

orders["variable_cm"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
)

# --------------------------------------------------
# 6. CALCULATE FIXED NIGHT STORE COST
# --------------------------------------------------

last_date = orders["created_at_ist"].max().normalize()

analysis_nights = pd.date_range(
    start=launch_date,
    end=last_date,
    freq="D"
)

number_of_nights = len(analysis_nights)

night_stores = stores[
    stores["night_enabled"] == True
]

night_store_cost = 2300.0

fixed_cost_by_city = (
    night_stores.groupby("city")["store_id"].nunique()
    * number_of_nights
    * night_store_cost
)

# --------------------------------------------------
# 7. AGGREGATE BY CITY AND HOUR BAND
# --------------------------------------------------

summary = (
    orders.groupby(["city", "hour_band"])
    .agg(
        orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        discounts=("discount", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        variable_cm=("variable_cm", "sum")
    )
    .reset_index()
)

# Fixed night-store cost belongs to 00:00-03:59
summary["fixed_store_cost"] = summary.apply(
    lambda row: (
        fixed_cost_by_city.get(row["city"], 0)
        if row["hour_band"] == "00:00-03:59"
        else 0
    ),
    axis=1
)

summary["total_cm"] = (
    summary["variable_cm"] - summary["fixed_store_cost"]
)

summary["cm_per_order"] = (
    summary["total_cm"] / summary["orders"]
)

# --------------------------------------------------
# 8. SAVE RESULTS
# --------------------------------------------------

summary = summary.sort_values(
    ["city", "hour_band"]
)

output_file = OUTPUT_DIR / "M2_hour_band_city_analysis.csv"

summary.to_csv(output_file, index=False)

print("\nM2 HOUR-BAND ANALYSIS")
print(summary.round(2).to_string(index=False))

print("\nAnalysis nights:", number_of_nights)
print("Night-enabled stores:", len(night_stores))
print("Total fixed night-store cost: ₹",
      fixed_cost_by_city.sum())

print("\nSaved successfully:", output_file)

# --------------------------------------------------
# 9. VALIDATION
# --------------------------------------------------

print("\nVALIDATION")

print("Total orders:", summary["orders"].sum())

print(
    "Total fixed night-store cost allocated: ₹",
    summary["fixed_store_cost"].sum()
)