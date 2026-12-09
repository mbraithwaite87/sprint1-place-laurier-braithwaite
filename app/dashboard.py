
"""
MNC Executive Intelligence Dashboard
Place Laurier — Investment Due Diligence

Author: Matthew Braithwaite

Consumes the validated analytical fact table generated
by the Sprint 1 notebook.

Run: streamlit run app/dashboard.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st


# --- Application Configuration ---

ROOT = Path(__file__).resolve().parents[1]
FACT_PATH = ROOT / "data" / "order_fact.parquet"

st.set_page_config(
    page_title="MNC | Executive Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --- Load Validated Analytical Dataset ---
# AI-assisted: Cached Parquet loading and application error handling.

@st.cache_data(show_spinner="Loading analytical dataset...")
def load_fact_table(path, modified_time):
    return pd.read_parquet(path)


if not FACT_PATH.is_file():
    st.error(
        "The analytical fact table is missing. "
        "Execute the analytical notebook first."
    )
    st.stop()

F = load_fact_table(
    FACT_PATH,
    FACT_PATH.stat().st_mtime_ns
)


# --- Application Header ---

st.title("Marché Nordique Capital")
st.subheader("Place Laurier | Executive Intelligence")

st.caption(
    "Investment Due Diligence · "
    "Data Analyst — Sprint 1 · "
    "Historical data: 2024–2025"
)

st.divider()


# --- Sidebar Filters ---

st.sidebar.title("MNC")
st.sidebar.caption("Executive Intelligence")

st.sidebar.header("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Region",
    options=sorted(F["region"].dropna().unique())
)

channels = st.sidebar.multiselect(
    "Sales channel",
    options=sorted(F["channel"].dropna().unique())
)

min_date = F["order_purchase_ts"].min().date()
max_date = F["order_purchase_ts"].max().date()

date_range = st.sidebar.date_input(
    "Purchase period",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

st.sidebar.caption(
    "Leaving region or channel empty includes all values."
)


# --- Apply Dashboard Filters ---

df_filtered = F.copy()

if regions:
    df_filtered = df_filtered[
        df_filtered["region"].isin(regions)
    ]

if channels:
    df_filtered = df_filtered[
        df_filtered["channel"].isin(channels)
    ]

if len(date_range) != 2:
    st.info("Please select a complete date range.")
    st.stop()

start_date, end_date = date_range

df_filtered = df_filtered[
    df_filtered["order_purchase_ts"].dt.date.between(
        start_date,
        end_date
    )
]

if df_filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()


# --- Define Analytical Populations ---

df_sales = df_filtered[
    df_filtered["is_sale"]
]

df_value_eligible = df_filtered[
    df_filtered["is_value_eligible"]
]

df_delivery = df_filtered[
    df_filtered["order_status"].eq("delivered")
    & df_filtered["is_late"].notna()
]

df_reviewed = df_filtered[
    df_filtered["review_score"].notna()
]


# --- Calculate Executive KPIs ---

total_orders = len(df_filtered)

gmv = df_value_eligible["order_value"].sum()

aov = df_value_eligible["order_value"].mean()

on_time_rate = (
    df_delivery["is_late"].eq(False).mean() * 100
)

average_review = df_reviewed["review_score"].mean()

customer_orders = df_sales.groupby("customer_id").size()

repeat_rate = customer_orders.gt(1).mean() * 100


# --- Format Missing KPI Values ---

def format_metric(value, format_string):
    if pd.isna(value):
        return "N/A"

    return format_string.format(value)


# --- Executive Overview ---

st.header("Executive Overview")

st.caption(
    f"Displaying {total_orders:,} of {len(F):,} orders"
)

k1, k2, k3 = st.columns(3)

k1.metric(
    "Gross Merchandise Value",
    f"${gmv / 1_000_000:,.2f}M"
)

k2.metric(
    "Total Orders",
    f"{total_orders:,}"
)

k3.metric(
    "Average Order Value",
    format_metric(aov, "${:,.2f}")
)

k4, k5, k6 = st.columns(3)

k4.metric(
    "On-Time Delivery",
    format_metric(on_time_rate, "{:.2f}%")
)

k5.metric(
    "Repeat Buyers",
    format_metric(repeat_rate, "{:.2f}%")
)

k6.metric(
    "Average Review",
    format_metric(average_review, "{:.2f} / 5")
)

st.caption(
    "Repeat buyers are customers with multiple purchasing "
    "orders within the selected period and filters."
)

st.divider()


# --- Monthly Commercial Performance ---

st.header("Commercial Performance")

df_monthly_gmv = (
    df_value_eligible.groupby("month")["order_value"]
    .sum()
    .sort_index()
)

df_monthly_volume = (
    df_filtered.groupby("month")["order_id"]
    .count()
    .sort_index()
)

c1, c2 = st.columns(2)

with c1:
    st.subheader("Monthly GMV")

    if df_monthly_gmv.empty:
        st.info("No financially eligible orders.")
    else:
        st.bar_chart(
            df_monthly_gmv,
            color="#F47721"
        )

with c2:
    st.subheader("Monthly Order Volume")

    st.line_chart(
        df_monthly_volume,
        color="#7699B9"
    )


# --- Application Footer ---

st.divider()

st.caption(
    "Marché Nordique Capital | Place Laurier | "
    "Synthetic educational dataset | Version 1.0"
)

st.caption(
    "Source: Validated analytical fact table. "
    "GMV represents transaction value, not marketplace revenue."
)
