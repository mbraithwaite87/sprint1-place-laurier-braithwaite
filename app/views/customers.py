
"""
Customer Intelligence — Q5 to Q8
MNC Executive Intelligence Dashboard
"""

# AI-assisted: Customer workspace implementation,
# cohort visualization and customer concentration analysis.

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st


ORANGE = "#F47721"
BLUE = "#7699B9"
NAVY = "#102B46"
WHITE = "#F1F5F9"


# --- Shared Customer Aggregation ---

def build_customer_summary(df):

    df_sales = df[df["is_sale"]]

    df_value = df_sales[
        df_sales["is_value_eligible"]
    ]

    customer_summary = (
        df_sales.groupby("customer_id")
        .agg(order_frequency=("order_id", "count"))
    )

    customer_value = (
        df_value.groupby("customer_id")
        .agg(
            gmv=("order_value", "sum"),
            eligible_orders=("order_id", "count")
        )
    )

    customer_summary = customer_summary.join(
        customer_value,
        how="left"
    )

    customer_summary["is_repeat"] = (
        customer_summary["order_frequency"] > 1
    )

    customer_summary["customer_aov"] = (
        customer_summary["gmv"] /
        customer_summary["eligible_orders"]
    )

    return customer_summary


# --- Q5: Repeat Purchasing ---

def render_repeat_buyers(df_customers):

    st.subheader("Repeat Purchase Behaviour")

    if df_customers.empty:
        st.info("No purchasing customers in this selection.")
        return

    df_repeat = (
        df_customers.groupby("is_repeat")
        .agg(
            customers=("order_frequency", "size"),
            gmv=("gmv", "sum")
        )
        .reindex([False, True], fill_value=0)
    )

    df_repeat.index = ["One-time", "Repeat"]

    total_customers = df_repeat["customers"].sum()
    total_gmv = df_repeat["gmv"].sum()

    df_repeat["Customer share (%)"] = (
        df_repeat["customers"] / total_customers * 100
    )

    if total_gmv > 0:
        df_repeat["GMV share (%)"] = (
            df_repeat["gmv"] / total_gmv * 100
        )
    else:
        df_repeat["GMV share (%)"] = np.nan

    repeat_rate = (
        df_repeat.loc["Repeat", "Customer share (%)"]
    )

    repeat_gmv_share = (
        df_repeat.loc["Repeat", "GMV share (%)"]
    )

    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Purchasing Customers",
        f"{total_customers:,}",
        border=True
    )

    k2.metric(
        "Repeat Buyers",
        f"{repeat_rate:.2f}%",
        border=True
    )

    k3.metric(
        "Repeat Buyer GMV Share",
        (
            f"{repeat_gmv_share:.2f}%"
            if pd.notna(repeat_gmv_share)
            else "N/A"
        ),
        border=True
    )

    st.bar_chart(
        df_repeat[[
            "Customer share (%)",
            "GMV share (%)"
        ]],
        color=[BLUE, ORANGE],
        stack=False
    )

    st.dataframe(df_repeat.round(2))

    st.caption(
        "Customers without known financial value: "
        f"{df_customers['gmv'].isna().sum():,}"
    )

    st.caption(
        "Repeat purchasing is measured within the "
        "selected period and filters."
    )

    st.divider()

    st.info(
        "Historical finding: 26.76% of purchasing "
        "customers generated 68.40% of total GMV. "
        "Customer retention should therefore be a "
        "strategic business priority."
    )

    st.caption("Reference: Q5 · Full-dataset finding")


# --- Q6: Monthly Cohort Retention ---

# AI-assisted: Fixed observation window and cohort heatmap.

