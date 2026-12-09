
"""
MNC Executive Intelligence Dashboard
Place Laurier — Investment Due Diligence

Author: Matthew Braithwaite
Version: 1.1

Run: python -m streamlit run app/dashboard.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st
from views.growth import render_growth
from views.customers import render_customers


# --- Application Configuration ---

ROOT = Path(__file__).resolve().parents[1]

FACT_PATH = ROOT / "data" / "order_fact.parquet"
LOG_PATH = ROOT / "data" / "cleaning_log.csv"
LOGO_PATH = ROOT / "app" / "assets" / "mnc_logo.svg"
REPORT_PATH = ROOT / "docs" / "executive_summary.pdf"

NAVY = "#102B46"
ORANGE = "#F47721"
BLUE = "#7699B9"

st.set_page_config(
    page_title="MNC | Executive Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --- Load Analytical Dataset ---
# AI-assisted: Cached Parquet loading and cache invalidation.

@st.cache_data(show_spinner="Loading analytical dataset...")
def load_fact_table(path, modified_time):
    return pd.read_parquet(path)


if not FACT_PATH.is_file():
    st.error("The analytical fact table is missing.")
    st.stop()

F = load_fact_table(
    FACT_PATH,
    FACT_PATH.stat().st_mtime_ns
)


# --- Shared Utility Functions ---

def format_metric(value, format_string):
    if pd.isna(value):
        return "N/A"

    return format_string.format(value)


# --- Dashboard Filters ---

min_date = F["order_purchase_ts"].min().date()
max_date = F["order_purchase_ts"].max().date()


# AI-assisted: Streamlit session-state filter reset.
def reset_filters():
    st.session_state["regions"] = []
    st.session_state["channels"] = []
    st.session_state["purchase_period"] = (
        min_date,
        max_date
    )


def apply_filters(df):
    regions = st.sidebar.multiselect(
        "Region",
        options=sorted(df["region"].dropna().unique()),
        key="regions"
    )

    channels = st.sidebar.multiselect(
        "Sales channel",
        options=sorted(df["channel"].dropna().unique()),
        key="channels"
    )

    date_range = st.sidebar.date_input(
        "Purchase period",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="purchase_period"
    )

    st.sidebar.button(
        "Reset filters",
        on_click=reset_filters
    )

    st.sidebar.caption(
        "Empty region or channel selections include all values."
    )

    if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
        st.info("Please select a complete date range.")
        st.stop()

    start_date, end_date = date_range

    df_filtered = df.copy()

    if regions:
        df_filtered = df_filtered[
            df_filtered["region"].isin(regions)
        ]

    if channels:
        df_filtered = df_filtered[
            df_filtered["channel"].isin(channels)
        ]

    df_filtered = df_filtered[
        df_filtered["order_purchase_ts"].dt.date.between(
            start_date,
            end_date
        )
    ]

    return df_filtered


# --- Executive Overview ---

def render_overview(df):
    st.header("Executive Overview")

    st.caption(
        f"Displaying {len(df):,} of {len(F):,} orders"
    )

    if df.empty:
        st.warning("No orders match the selected filters.")
        return

    # Define analytical populations
    df_sales = df[df["is_sale"]]

    df_value_eligible = df[df["is_value_eligible"]]

    df_delivery = df[
        df["order_status"].eq("delivered")
        & df["is_late"].notna()
    ]

    df_reviewed = df[df["review_score"].notna()]

    # Calculate executive KPIs
    gmv = df_value_eligible["order_value"].sum()
    aov = df_value_eligible["order_value"].mean()

    on_time_rate = (
        df_delivery["is_late"].eq(False).mean() * 100
    )

    customer_orders = df_sales.groupby("customer_id").size()

    repeat_rate = customer_orders.gt(1).mean() * 100

    average_review = df_reviewed["review_score"].mean()

    # Executive KPI cards
    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Gross Merchandise Value",
        f"${gmv / 1_000_000:,.2f}M",
        border=True
    )

    k2.metric(
        "Total Orders",
        f"{len(df):,}",
        border=True
    )

    k3.metric(
        "Average Order Value",
        format_metric(aov, "${:,.2f}"),
        border=True
    )

    k4, k5, k6 = st.columns(3)

    k4.metric(
        "On-Time Delivery",
        format_metric(on_time_rate, "{:.2f}%"),
        border=True
    )

    k5.metric(
        "Repeat Buyers",
        format_metric(repeat_rate, "{:.2f}%"),
        border=True
    )

    k6.metric(
        "Average Review",
        format_metric(average_review, "{:.2f} / 5"),
        border=True
    )

    st.caption(
        f"Financially eligible orders: {len(df_value_eligible):,} · "
        f"Known delivery outcomes: {len(df_delivery):,} · "
        f"Reviewed orders: {len(df_reviewed):,}"
    )

    st.caption(
        "Repeat buyers are measured within the selected "
        "period and filters."
    )

    st.divider()

    # Monthly commercial performance
    st.header("Commercial Performance")

    df_monthly_gmv = (
        df_value_eligible.groupby("month")["order_value"]
        .sum()
        .sort_index()
    )

    df_monthly_volume = (
        df.groupby("month")["order_id"]
        .count()
        .sort_index()
    )

    c1, c2 = st.columns(2)

    with c1:
        with st.container(border=True):
            st.subheader("Monthly GMV")

            if df_monthly_gmv.empty:
                st.info("No financially eligible orders.")
            else:
                st.bar_chart(
                    df_monthly_gmv,
                    color=ORANGE
                )

    with c2:
        with st.container(border=True):
            st.subheader("Monthly Order Volume")

            st.line_chart(
                df_monthly_volume,
                color=BLUE
            )

    st.divider()

    render_investment_highlights()


# --- Historical Investment Highlights ---

def render_investment_highlights():
    st.header("Investment Highlights")

    st.caption(
        "Fixed findings from the complete 2024–2025 analysis. "
        "These findings do not change with dashboard filters."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.caption("COMMERCIAL OPPORTUNITY")
            st.subheader("+25.76%")
            st.write("Seasonally adjusted GMV growth.")
            st.caption("Reference: Q1")

    with c2:
        with st.container(border=True):
            st.caption("OPERATIONAL RISK")
            st.subheader("8.45×")
            st.write(
                "Cancellation risk for orders approved "
                "after 48 hours versus within 48 hours."
            )
            st.caption("Reference: Q16")

    with c3:
        with st.container(border=True):
            st.caption("CUSTOMER EXPERIENCE RISK")
            st.subheader("6.28×")
            st.write(
                "Negative review risk for reviewed late "
                "deliveries versus on-time deliveries."
            )
            st.caption("Reference: Q19")

    st.caption(
        "Observed statistical associations do not establish causation."
    )


# --- Data Quality and Methodology ---

def render_data_quality():
    st.header("Data Quality & Methodology")

    st.caption(
        "Full-dataset validation evidence · Not affected by filters"
    )

    if not LOG_PATH.is_file():
        st.warning("The cleaning log is unavailable.")
        return

    cleaning_log = pd.read_csv(LOG_PATH)

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Documented Defects",
        len(cleaning_log),
        border=True
    )

    c2.metric(
        "Fact Table Records",
        f"{len(F):,}",
        border=True
    )

    c3.metric(
        "Analytical Columns",
        len(F.columns),
        border=True
    )

    st.subheader("Data-Quality Audit")

    st.dataframe(
        cleaning_log,
        hide_index=True
    )

    st.caption(
        "Defect counts represent occurrences across "
        "source tables, not necessarily distinct records."
    )

    st.divider()

    st.subheader("Quality Assurance")

    with st.container(border=True):
        st.write("**Layer 1 — Source data integrity**")
        st.write("Instructor-provided sanity tests.")

        st.write("**Layer 2 — Transformation integrity**")
        st.write(
            "Notebook cleaning assertions, feature validation, "
            "join verification and financial reconciliation."
        )

        st.write("**Layer 3 — Data product integrity**")
        st.write(
            "Independent automated tests against "
            "the exported Parquet dataset."
        )

    st.subheader("Recorded Release Validation")

    st.caption(
        "Fresh-clone validation — December 9, 2026. "
        "Historical test results, not live test execution."
    )

    t1, t2, t3 = st.columns(3)

    t1.metric("Tests Passed", 12, border=True)
    t2.metric("Expected Skips", 2, border=True)
    t3.metric("Tests Failed", 0, border=True)

    st.write(
        "All seven dataset and business regression metrics "
        "matched the original analytical baseline."
    )

    st.divider()

    st.subheader("Analytical Principles")

    st.markdown("""
