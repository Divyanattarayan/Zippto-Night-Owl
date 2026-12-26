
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

BASE_DIR = Path(__file__).resolve().parent.parent
PUBLIC_DIR = BASE_DIR / "dashboard" / "public_data"
FORECAST_FILE = BASE_DIR / "outputs" / "bonus_night_demand_forecast.csv"

LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_STORE_COST_PER_STORE_PER_NIGHT = 2300
STORES_PER_CITY = 4

# --------------------------------------------------
# LOAD PUBLIC DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    orders = pd.read_csv(
        PUBLIC_DIR / "public_orders_aggregate.csv"
    )

    hourly = pd.read_csv(
        PUBLIC_DIR / "public_hourly_aggregate.csv"
    )

    experiment = pd.read_csv(
        PUBLIC_DIR / "public_experiment_summary.csv"
    )

    customers = pd.read_csv(
        PUBLIC_DIR / "public_customer_insights.csv"
    )

    group_sizes = pd.read_csv(
        PUBLIC_DIR / "public_experiment_group_sizes.csv"
    )

    orders["week_start"] = pd.to_datetime(
        orders["week_start"]
    )

    return orders, hourly, experiment, customers, group_sizes


try:
    orders, hourly, experiment, customers, group_sizes = load_data()

except Exception as exc:
    st.error(f"Unable to load public dashboard data: {exc}")
    st.stop()


# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("🌙 Zippto Night Owl Analytics")

st.markdown(
    """
    **Night Delivery Business Performance Dashboard**

    An interactive analysis of Zippto's midnight grocery delivery
    operations, unit economics, customer behaviour and experiment results.
    """
)

st.caption(
    "Analysis period begins 28 September 2026 | "
    "All figures are based on aggregated data."
)

st.divider()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

cities = sorted(orders["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    cities,
    default=cities
)

periods = sorted(orders["time_period"].dropna().unique())

selected_periods = st.sidebar.multiselect(
    "Select Time Period",
    periods,
    default=periods
)

weeks = sorted(orders["week_start"].dropna().unique())

selected_weeks = st.sidebar.multiselect(
    "Select Weeks",
    weeks,
    default=weeks,
    format_func=lambda x: x.strftime("%d %b %Y")
)

filtered = orders[
    orders["city"].isin(selected_cities)
    & orders["time_period"].isin(selected_periods)
    & orders["week_start"].isin(selected_weeks)
].copy()

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def format_currency(value):
    return f"₹{value:,.2f}"


def calculate_fixed_cost(frame):

    if "Night" not in selected_periods:
        return 0

    number_of_cities = frame["city"].nunique()
    number_of_weeks = frame["week_start"].nunique()

    night_count = number_of_weeks * 7

    return (
        number_of_cities
        * STORES_PER_CITY
        * night_count
        * NIGHT_STORE_COST_PER_STORE_PER_NIGHT
    )


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.header("📊 Key Performance Indicators")

total_orders = filtered["orders"].sum()
total_gmv = filtered["gross_gmv"].sum()
total_revenue = filtered["net_revenue"].sum()
total_variable_cm = filtered["variable_cm"].sum()
total_on_time = filtered["on_time_orders"].sum()

fixed_cost = calculate_fixed_cost(filtered)

fully_loaded_cm = total_variable_cm - fixed_cost

aov = (
    total_gmv / total_orders
    if total_orders else 0
)

cm_per_order = (
    fully_loaded_cm / total_orders
    if total_orders else 0
)

on_time_rate = (
    total_on_time / total_orders * 100
    if total_orders else 0
)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Delivered Orders", f"{total_orders:,.0f}")
c2.metric("Gross GMV", format_currency(total_gmv))
c3.metric("Gross AOV", format_currency(aov))
c4.metric("Fully Loaded CM", format_currency(fully_loaded_cm))
c5.metric("On-Time Delivery", f"{on_time_rate:.2f}%")

st.caption(
    "Fully loaded CM subtracts estimated night store fixed costs. "
    "Fixed costs are estimated using selected weeks and cities."
)

st.divider()


# --------------------------------------------------
# DAY VS NIGHT ANALYSIS
# --------------------------------------------------

st.header("🌞 Day vs Night Performance")

period_summary = (
    filtered.groupby("time_period", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        Gross_GMV=("gross_gmv", "sum"),
        Net_Revenue=("net_revenue", "sum"),
        Variable_CM=("variable_cm", "sum"),
        On_Time_Orders=("on_time_orders", "sum")
    )
)

period_summary["AOV"] = (
    period_summary["Gross_GMV"]
    / period_summary["Orders"]
)

period_summary["On_Time_Rate"] = (
    period_summary["On_Time_Orders"]
    / period_summary["Orders"] * 100
)

left, right = st.columns(2)

with left:
    fig = px.bar(
        period_summary,
        x="time_period",
        y="Orders",
        color="time_period",
        title="Delivered Orders: Day vs Night"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        period_summary,
        x="time_period",
        y="AOV",
        color="time_period",
        title="Average Order Value"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    period_summary,
    use_container_width=True,
    hide_index=True
)

st.divider()


# --------------------------------------------------
# CITY PERFORMANCE
# --------------------------------------------------

st.header("🏙️ City Performance")

city_summary = (
    filtered.groupby("city", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        Gross_GMV=("gross_gmv", "sum"),
        Net_Revenue=("net_revenue", "sum"),
        Variable_CM=("variable_cm", "sum"),
        On_Time_Orders=("on_time_orders", "sum")
    )
)

city_summary["Fixed_Cost"] = 0

if "Night" in selected_periods:
    city_summary["Fixed_Cost"] = (
        city_summary["city"].map(
            filtered.groupby("city")["week_start"].nunique()
        )
        * 7
        * STORES_PER_CITY
        * NIGHT_STORE_COST_PER_STORE_PER_NIGHT
    )

city_summary["Fully_Loaded_CM"] = (
    city_summary["Variable_CM"]
    - city_summary["Fixed_Cost"]
)

city_summary["CM_Per_Order"] = (
    city_summary["Fully_Loaded_CM"]
    / city_summary["Orders"]
)

city_summary["On_Time_Rate"] = (
    city_summary["On_Time_Orders"]
    / city_summary["Orders"] * 100
)

fig = px.bar(
    city_summary,
    x="city",
    y="Fully_Loaded_CM",
    color="city",
    title="Fully Loaded Contribution Margin by City"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    city_summary,
    use_container_width=True,
    hide_index=True
)

st.divider()


# --------------------------------------------------
# HOURLY ANALYSIS
# --------------------------------------------------

st.header("🕒 Hourly Order Analysis")

st.info(
    "Hourly analysis shows overall hourly performance across all cities "
    "and the full analysis period. It is not affected by city or week filters."
)

hourly_filtered = hourly[
    hourly["time_period"].isin(selected_periods)
].copy()

hourly_summary = (
    hourly_filtered.groupby("order_hour", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        Gross_GMV=("gross_gmv", "sum"),
        Variable_CM=("variable_cm", "sum")
    )
)

hourly_summary["Hour"] = (
    hourly_summary["order_hour"].astype(str).str.zfill(2) + ":00"
)

fig = px.bar(
    hourly_summary,
    x="Hour",
    y="Orders",
    title="Orders by Hour"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    hourly_summary,
    use_container_width=True,
    hide_index=True
)

st.divider()


# --------------------------------------------------
# DELIVERY PERFORMANCE
# --------------------------------------------------

st.header("🚴 Delivery Performance")

delivery_summary = (
    filtered.groupby("time_period", as_index=False)
    .agg(
        Total_Orders=("orders", "sum"),
        On_Time_Orders=("on_time_orders", "sum")
    )
)

delivery_summary["On_Time_Percentage"] = (
    delivery_summary["On_Time_Orders"]
    / delivery_summary["Total_Orders"] * 100
)

fig = px.bar(
    delivery_summary,
    x="time_period",
    y="On_Time_Percentage",
    color="time_period",
    title="On-Time Delivery Percentage"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    delivery_summary,
    use_container_width=True,
    hide_index=True
)

st.divider()


# --------------------------------------------------
# EXPERIMENT ANALYSIS
# --------------------------------------------------

st.header("🧪 Free Delivery Experiment Analysis")

st.markdown(
    """
    This experiment compares night-order performance between
    the control group and the free-delivery group.
    """
)

experiment_display = experiment.copy()

experiment_display = experiment_display[
    [
        "experiment_group",
        "assigned_users",
        "total_orders",
        "orders_per_assigned_user",
        "gross_aov",
        "variable_cm",
        "cm_per_assigned_user",
        "cm_per_order"
    ]
]

st.dataframe(
    experiment_display,
    use_container_width=True,
    hide_index=True
)

left, right = st.columns(2)

with left:
    fig = px.bar(
        experiment,
        x="experiment_group",
        y="orders_per_assigned_user",
        color="experiment_group",
        title="Night Orders per Assigned User"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        experiment,
        x="experiment_group",
        y="cm_per_assigned_user",
        color="experiment_group",
        title="Contribution Margin per Assigned User"
    )
    st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Experiment metrics use the complete assigned-user cohorts and "
    "are independent of the dashboard's city and week filters."
)

