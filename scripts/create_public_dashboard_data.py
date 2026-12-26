import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PATHS AND SETTINGS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"
PUBLIC_DIR = BASE_DIR / "dashboard" / "public_data"

PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

ORDERS_FILE = PROCESSED_DIR / "cleaned_delivered_orders.csv"
EXPERIMENT_FILE = PROCESSED_DIR / "experiment_orders.csv"
GROUP_FILE = PROCESSED_DIR / "experiment_group_sizes.csv"

LAUNCH_DATE = pd.Timestamp("2026-09-28")
MIN_CELL_ORDERS = 10


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading private processed datasets...")

orders = pd.read_csv(ORDERS_FILE)
experiment_orders = pd.read_csv(EXPERIMENT_FILE)
group_sizes = pd.read_csv(GROUP_FILE)

# --------------------------------------------------
# POST-LAUNCH FILTER
# --------------------------------------------------

print("Filtering orders from launch date...")

orders["order_date"] = pd.to_datetime(
    orders["order_date"], errors="coerce"
)

original_order_count = len(orders)

orders = orders[
    orders["order_date"] >= LAUNCH_DATE
].copy()

print(f"Original orders: {original_order_count:,}")
print(f"Post-launch orders: {len(orders):,}")

if orders.empty:
    raise ValueError("No post-launch orders found.")

# --------------------------------------------------
# PREPARE ORDER DATA
# --------------------------------------------------

orders["week_start"] = (
    orders["order_date"]
    - pd.to_timedelta(
        orders["order_date"].dt.day_of_week,
        unit="D"
    )
).dt.strftime("%Y-%m-%d")

orders["time_period"] = orders["time_period"].astype(str)

if "on_time" not in orders.columns:
    orders["on_time"] = (
        pd.to_numeric(orders["delivered_minutes"], errors="coerce")
        <= pd.to_numeric(orders["promised_minutes"], errors="coerce")
    )

orders["on_time"] = orders["on_time"].fillna(False).astype(bool)

if "net_gmv" not in orders.columns:
    orders["net_gmv"] = orders["gmv"] - orders["discount"]

if "net_revenue" not in orders.columns:
    orders["net_revenue"] = (
        0.22 * orders["net_gmv"] + orders["delivery_fee"]
    )

if "variable_cm" not in orders.columns:
    orders["variable_cm"] = (
        orders["net_revenue"] - 7 - orders["rider_cost"]
    )


# --------------------------------------------------
# 1. WEEKLY CITY-LEVEL AGGREGATES
# --------------------------------------------------

print("Creating weekly city aggregates...")