- Preserve original source data.
- Investigate defects before applying corrections.
- Justify transformations with supporting evidence.
- Maintain consistent analytical definitions.
- Distinguish statistical association from causation.
- Present aggregated business findings.
""")


# --- Sidebar Navigation ---
# AI-assisted: Application navigation and page dispatch structure.

if LOGO_PATH.is_file():
    st.sidebar.image(str(LOGO_PATH))
else:
    st.sidebar.title("MNC")

st.sidebar.caption("Executive Intelligence")
st.sidebar.divider()

st.sidebar.header("Workspace")

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Growth & Demand",
        "Customers",
        "Products & Sellers",
        "Operations & Logistics",
        "Payment Intelligence",
        "Customer Satisfaction",
        "Recommendations",
        "Data Quality & Methodology"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()


# --- Application Header ---

st.title("Place Laurier")

st.caption(
    "Marché Nordique Capital · Investment Due Diligence "
    "· Historical data: 2024–2025"
)


# --- Application Page Routing ---

st.sidebar.header("Dashboard Filters")

df_filtered = apply_filters(F)

if page == "Executive Overview":

    render_overview(df_filtered)

elif page == "Growth & Demand":

    render_growth(
        df_filtered,
        st.session_state["purchase_period"]
    )
    
elif page == "Customers":

    render_customers(df_filtered, F)

elif page == "Data Quality & Methodology":

    st.sidebar.caption(
        "This workspace is not affected by filters."
    )

    render_data_quality()

else:

    st.header(page)

    st.info(
        "This analytical workspace will be implemented "
        "in the next development iteration."
    )


# --- Executive Report Download ---

st.sidebar.divider()
st.sidebar.subheader("Documentation")

if REPORT_PATH.is_file():
    st.sidebar.download_button(
        label="Executive Report (PDF)",
        data=REPORT_PATH.read_bytes(),
        file_name="MNC_Place_Laurier_Executive_Report.pdf",
        mime="application/pdf"
    )
else:
    st.sidebar.caption("Executive report unavailable.")


# --- Application Footer ---

st.divider()

st.caption(
    "Marché Nordique Capital | Place Laurier | "
    "Synthetic educational dataset | Version 1.1"
)

st.caption(
    "Source: Validated analytical fact table. "
    "GMV represents transaction value, not marketplace revenue."
)
