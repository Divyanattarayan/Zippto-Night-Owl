import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_STORE_COST_PER_STORE_PER_NIGHT = 2300.0
NIGHT_ENABLED_STORES_PER_CITY = 4
CITIES = ["Bengaluru", "Gurugram", "Hyderabad", "Mumbai"]

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data" / "processed"

ORDERS_FILE = DATA_DIR / "cleaned_delivered_orders.csv"
EXPERIMENT_FILE = DATA_DIR / "experiment_orders.csv"
GROUP_FILE = DATA_DIR / "experiment_group_sizes.csv"
FORECAST_FILE = BASE_DIR.parent / "outputs" / "bonus_night_demand_forecast.csv"


@st.cache_data
def load_data():
    required_files = [ORDERS_FILE, EXPERIMENT_FILE, GROUP_FILE]
    missing = [str(path) for path in required_files if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing dashboard data file(s): " + ", ".join(missing)
        )

    orders = pd.read_csv(ORDERS_FILE)
    experiment_orders = pd.read_csv(EXPERIMENT_FILE)
    group_sizes = pd.read_csv(GROUP_FILE)
    for frame in (orders, experiment_orders):
        frame["created_at_ist"] = pd.to_datetime(
            frame["created_at_ist"], errors="coerce"
        )
        if "order_date" not in frame.columns:
            frame["order_date"] = frame["created_at_ist"].dt.date
        else:
            frame["order_date"] = pd.to_datetime(
                frame["order_date"], errors="coerce"
            ).dt.date

        if "order_hour" not in frame.columns:
            frame["order_hour"] = frame["created_at_ist"].dt.hour

        # Create hour band from order hour
        frame["hour_band"] = pd.cut(
            frame["order_hour"],
            bins=[-1, 3, 5, 21, 23],
            labels=[
                "00:00-03:59",
                "04:00-05:59",
                "06:00-21:59",
                "22:00-23:59"
            ]
        )

        if "on_time" not in frame.columns:
            frame["on_time"] = (
                pd.to_numeric(frame["delivered_minutes"], errors="coerce")
                <= pd.to_numeric(frame["promised_minutes"], errors="coerce")
            )

        # Use the authoritative four-city names in dashboard visuals.
        city_map = {
            "bangalore": "Bengaluru",
            "bengaluru": "Bengaluru",
            "gurgaon": "Gurugram",
            "gurugram": "Gurugram",
            "hyderabad": "Hyderabad",
            "bombay": "Mumbai",
            "mumbai": "Mumbai",
        }
        frame["city"] = (
            frame["city"].astype(str).str.strip().str.lower()
            .map(city_map).fillna(frame["city"].astype(str).str.strip())
        )

        # Recalculate these from source columns to keep definitions explicit.
        frame["gmv"] = pd.to_numeric(frame["gmv"], errors="coerce").fillna(0)
        frame["discount"] = pd.to_numeric(
            frame["discount"], errors="coerce"
        ).fillna(0)
        frame["net_gmv"] = frame["gmv"] - frame["discount"]
        frame["delivery_fee"] = pd.to_numeric(
            frame["delivery_fee"], errors="coerce"
        ).fillna(0)
        frame["net_revenue"] = 0.22 * frame["net_gmv"] + frame["delivery_fee"]
        frame["rider_cost_per_order"] = pd.to_numeric(
            frame["rider_cost_per_order"], errors="coerce"
        )
        frame["packaging_cost"] = pd.to_numeric(
            frame["packaging_cost"], errors="coerce"
        )
        frame["variable_cm"] = (
            frame["net_revenue"]
            - frame["rider_cost_per_order"]
            - frame["packaging_cost"]
        )

    if "week_start" in orders.columns:
        orders["week_start"] = pd.to_datetime(
            orders["week_start"], errors="coerce"
        )
    else:
        orders["week_start"] = (
            pd.to_datetime(orders["created_at_ist"]).dt.to_period("W").dt.start_time
        )

    group_sizes["assigned_users"] = pd.to_numeric(
        group_sizes["assigned_users"], errors="coerce"
    )
    return orders, experiment_orders, group_sizes


try:
    orders, experiment_orders, group_sizes = load_data()
except Exception as exc:
    st.error(f"Unable to load dashboard data: {exc}")
    st.stop()

# --------------------------------------------------
# EXPERIMENT GROUP FILTER
# --------------------------------------------------
st.sidebar.subheader("Experiment Filters")

