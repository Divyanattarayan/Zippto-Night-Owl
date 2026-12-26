import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl Analytics")
st.caption("Public Business Intelligence Dashboard | Post-launch Analysis")

LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_STORE_COST_PER_STORE_PER_NIGHT = 2300

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DATA_DIR = BASE_DIR / "public_data"

# ==========================================================
# LOAD PUBLIC AGGREGATED DATA
# ==========================================================

@st.cache_data
def load_data():

    required_files = {
        "orders": "public_orders_aggregate.csv",
        "hourly": "public_hourly_aggregate.csv",
        "experiment": "public_experiment_summary.csv",
        "customers": "public_customer_insights.csv",
        "group_sizes": "public_experiment_group_sizes.csv"
    }

    data = {}

    for key, filename in required_files.items():

        file_path = PUBLIC_DATA_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing public dashboard file: {filename}"
            )

        data[key] = pd.read_csv(file_path)

    # Convert dates
    data["orders"]["week_start"] = pd.to_datetime(
        data["orders"]["week_start"]
    )

    # Convert numeric columns
    for key in ["orders", "hourly", "experiment"]:
        for column in data[key].columns:
            if column not in ["city", "week_start",
                              "time_period", "experiment_group"]:
                data[key][column] = pd.to_numeric(
                    data[key][column], errors="coerce"
                )

    return data


try:
    data = load_data()

    orders = data["orders"]
    hourly = data["hourly"]
    experiment = data["experiment"]
    customers = data["customers"]
    group_sizes = data["group_sizes"]

except Exception as exc:
    st.error(f"Unable to load dashboard data: {exc}")
    st.stop()


# ==========================================================
# SIDEBAR FILTERS
# ==========================================================

st.sidebar.title("Dashboard Filters")