def render_cohort_retention(full_df):

    st.subheader("Monthly Customer Retention")

    st.caption(
        "Historical analysis of 2024 acquisition cohorts. "
        "Global filters do not affect this workspace tab."
    )

    df_cohort = full_df.loc[
        full_df["is_sale"],
        ["customer_id", "order_purchase_ts"]
    ].copy()

    df_cohort["purchase_month"] = (
        df_cohort["order_purchase_ts"]
        .dt.to_period("M")
    )

    df_cohort["cohort"] = (
        df_cohort.groupby("customer_id")["purchase_month"]
        .transform("min")
    )

    df_cohort["cohort_age"] = (
        (
            df_cohort["purchase_month"].dt.year -
            df_cohort["cohort"].dt.year
        ) * 12
        +
        (
            df_cohort["purchase_month"].dt.month -
            df_cohort["cohort"].dt.month
        )
    )

    df_cohort = df_cohort[
        df_cohort["cohort"].dt.year.eq(2024)
        & df_cohort["cohort_age"].between(0, 12)
    ]

    if df_cohort.empty:
        st.info("No cohort data is available.")
        return

    df_counts = (
        df_cohort.groupby(["cohort", "cohort_age"])
        ["customer_id"]
        .nunique()
        .unstack(fill_value=0)
        .reindex(columns=range(13), fill_value=0)
        .sort_index()
    )

    df_retention = (
        df_counts.div(df_counts[0], axis=0) * 100
    )

    # Exclude M0 from visualization to improve contrast.
    df_heatmap = df_retention.loc[:, 1:12].copy()

    df_heatmap.index = df_heatmap.index.astype(str)

    df_heatmap.columns = [
        f"M{month}" for month in df_heatmap.columns
    ]

    with plt.rc_context({
        "figure.facecolor": NAVY,
        "axes.facecolor": NAVY,
        "text.color": WHITE,
        "axes.labelcolor": WHITE,
        "xtick.color": WHITE,
        "ytick.color": WHITE
    }):

        fig, ax = plt.subplots(figsize=(13, 6))

        sns.heatmap(
            df_heatmap,
            annot=True,
            fmt=".1f",
            cmap="YlGnBu",
            vmin=0,
            vmax=max(
                15,
                float(df_heatmap.max().max())
            ),
            linewidths=0.2,
            cbar_kws={"label": "Retention (%)"},
            ax=ax
        )

        ax.set_xlabel("Months since first purchase")
        ax.set_ylabel("Acquisition cohort")

        fig.tight_layout()

        st.pyplot(fig)

        plt.close(fig)

    st.caption(
        "M0 represents 100% of acquired customers "
        "and is excluded from the heatmap."
    )

    with st.expander("View complete retention table"):
        st.dataframe(df_retention.round(2))

    st.info(
        "Monthly purchasing activity declines consistently "
        "after acquisition across the 2024 cohorts. "
        "This supports further investigation into "
        "customer retention initiatives."
    )

    st.caption(
        "Observed monthly purchasing activity does not "
        "establish permanent customer churn. "
        "Reference: Q6."
    )


# --- Q7: Promotional Acquisition ---

def render_acquisition():

    st.subheader("Customer Acquisition Effectiveness")

    st.caption(
        "Validated 180-day historical comparison. "
        "Not affected by dashboard filters."
    )

    df_acquisition = pd.DataFrame({
        "Acquisition": ["Promo", "Organic"],
        "Customers": [8891, 16710],
        "Repeat purchase rate (%)": [17.82, 29.46],
        "CI lower (%)": [17.03, 28.77],
        "CI upper (%)": [18.62, 30.16]
    }).set_index("Acquisition")

    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Promo Repeat Rate",
        "17.82%",
        border=True
    )

    k2.metric(
        "Organic Repeat Rate",
        "29.46%",
        border=True
    )

    k3.metric(
        "Relative Risk",
        "0.605",
        border=True
    )

    st.bar_chart(
        df_acquisition["Repeat purchase rate (%)"],
        color=ORANGE
    )

    st.dataframe(df_acquisition)

    st.write(
        "**Difference:** -11.65 percentage points "
        "(95% CI: -12.70 to -10.59 percentage points)."
    )

    st.info(
        "Customers acquired through BIENVENUE10 were "
        "approximately 40% less likely to make another "
        "purchase within 180 days than organic customers."
    )

    st.caption(
        "The comparison is observational and does not "
        "establish that the promotion caused the lower "
        "repeat purchase rate. Reference: Q7."
    )