available_groups = sorted(
    experiment_orders["experiment_group"].dropna().unique()
)
selected_groups = st.sidebar.multiselect(
    "Select experiment group",
    available_groups,
    default=available_groups
)
filtered_experiment_orders = experiment_orders[
    experiment_orders["experiment_group"].isin(selected_groups)
].copy()

# --------------------------------------------------
# TITLE
# --------------------------------------------------
st.title("🌙 Zippto Night Owl Analytics")
st.markdown(
    """
    ### Late-Night Business Performance Dashboard

    Explore order trends, contribution margin, delivery performance,
    customer repeat behaviour and the free-delivery experiment.
    """
)
st.caption(
    "Night is defined as 00:00–03:59 IST. Financial calculations use "
    "22% of (GMV − discount) plus delivery fee, less rider and packaging costs."
)
st.divider()

# --------------------------------------------------
# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.header("Dashboard Filters")

# City filter
available_cities = sorted(
    [city for city in orders["city"].dropna().unique() if city in CITIES]
)
selected_cities = st.sidebar.multiselect(
    "Select city",
    available_cities,
    default=available_cities
)

# Day / Night filter
selected_periods = st.sidebar.multiselect(
    "Select period",
    ["Day", "Night"],
    default=["Day", "Night"]
)

# Date range filter
min_date = pd.to_datetime(orders["created_at_ist"]).min().date()
max_date = pd.to_datetime(orders["created_at_ist"]).max().date()