# 1. City filter
available_cities = sorted(orders["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "1. Select Cities",
    available_cities,
    default=available_cities
)

# 2. Time period filter
available_periods = sorted(
    orders["time_period"].dropna().unique()
)

selected_periods = st.sidebar.multiselect(
    "2. Select Time Period",
    available_periods,
    default=available_periods
)

# 3. Weekly date range
available_weeks = sorted(
    orders["week_start"].dropna().unique()
)

if len(available_weeks) > 0:

    selected_date_range = st.sidebar.date_input(
        "3. Select Weekly Date Range",
        value=(
            pd.Timestamp(available_weeks[0]).date(),
            pd.Timestamp(available_weeks[-1]).date()
        ),
        min_value=pd.Timestamp(available_weeks[0]).date(),
        max_value=pd.Timestamp(available_weeks[-1]).date()
    )

    if isinstance(selected_date_range, tuple) and len(selected_date_range) == 2:
        start_date, end_date = selected_date_range
    else:
        start_date = selected_date_range
        end_date = selected_date_range

else:
    start_date = None
    end_date = None


# 4. Hour band filter
hour_bands = {
    "Night (00:00–03:59)": list(range(0, 4)),
    "Early Morning (04:00–05:59)": list(range(4, 6)),
    "Day (06:00–21:59)": list(range(6, 22)),
    "Late Night (22:00–23:59)": list(range(22, 24))
}

selected_hour_bands = st.sidebar.multiselect(
    "4. Select Hour Band",
    list(hour_bands.keys()),
    default=list(hour_bands.keys())
)


# 5. Week selection
week_labels = {
    pd.Timestamp(week).strftime("%Y-%m-%d"): pd.Timestamp(week)
    for week in available_weeks
}

selected_week_labels = st.sidebar.multiselect(
    "5. Select Weeks",
    list(week_labels.keys()),
    default=list(week_labels.keys())
)

selected_week_dates = [
    week_labels[label] for label in selected_week_labels
]


# 6. Experiment group filter
available_groups = sorted(
    experiment["experiment_group"].dropna().unique()
)

selected_experiment_groups = st.sidebar.multiselect(
    "6. Select Experiment Group",
    available_groups,
    default=available_groups
)


# ==========================================================
# APPLY MAIN FILTERS
# ==========================================================

filtered_orders = orders.copy()

if selected_cities:
    filtered_orders = filtered_orders[
        filtered_orders["city"].isin(selected_cities)
    ]
else:
    filtered_orders = filtered_orders.iloc[0:0]

if selected_periods:
    filtered_orders = filtered_orders[
        filtered_orders["time_period"].isin(selected_periods)
    ]
else:
    filtered_orders = filtered_orders.iloc[0:0]

if start_date is not None and end_date is not None:

    filtered_orders = filtered_orders[
        (filtered_orders["week_start"].dt.date >= start_date)
        & (filtered_orders["week_start"].dt.date <= end_date)
    ]

if selected_week_dates:
    filtered_orders = filtered_orders[
        filtered_orders["week_start"].isin(selected_week_dates)
    ]
else:
    filtered_orders = filtered_orders.iloc[0:0]


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def safe_sum(df, column):

    if column not in df.columns or df.empty:
        return 0

    return df[column].fillna(0).sum()


def format_currency(value):

    return f"₹{value:,.2f}"


def format_number(value):

    return f"{value:,.0f}"


# ==========================================================
# 1. EXECUTIVE OVERVIEW
# ==========================================================

st.header("1. Executive Overview")

total_orders = safe_sum(filtered_orders, "orders")
total_gmv = safe_sum(filtered_orders, "gross_gmv")
total_variable_cm = safe_sum(filtered_orders, "variable_cm")

aov = total_gmv / total_orders if total_orders else 0

cm_per_order = (
    total_variable_cm / total_orders
    if total_orders else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Orders", format_number(total_orders))
col2.metric("Gross GMV", format_currency(total_gmv))
col3.metric("Average Order Value", format_currency(aov))
col4.metric(
    "Variable CM / Order",
    format_currency(cm_per_order)
)

st.caption(
    "Financial figures in this public dashboard show variable contribution. "
    "They do not represent fully loaded contribution after fixed store costs."
)


# ==========================================================
# 2. DAY VS NIGHT PERFORMANCE
# ==========================================================

st.header("2. Day vs Night Performance")

if not filtered_orders.empty:

    period_summary = (
        filtered_orders
        .groupby("time_period", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            variable_cm=("variable_cm", "sum")
        )
    )

    period_summary["aov"] = (
        period_summary["gross_gmv"]
        / period_summary["orders"].replace(0, pd.NA)
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            period_summary,
            x="time_period",
            y="orders",
            title="Orders by Time Period",
            text_auto=True
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            period_summary,
            x="time_period",
            y="aov",
            title="Average Order Value by Time Period",
            text_auto=".2f"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(period_summary, use_container_width=True)

else:
    st.info("No data available for the selected filters.")


# ==========================================================
# 3. CITY PERFORMANCE
# ==========================================================

st.header("3. City Performance")

if not filtered_orders.empty:

    city_summary = (
        filtered_orders
        .groupby("city", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            variable_cm=("variable_cm", "sum")
        )
    )

    city_summary["aov"] = (
        city_summary["gross_gmv"]
        / city_summary["orders"].replace(0, pd.NA)
    )

    city_summary["variable_cm_per_order"] = (
        city_summary["variable_cm"]
        / city_summary["orders"].replace(0, pd.NA)
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            city_summary,
            x="city",
            y="orders",
            title="Orders by City",
            text_auto=True
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            city_summary,
            x="city",
            y="variable_cm_per_order",
            title="Variable Contribution per Order by City",
            text_auto=".2f"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(city_summary, use_container_width=True)

else:
    st.info("No city data available.")


# ==========================================================
# 4. HOURLY ORDER ANALYSIS
# ==========================================================

st.header("4. Hourly Order Analysis")

hourly_filtered = hourly.copy()

# Hourly data is overall, not split by city or week.
# City and week filters therefore do not apply here.

if selected_periods:
    hourly_filtered = hourly_filtered[
        hourly_filtered["time_period"].isin(selected_periods)
    ]
else:
    hourly_filtered = hourly_filtered.iloc[0:0]

selected_hours = []

for band in selected_hour_bands:
    selected_hours.extend(hour_bands[band])

hourly_filtered = hourly_filtered[
    hourly_filtered["order_hour"].isin(selected_hours)
]

if not hourly_filtered.empty:

    hourly_filtered = hourly_filtered.sort_values("order_hour")

    fig = px.bar(
        hourly_filtered,
        x="order_hour",
        y="orders",
        color="time_period",
        title="Orders by Hour",
        labels={
            "order_hour": "Hour of Day",
            "orders": "Number of Orders"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(hourly_filtered, use_container_width=True)

else:
    st.info("No hourly data available for the selected filters.")


# ==========================================================
# 5. DELIVERY PERFORMANCE
# ==========================================================

st.header("5. Delivery Performance")

if "on_time_orders" in filtered_orders.columns:

    delivery_summary = (
        filtered_orders
        .groupby("time_period", as_index=False)
        .agg(
            total_orders=("orders", "sum"),
            on_time_orders=("on_time_orders", "sum")
        )
    )

    delivery_summary["on_time_rate"] = (
        delivery_summary["on_time_orders"]
        / delivery_summary["total_orders"].replace(0, pd.NA)
        * 100
    )

    fig = px.bar(
        delivery_summary,
        x="time_period",
        y="on_time_rate",
        title="On-Time Delivery Rate",
        text_auto=".2f"
    )

    fig.update_yaxes(title="On-Time Rate (%)")

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(delivery_summary, use_container_width=True)

else:
    st.info("On-time delivery data is not available.")


# ==========================================================
# 6. EXPERIMENT ANALYSIS
# ==========================================================

st.header("6. Experiment Analysis")

experiment_filtered = experiment.copy()

if selected_experiment_groups:

    experiment_filtered = experiment_filtered[
        experiment_filtered["experiment_group"].isin(
            selected_experiment_groups
        )
    ]

else:
    experiment_filtered = experiment_filtered.iloc[0:0]

if not experiment_filtered.empty:

    display_columns = [
        "experiment_group",
        "assigned_users",
        "total_orders",
        "orders_per_assigned_user",
        "gross_aov",
        "cm_per_order",
        "cm_per_assigned_user"
    ]

    display_columns = [
        column for column in display_columns
        if column in experiment_filtered.columns
    ]

    st.dataframe(
        experiment_filtered[display_columns],
        use_container_width=True
    )

    if "orders_per_assigned_user" in experiment_filtered.columns:

        fig = px.bar(
            experiment_filtered,
            x="experiment_group",
            y="orders_per_assigned_user",
            title="Orders per Assigned User",
            text_auto=".3f"
        )

        st.plotly_chart(fig, use_container_width=True)

    if "cm_per_assigned_user" in experiment_filtered.columns:

        fig = px.bar(
            experiment_filtered,
            x="experiment_group",
            y="cm_per_assigned_user",
            title="Contribution Margin per Assigned User",
            text_auto=".2f"
        )

        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Select at least one experiment group.")


# ==========================================================
# 7. WEEKLY TRENDS
# ==========================================================

st.header("7. Weekly Trends")

if not filtered_orders.empty:

    weekly_summary = (
        filtered_orders
        .groupby("week_start", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gross_gmv=("gross_gmv", "sum"),
            variable_cm=("variable_cm", "sum")
        )
        .sort_values("week_start")
    )

    fig = px.line(
        weekly_summary,
        x="week_start",
        y="orders",
        markers=True,
        title="Weekly Order Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig = px.line(
        weekly_summary,
        x="week_start",
        y="gross_gmv",
        markers=True,
        title="Weekly Gross GMV Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(weekly_summary, use_container_width=True)

else:
    st.info("No weekly data available.")


# ==========================================================
# 8. CUSTOMER BEHAVIOUR
# ==========================================================

st.header("8. Customer Behaviour")

st.caption(
    "These are pre-aggregated customer insights for the full post-launch "
    "period. They are not affected by city, week, or time-period filters."
)

if not customers.empty:

    st.dataframe(customers, use_container_width=True)

    # Identify likely cohort column using the public aggregate labels.
    cohort_column = None

    for column in customers.columns:

        values = customers[column].astype(str).str.lower()

        if values.str.contains("night customer|non-night customer").any():
            cohort_column = column
            break

    if cohort_column is not None:

        st.write("Customer cohort comparison")

        numeric_columns = customers.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:

            metric = st.selectbox(
                "Choose customer metric",
                numeric_columns,
                key="customer_metric"
            )

            fig = px.bar(
                customers,
                x=cohort_column,
                y=metric,
                title=f"{metric.replace('_', ' ').title()} by Customer Cohort"
            )

            st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Customer insights are not available.")


# ==========================================================
# 9. NIGHT DEMAND FORECAST
# ==========================================================

st.header("9. Night Demand Forecast")

st.caption(
    "Forecast estimates are based on the previously calculated trend. "
    "They are not live predictions."
)

FORECAST_FILE = (
    BASE_DIR.parent
    / "outputs"
    / "bonus_night_demand_forecast.csv"
)

if FORECAST_FILE.exists():

    forecast = pd.read_csv(FORECAST_FILE)

    st.dataframe(forecast, use_container_width=True)

    date_column = next(
        (
            column for column in forecast.columns
            if "date" in column.lower() or "week" in column.lower()
        ),
        None
    )

    forecast_column = next(
        (
            column for column in forecast.columns
            if "forecast" in column.lower()
            or "predicted" in column.lower()
        ),
        None
    )

    if date_column and forecast_column:

        fig = px.line(
            forecast,
            x=date_column,
            y=forecast_column,
            markers=True,
            title="Forecasted Night Orders"
        )

        st.plotly_chart(fig, use_container_width=True)

else:
    st.warning(
        "Forecast file not found. Other dashboard sections will continue "
        "to work normally."
    )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.caption(
    "Zippto Night Owl Analytics | Public dashboard | "
    "Data aggregated to protect customer and order privacy."
)