st.divider()


# --------------------------------------------------
# WEEKLY TRENDS
# --------------------------------------------------

st.header("📅 Weekly Business Trends")

weekly_summary = (
    filtered.groupby("week_start", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        Gross_GMV=("gross_gmv", "sum"),
        Variable_CM=("variable_cm", "sum")
    )
)

weekly_summary["Week"] = (
    weekly_summary["week_start"].dt.strftime("%d %b %Y")
)

fig = px.line(
    weekly_summary,
    x="Week",
    y="Orders",
    markers=True,
    title="Weekly Delivered Orders"
)

st.plotly_chart(fig, use_container_width=True)

fig = px.line(
    weekly_summary,
    x="Week",
    y="Variable_CM",
    markers=True,
    title="Weekly Variable Contribution Margin"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()


# --------------------------------------------------
# CUSTOMER BEHAVIOUR
# --------------------------------------------------

st.header("👥 Night Customer Daytime Behaviour")

st.info(
    "These are overall since-launch customer insights. "
    "They are not affected by the selected city, week or time-period filters."
)

st.dataframe(
    customers,
    use_container_width=True,
    hide_index=True
)

night_customer = customers[
    customers["customer_group"] == "Night Customers"
]

if not night_customer.empty:

    row = night_customer.iloc[0]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Night Customers",
        f"{row['total_customers']:,.0f}"
    )

    c2.metric(
        "Repeat Night Customers",
        f"{row['repeat_night_customers']:,.0f}"
    )

    c3.metric(
        "Night Repeat Rate",
        f"{row['night_repeat_rate_pct']:.2f}%"
    )

st.divider()


# --------------------------------------------------
# NIGHT DEMAND FORECAST
# --------------------------------------------------

st.header("🔮 Night Demand Forecast")

if FORECAST_FILE.exists():

    forecast = pd.read_csv(FORECAST_FILE)

    st.info(
        "Forecast values are estimates based on historical trends "
        "and should not be treated as guaranteed demand."
    )

    st.dataframe(
        forecast,
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning(
        "Forecast file was not found. "
        "Please check outputs/bonus_night_demand_forecast.csv."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Zippto Night Owl Analytics | Data Analytics Project | "
    "Public dashboard uses aggregated datasets only."
)