weekly = (
    orders.groupby(
        ["city", "week_start", "time_period"],
        as_index=False
    )
    .agg(
        orders=("order_date", "size"),
        gross_gmv=("gmv", "sum"),
        discount=("discount", "sum"),
        net_gmv=("net_gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        variable_cm=("variable_cm", "sum"),
        on_time_orders=("on_time", "sum")
    )
)

if (weekly["orders"] < MIN_CELL_ORDERS).any():
    print(weekly[weekly["orders"] < MIN_CELL_ORDERS])
    raise ValueError(
        "Some weekly groups contain fewer than 10 orders. "
        "Do not publish these datasets."
    )

weekly.to_csv(
    PUBLIC_DIR / "public_orders_aggregate.csv",
    index=False
)


# --------------------------------------------------
# 2. OVERALL HOURLY AGGREGATES
# --------------------------------------------------

print("Creating overall hourly aggregates...")

hourly = (
    orders.groupby(
        ["order_hour", "time_period"],
        as_index=False
    )
    .agg(
        orders=("order_date", "size"),
        gross_gmv=("gmv", "sum"),
        variable_cm=("variable_cm", "sum"),
        on_time_orders=("on_time", "sum")
    )
)

if (hourly["orders"] < MIN_CELL_ORDERS).any():
    print(hourly[hourly["orders"] < MIN_CELL_ORDERS])
    raise ValueError(
        "Some hourly groups contain fewer than 10 orders. "
        "Do not publish these datasets."
    )

hourly.to_csv(
    PUBLIC_DIR / "public_hourly_aggregate.csv",
    index=False
)


# --------------------------------------------------
# 3. EXPERIMENT SUMMARY
# --------------------------------------------------

print("Creating experiment summary...")

experiment_summary = (
    experiment_orders.groupby("experiment_group", as_index=False)
    .agg(
        total_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        variable_cm=("variable_cm", "sum")
    )
)

experiment_summary = experiment_summary.merge(
    group_sizes,
    on="experiment_group",
    how="left"
)

experiment_summary["orders_per_assigned_user"] = (
    experiment_summary["total_orders"]
    / experiment_summary["assigned_users"]
)

experiment_summary["cm_per_assigned_user"] = (
    experiment_summary["variable_cm"]
    / experiment_summary["assigned_users"]
)

experiment_summary["gross_aov"] = (
    experiment_summary["gross_gmv"]
    / experiment_summary["total_orders"]
)

experiment_summary["cm_per_order"] = (
    experiment_summary["variable_cm"]
    / experiment_summary["total_orders"]
)

experiment_summary.to_csv(
    PUBLIC_DIR / "public_experiment_summary.csv",
    index=False
)


# --------------------------------------------------
# 4. CUSTOMER INSIGHTS
# --------------------------------------------------

print("Creating aggregated customer insights...")

customer_data = (
    orders.groupby("customer_id")
    .agg(
        total_orders=("order_date", "size"),

        night_orders=(
            "time_period",
            lambda x: (x == "Night").sum()
        ),

        daytime_orders=(
            "time_period",
            lambda x: (x == "Day").sum()
        ),

        daytime_gmv=(
            "gmv",
            lambda x: x[
                orders.loc[x.index, "time_period"] == "Day"
            ].sum()
        )
    )
    .reset_index()
)

customer_data["customer_group"] = customer_data[
    "night_orders"
].apply(
    lambda count: (
        "Night Customers" if count > 0
        else "Non-Night Customers"
    )
)

customer_data["has_day_orders"] = (
    customer_data["daytime_orders"] > 0
)

customer_data["repeat_night"] = (
    customer_data["night_orders"] > 1
)

customer_insights = (
    customer_data.groupby("customer_group")
    .agg(
        total_customers=("customer_id", "count"),
        customers_with_day_orders=("has_day_orders", "sum"),
        total_daytime_orders=("daytime_orders", "sum"),
        total_daytime_gmv=("daytime_gmv", "sum"),
        avg_daytime_orders_per_customer=("daytime_orders", "mean"),
        avg_daytime_gmv_per_customer=("daytime_gmv", "mean"),
        night_customers=("night_orders", lambda x: (x > 0).sum()),
        repeat_night_customers=("repeat_night", "sum")
    )
    .reset_index()
)

customer_insights["night_repeat_rate_pct"] = (
    customer_insights["repeat_night_customers"]
    / customer_insights["night_customers"].replace(0, pd.NA)
    * 100
).fillna(0).round(2)

customer_insights.to_csv(
    PUBLIC_DIR / "public_customer_insights.csv",
    index=False
)


# --------------------------------------------------
# 5. EXPERIMENT GROUP SIZES
# --------------------------------------------------

print("Saving experiment group sizes...")

group_sizes.to_csv(
    PUBLIC_DIR / "public_experiment_group_sizes.csv",
    index=False
)


# --------------------------------------------------
# 6. VALIDATE AGGREGATE TOTALS
# --------------------------------------------------

print("\nChecking aggregate totals...")

weekly_total = int(weekly["orders"].sum())
hourly_total = int(hourly["orders"].sum())
original_post_launch_total = len(orders)

print("Post-launch original orders:", original_post_launch_total)
print("Weekly aggregate orders:", weekly_total)
print("Hourly aggregate orders:", hourly_total)

if not (
    weekly_total == original_post_launch_total
    and hourly_total == original_post_launch_total
):
    raise ValueError(
        "Aggregate totals do not match the post-launch source data."
    )

print("Aggregate totals verified successfully!")


# --------------------------------------------------
# 7. PRIVACY AND FINAL CHECKS
# --------------------------------------------------

print("\nChecking public datasets...")

sensitive_columns = {
    "customer_id",
    "order_id",
    "rider_id"
}

for file in PUBLIC_DIR.glob("*.csv"):

    frame = pd.read_csv(file)

    if sensitive_columns.intersection(frame.columns):
        raise ValueError(
            f"Sensitive ID column found in {file.name}"
        )

    print(
        f"{file.name}: {len(frame)} rows | "
        f"{len(frame.columns)} columns"
    )

print("\nAll public datasets created successfully!")