date_value = st.sidebar.date_input(
    "Select date range",
    value=(max(min_date, LAUNCH_DATE.date()), max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_value, (tuple, list)) and len(date_value) == 2:
    start_date, end_date = date_value
elif isinstance(date_value, (tuple, list)) and len(date_value) == 1:
    start_date = end_date = date_value[0]
else:
    start_date = end_date = date_value

if start_date > end_date:
    st.error("Start date must be on or before end date.")
    st.stop()

# Hour band filter
available_hour_bands = [
    "00:00-03:59",
    "04:00-05:59",
    "06:00-21:59",
    "22:00-23:59"
]

selected_hour_bands = st.sidebar.multiselect(
    "Select hour band",
    available_hour_bands,
    default=available_hour_bands
)

# Week filter
available_weeks = sorted(
    orders["week_start"].dropna().unique()
)

selected_weeks = st.sidebar.multiselect(
    "Select week",
    available_weeks,
    default=available_weeks,
    format_func=lambda x: pd.Timestamp(x).strftime("%d %b %Y")
)

# Apply filters
filtered = orders[
    orders["city"].isin(selected_cities)
    & orders["time_period"].isin(selected_periods)
    & orders["hour_band"].isin(selected_hour_bands)
    & orders["week_start"].isin(selected_weeks)
    & (orders["created_at_ist"].dt.date >= start_date)
    & (orders["created_at_ist"].dt.date <= end_date)
].copy()

# Fixed night-store costs apply to every night-enabled store-night,
# including nights with zero orders. They are excluded for Day-only views.
cost_start = max(pd.Timestamp(start_date), LAUNCH_DATE)
cost_end = pd.Timestamp(end_date)
night_count = max(0, (cost_end - cost_start).days + 1)

fixed_night_cost = 0.0
if "Night" in selected_periods and night_count > 0:
    fixed_night_cost = (
        len(selected_cities)
        * NIGHT_ENABLED_STORES_PER_CITY
        * NIGHT_STORE_COST_PER_STORE_PER_NIGHT
        * night_count
    )

# --------------------------------------------------
# EXECUTIVE OVERVIEW
# --------------------------------------------------
st.header("📊 Executive Overview")

total_orders = len(filtered)
gross_gmv = filtered["gmv"].sum()
aov = gross_gmv / total_orders if total_orders else 0
total_revenue = filtered["net_revenue"].sum()
variable_cm = filtered["variable_cm"].sum()
fully_loaded_cm = variable_cm - fixed_night_cost
cm_per_order = fully_loaded_cm / total_orders if total_orders else 0
on_time_rate = filtered["on_time"].mean() * 100 if total_orders else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Delivered Orders", f"{total_orders:,}")
k2.metric("Gross GMV", f"₹{gross_gmv:,.0f}")
k3.metric("Gross AOV", f"₹{aov:,.2f}")
k4.metric("Fully Loaded CM", f"₹{fully_loaded_cm:,.0f}")
k5.metric("On-Time Delivery", f"{on_time_rate:.2f}%")

st.caption(
    f"Variable CM: ₹{variable_cm:,.2f} | "
    f"Fixed night-store cost included: ₹{fixed_night_cost:,.2f} "
    f"({night_count} calendar nights × {len(selected_cities)} selected cities "
    f"× {NIGHT_ENABLED_STORES_PER_CITY} night-enabled stores). "
    "Fixed cost is counted only from 28 Sep 2026 onward and only when Night is selected."
)
st.divider()

# --------------------------------------------------
# DAY VS NIGHT
# --------------------------------------------------
st.header("🌞 Day vs 🌙 Night Performance")

if filtered.empty:
    st.info("No orders match the selected filters. Adjust the filters to see results.")
else:
    period_summary = (
        filtered.groupby("time_period")
        .agg(
            Orders=("order_id", "count"),
            Gross_GMV=("gmv", "sum"),
            Revenue=("net_revenue", "sum"),
            Variable_CM=("variable_cm", "sum"),
            On_Time_Rate=("on_time", "mean"),
        )
        .reset_index()
    )
    period_summary["AOV"] = (
        period_summary["Gross_GMV"] / period_summary["Orders"]
    )
    period_summary["On_Time_Rate"] *= 100

    left, right = st.columns(2)
    with left:
        fig = px.bar(
            period_summary, x="time_period", y="Orders",
            color="time_period", text_auto=True,
            title="Delivered Orders: Day vs Night"
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(
            period_summary, x="time_period", y="Variable_CM",
            color="time_period", text_auto=",.0f",
            title="Variable Contribution Margin: Day vs Night"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(period_summary.round(2), use_container_width=True, hide_index=True)

st.divider()

# --------------------------------------------------
# CITY PERFORMANCE
# --------------------------------------------------
st.header("🏙️ City Performance")

if not filtered.empty:
    city_summary = (
        filtered.groupby("city")
        .agg(
            Orders=("order_id", "count"),
            Gross_GMV=("gmv", "sum"),
            GMV_After_Discounts=("net_gmv", "sum"),
            Variable_CM=("variable_cm", "sum"),
        )
        .reset_index()
    )
    city_summary["Variable_CM_Per_Order"] = (
        city_summary["Variable_CM"] / city_summary["Orders"]
    )

    # City-level fully loaded cost: 4 night-enabled stores per city.
    city_summary["Fixed_Night_Store_Cost"] = 0.0
    if "Night" in selected_periods and night_count > 0:
        city_summary["Fixed_Night_Store_Cost"] = (
            NIGHT_ENABLED_STORES_PER_CITY
            * NIGHT_STORE_COST_PER_STORE_PER_NIGHT
            * night_count
        )
    city_summary["Fully_Loaded_CM"] = (
        city_summary["Variable_CM"] - city_summary["Fixed_Night_Store_Cost"]
    )
    city_summary["Fully_Loaded_CM_Per_Order"] = (
        city_summary["Fully_Loaded_CM"] / city_summary["Orders"]
    )

    left, right = st.columns(2)
    with left:
        fig = px.bar(
            city_summary.sort_values("GMV_After_Discounts"),
            x="GMV_After_Discounts", y="city", orientation="h",
            text_auto=",.0f",
            title="GMV After Discounts by City"
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(
            city_summary.sort_values("Fully_Loaded_CM_Per_Order"),
            x="Fully_Loaded_CM_Per_Order", y="city", orientation="h",
            text_auto=".2f",
            title="Fully Loaded CM per Order by City"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(city_summary.round(2), use_container_width=True, hide_index=True)

st.divider()

# --------------------------------------------------
# HOURLY ANALYSIS
# --------------------------------------------------
st.header("🕒 Hourly Order Analysis")

if not filtered.empty:
    hourly_summary = (
        filtered.groupby("order_hour")
        .agg(
            Orders=("order_id", "count"),
            Variable_CM=("variable_cm", "sum"),
        )
        .reindex(range(24), fill_value=0)
        .rename_axis("order_hour")
        .reset_index()
    )
    fig = px.bar(
        hourly_summary, x="order_hour", y="Orders",
        title="Delivered Order Distribution by Hour",
        labels={"order_hour": "Hour of day", "Orders": "Delivered orders"},
    )
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------
# DELIVERY PERFORMANCE
# --------------------------------------------------
st.header("🚴 Delivery Performance")

if not filtered.empty:
    delivery_summary = (
        filtered.groupby("time_period")
        .agg(
            Total_Orders=("order_id", "count"),
            On_Time_Orders=("on_time", "sum"),
        )
        .reset_index()
    )
    delivery_summary["On_Time_Percentage"] = (
        delivery_summary["On_Time_Orders"]
        / delivery_summary["Total_Orders"] * 100
    )
    fig = px.bar(
        delivery_summary, x="time_period", y="On_Time_Percentage",
        color="time_period", text_auto=".2f",
        title="On-Time Delivery Percentage",
        labels={"On_Time_Percentage": "On-time deliveries (%)"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(delivery_summary.round(2), use_container_width=True, hide_index=True)

st.divider()

# --------------------------------------------------
# CUSTOMER BEHAVIOUR
# --------------------------------------------------
st.header("👥 Night Customer Behaviour")

if "Night" not in selected_periods:
    st.info("Select Night in the Period filter to view repeat night-customer behaviour.")
else:
    night_filtered = filtered[filtered["time_period"] == "Night"].copy()
    if night_filtered.empty:
        st.info("No night orders match the selected filters.")
    else:
        customer_order_counts = night_filtered.groupby("customer_id")["order_id"].nunique()
        unique_night_customers = int(customer_order_counts.size)
        repeat_night_customers = int((customer_order_counts >= 2).sum())
        repeat_rate = (
            repeat_night_customers / unique_night_customers * 100
            if unique_night_customers else 0
        )
        c1, c2, c3 = st.columns(3)
        c1.metric("Unique Night Customers", f"{unique_night_customers:,}")
        c2.metric("Repeat Night Customers", f"{repeat_night_customers:,}")
        c3.metric("Repeat Night Customer Rate", f"{repeat_rate:.2f}%")
        st.caption(
            "Repeat rate = customers with at least 2 night orders ÷ customers "
            "with at least 1 night order, within the selected city/date filters."
        )

# --------------------------------------------------
# ORDER-LEVEL DRILL-DOWN
# --------------------------------------------------
st.divider()
st.header("🔎 Order-Level Drill-Down")

with st.expander("View individual order details"):
    detail_columns = [
        "order_id",
        "customer_id",
        "city",
        "created_at_ist",
        "order_hour",
        "time_period",
        "gmv",
        "delivery_fee",
        "variable_cm",
        "on_time"
    ]

    available_columns = [
        col for col in detail_columns if col in filtered.columns
    ]

    st.dataframe(
        filtered[available_columns],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered):,} orders based on your selected dashboard filters."
    )
st.warning(
    "Refund analysis is not displayed because the three processed dashboard "
    "files do not include refund records. Do not interpret this as a zero refund rate."
)

st.divider()

# --------------------------------------------------
# EXPERIMENT ANALYSIS
# --------------------------------------------------
st.header("🧪 Free-Delivery Experiment")

st.markdown(
    """
    This section reports the **full assigned experiment cohort**. It is
    intentionally independent of the city, period and date filters above,
    because the assigned-user denominators must include users with zero orders.
    """
)

if not filtered_experiment_orders.empty:
    experiment_summary = (
        filtered_experiment_orders.groupby("experiment_group")
        .agg(
            Total_Orders=("order_id", "count"),
            Gross_GMV=("gmv", "sum"),
            Net_Revenue=("net_revenue", "sum"),
            Variable_CM=("variable_cm", "sum"),
        )
        .reset_index()
    )
    filtered_group_sizes = group_sizes[
        group_sizes["experiment_group"].isin(selected_groups)
    ].copy()

    experiment_summary = experiment_summary.merge(
        filtered_group_sizes, on="experiment_group", how="left"
    )
    experiment_summary["Orders_Per_Assigned_User"] = (
        experiment_summary["Total_Orders"] / experiment_summary["assigned_users"]
    )
    experiment_summary["Variable_CM_Per_Assigned_User"] = (
        experiment_summary["Variable_CM"] / experiment_summary["assigned_users"]
    )
    experiment_summary["Gross_AOV"] = (
        experiment_summary["Gross_GMV"] / experiment_summary["Total_Orders"]
    )
    experiment_summary["Variable_CM_Per_Order"] = (
        experiment_summary["Variable_CM"] / experiment_summary["Total_Orders"]
    )

    st.dataframe(
        experiment_summary.round(2), use_container_width=True, hide_index=True
    )
    left, right = st.columns(2)
    with left:
        fig = px.bar(
            experiment_summary, x="experiment_group",
            y="Orders_Per_Assigned_User", color="experiment_group",
            text_auto=".3f",
            title="Night Orders per Assigned User"
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(
            experiment_summary, x="experiment_group",
            y="Variable_CM_Per_Assigned_User", color="experiment_group",
            text_auto=".2f",
            title="Variable CM per Assigned User"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.info(
        "The free-delivery group generated more night orders per assigned user, "
        "but lower variable contribution margin per assigned user. "
        "Fixed night-store costs are not allocated to experiment groups."
    )
else:
    st.info("No experiment-order records are available.")

st.divider()

# --------------------------------------------------
# WEEKLY TRENDS
# --------------------------------------------------
st.header("📅 Weekly Business Trends")

if not filtered.empty:
    weekly_summary = (
        filtered.groupby("week_start")
        .agg(
            Orders=("order_id", "count"),
            Gross_GMV=("gmv", "sum"),
            Variable_CM=("variable_cm", "sum"),
        )
        .reset_index()
        .sort_values("week_start")
    )
    left, right = st.columns(2)
    with left:
        fig = px.line(
            weekly_summary, x="week_start", y="Orders",
            markers=True, title="Weekly Delivered Order Trend"
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.line(
            weekly_summary, x="week_start", y="Variable_CM",
            markers=True, title="Weekly Variable Contribution Margin"
        )
        st.plotly_chart(fig, use_container_width=True)
# --------------------------------------------------
# BONUS ANALYSIS - CUSTOMER INSIGHTS & DEMAND FORECAST
# --------------------------------------------------
st.divider()
st.header("🌙 Night Customer Insights & Demand Forecast")

# BONUS 1: DAYTIME CUSTOMER BEHAVIOUR
st.subheader("☀️ Daytime Behaviour of Night Customers")

night_customers = set(
    orders.loc[
        (orders["since_launch"] == True) &
        (orders["time_period"] == "Night"),
        "customer_id"
    ].unique()
)

bonus_orders = orders[orders["since_launch"] == True].copy()

bonus_orders["customer_group"] = bonus_orders["customer_id"].apply(
    lambda x: "Night Customer" if x in night_customers
    else "Non-night Customer"
)

day_orders = bonus_orders[
    bonus_orders["time_period"] == "Day"
]

day_summary = (
    day_orders.groupby("customer_id")
    .agg(
        daytime_orders=("order_id", "count"),
        daytime_gmv=("gmv", "sum")
    )
)

all_customers = (
    bonus_orders[["customer_id", "customer_group"]]
    .drop_duplicates()
    .set_index("customer_id")
)

day_summary = all_customers.join(day_summary).fillna(0)

customer_comparison = (
    day_summary.groupby("customer_group")
    .agg(
        Total_Customers=("daytime_orders", "size"),
        Customers_With_Day_Orders=(
            "daytime_orders", lambda x: (x > 0).sum()
        ),
        Daytime_Orders=("daytime_orders", "sum"),
        Avg_Daytime_Orders=("daytime_orders", "mean"),
        Avg_Daytime_GMV=("daytime_gmv", "mean")
    )
    .reset_index()
)

st.dataframe(
    customer_comparison.round(2),
    use_container_width=True,
    hide_index=True
)

night_customer_count = len(night_customers)

day_active_night_customers = int(
    day_summary.loc[
        day_summary.index.isin(night_customers),
        "daytime_orders"
    ].gt(0).sum()
)

if night_customer_count > 0:
    daytime_overlap = (
        day_active_night_customers / night_customer_count
    ) * 100

    st.metric(
        "Night Customers Also Ordering During Day",
        f"{daytime_overlap:.2f}%"
    )

st.info(
    "This comparison is descriptive. It does not establish that night "
    "ordering causes additional daytime purchases."
)

st.divider()

# BONUS 2: FOUR-WEEK NIGHT DEMAND FORECAST
st.subheader("📈 Four-Week Night Demand Forecast")

if FORECAST_FILE.exists():
    forecast_data = pd.read_csv(FORECAST_FILE)

    forecast_data["week_start"] = pd.to_datetime(
        forecast_data["week_start"]
    )

    forecast_data = forecast_data.sort_values("week_start")

    st.dataframe(
        forecast_data,
        use_container_width=True,
        hide_index=True
    )

    fig = px.line(
        forecast_data,
        x="week_start",
        y="forecast_night_orders",
        markers=True,
        title="Forecasted Weekly Night Orders"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Forecast based on eight historical weeks using Linear Regression. "
        "These are estimates, not guaranteed future orders."
    )
else:
    st.warning("Night demand forecast CSV was not found.")
# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()
st.markdown(
    """
    **Zippto Night Owl Analytics**

    Data-driven analysis of late-night ordering, profitability and customer behaviour.

    Developed as part of the Data Analyst (Gen AI) assignment.
    """
)