# --- Q8: Customer Value Concentration ---

def render_customer_concentration(df_customers):

    st.subheader("Customer Value Concentration")

    df_value = (
        df_customers.dropna(subset=["gmv"])
        .sort_values("gmv", ascending=False)
        .copy()
    )

    if df_value.empty or df_value["gmv"].sum() <= 0:
        st.info("No eligible customer financial data.")
        return

    # Select the highest-value 10% of customers.
    top_count = int(np.ceil(len(df_value) * 0.10))

    df_value["top_decile"] = False

    df_value.loc[
        df_value.head(top_count).index,
        "top_decile"
    ] = True

    df_segments = (
        df_value.groupby("top_decile")
        .agg(
            customers=("gmv", "size"),
            gmv=("gmv", "sum"),
            mean_customer_value=("gmv", "mean"),
            mean_order_frequency=(
                "order_frequency", "mean"
            ),
            mean_customer_aov=(
                "customer_aov", "mean"
            )
        )
        .reindex([False, True])
    )

    df_segments.index = [
        "Remaining customers",
        "Top decile"
    ]

    df_segments["gmv_share_pct"] = (
        df_segments["gmv"] /
        df_segments["gmv"].sum() * 100
    )

    # AI-assisted: Lorenz curve and Gini calculation.
    values = np.sort(df_value["gmv"].to_numpy())

    n = len(values)

    gini = (
        2 * np.sum(np.arange(1, n + 1) * values)
        / (n * values.sum())
        - (n + 1) / n
    )

    customer_share = np.arange(n + 1) / n * 100

    cumulative_gmv = (
        np.insert(values.cumsum(), 0, 0)
        / values.sum() * 100
    )

    df_lorenz = pd.DataFrame({
        "Customer share (%)": customer_share,
        "Customer value": cumulative_gmv,
        "Perfect equality": customer_share
    })

    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Top Decile Customers",
        f"{top_count:,}",
        border=True
    )

    k2.metric(
        "Top Decile GMV Share",
        (
            f"{df_segments.loc['Top decile', 'gmv_share_pct']:.2f}%"
        ),
        border=True
    )

    k3.metric(
        "Gini Coefficient",
        f"{gini:.3f}",
        border=True
    )

    st.line_chart(
        df_lorenz,
        x="Customer share (%)",
        y=["Customer value", "Perfect equality"],
        color=[ORANGE, BLUE]
    )

    st.dataframe(df_segments.round(2))

    st.caption(
        "The Gini coefficient ranges from 0 "
        "(perfect equality) to 1 (maximum "
        "concentration in the theoretical limit)."
    )

    st.divider()

    st.info(
        "Historical finding: the highest-value 10% "
        "of customers generated 46.25% of GMV. "
        "These customers purchased more frequently "
        "and had higher average order values."
    )

    st.caption(
        "Customer segments are recalculated within "
        "the selected filters. Reference: Q8."
    )


# --- Customer Workspace Entry Point ---

def render_customers(df, full_df):

    st.header("Customer Intelligence")
    st.caption("Customer Analytics · Q5–Q8")

    df_customers = build_customer_summary(df)

    tabs = st.tabs([
        "Repeat Buyers",
        "Cohort Retention",
        "Acquisition",
        "Customer Value"
    ])

    with tabs[0]:
        render_repeat_buyers(df_customers)

    with tabs[1]:
        render_cohort_retention(full_df)

    with tabs[2]:
        render_acquisition()

    with tabs[3]:
        render_customer_concentration(df_customers)
