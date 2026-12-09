
"""
Growth & Demand — Q1 to Q4
MNC Executive Intelligence Dashboard
"""

# AI-assisted: Modular workspace implementation,
# interactive aggregations and historical finding presentation.

import pandas as pd
import streamlit as st


ORANGE = "#F47721"
BLUE = "#7699B9"


def render_growth(df, date_range):

    st.header("Growth & Demand")
    st.caption("Commercial Intelligence · Q1–Q4")

    if df.empty:
        st.warning("No orders match the selected filters.")
        return

    df = df.copy()

    df_value = df[df["is_value_eligible"]].copy()

    purchase_ts = df["order_purchase_ts"]

    # Preserve the selected calendar period, including zero-order days
    start_date, end_date = date_range

    calendar_days = pd.date_range(
        start_date,
        end_date,
        freq="D"
    )

    daily_orders = (
        purchase_ts.dt.normalize()
        .value_counts()
        .reindex(calendar_days, fill_value=0)
        .sort_index()
        .rename("Orders")
    )

    tabs = st.tabs([
        "Commercial Growth",
        "Seasonality",
        "Sales Channels",
        "Regional Performance"
    ])

    # --- Q1: Commercial Growth ---

    with tabs[0]:

        st.subheader("Commercial Growth")

        months = pd.period_range(
            start=start_date,
            end=end_date,
            freq="M"
        ).astype(str)

        monthly_gmv = (
            df_value.groupby("month")["order_value"]
            .sum()
            .reindex(months, fill_value=0)
            .rename("GMV ($)")
        )

        monthly_orders = (
            df.groupby("month")["order_id"]
            .count()
            .reindex(months, fill_value=0)
            .rename("Orders")
        )

        c1, c2 = st.columns(2)

        with c1:
            with st.container(border=True):
                st.subheader("Monthly GMV")
                st.bar_chart(monthly_gmv, color=ORANGE)

        with c2:
            with st.container(border=True):
                st.subheader("Monthly Order Volume")
                st.line_chart(monthly_orders, color=BLUE)

        st.divider()

        st.subheader("Historical Growth Findings")

        st.caption(
            "Full 2024–2025 analysis — "
            "not recalculated by dashboard filters."
        )

        k1, k2 = st.columns(2)

        k1.metric(
            "Seasonally Adjusted GMV Growth",
            "+25.76%",
            border=True
        )

        k2.metric(
            "Seasonally Adjusted Order Growth",
            "+25.28%",
            border=True
        )

        st.info(
            "Commercial growth remained positive after "
            "accounting for monthly seasonality. "
            "Additional historical data is needed to "
            "evaluate long-term sustainability."
        )

        st.caption("Reference: Q1")

    # --- Q2: Demand Seasonality ---

    with tabs[1]:

        st.subheader("Demand Seasonality")

        # Mean daily demand accounts for different
        # numbers of calendar days in each month.
        monthly_demand = (
            daily_orders.groupby(daily_orders.index.month)
            .mean()
            .rename("Average daily orders")
        )

        weekdays = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        weekday_demand = (
            daily_orders.groupby(daily_orders.index.day_name())
            .mean()
            .reindex(weekdays)
            .dropna()
            .rename("Average daily orders")
        )

        hourly_demand = (
            purchase_ts.dt.hour
            .value_counts()
            .reindex(range(24), fill_value=0)
            .sort_index()
            .rename("Orders")
        )

        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Demand by Month")
            st.bar_chart(monthly_demand, color=ORANGE)

        with c2:
            st.subheader("Demand by Weekday")
            st.bar_chart(weekday_demand, color=BLUE)

        st.subheader("Demand by Hour")
        st.bar_chart(hourly_demand, color=ORANGE)

        st.caption(
            "Hours are based on purchase timestamps "
            "as recorded in the analytical dataset."
        )

        st.subheader("Daily Order Volume")

        df_daily = daily_orders.to_frame()

        df_daily["28-day average"] = (
            daily_orders.rolling(28).mean()
        )

        st.line_chart(df_daily, color=[BLUE, ORANGE])

        st.info(
            "Historical finding: demand peaks in November "
            "and December. March 18, 2025 had no recorded "
            "orders in the full dataset and requires "
            "operational investigation."
        )

        st.caption("Reference: Q2 · Full-dataset finding")

    # --- Q3: App versus Web ---

    with tabs[2]:

        st.subheader("Sales Channel Performance")

        df_channel = (
            df_value.groupby("channel")
            .agg(
                orders=("order_id", "count"),
                gmv=("order_value", "sum"),
                aov=("order_value", "mean"),
                median_order_value=("order_value", "median")
            )
        )

        if df_channel.empty:
            st.info("No financially eligible orders.")
        else:
            st.bar_chart(
                df_channel[["aov", "median_order_value"]],
                color=[ORANGE, BLUE]
            )

            st.dataframe(df_channel.round(2))

            st.caption(
                "Order values are expressed in CAD."
            )

        st.divider()

        st.subheader("Historical Channel Comparison")

        st.caption("Full-dataset statistical findings")

        st.write(
            "App orders averaged $251.08, compared "
            "with $255.89 for web orders."
        )

        st.write(
            "No statistically significant difference was "
            "identified by the Mann–Whitney test, and "
            "Cliff's delta was negligible (-0.005)."
        )

        st.info(
            "There is insufficient evidence to prioritize "
            "one sales channel over another based on "
            "order value alone."
        )

        st.caption("Reference: Q3")

    # --- Q4: Regional Performance ---

    with tabs[3]:

        st.subheader("Regional Commercial Performance")

        df_region = (
            df_value.groupby("region")
            .agg(
                gmv=("order_value", "sum"),
                purchasing_customers=("customer_id", "nunique"),
                orders=("order_id", "count")
            )
            .sort_values("gmv", ascending=False)
        )

        if df_region.empty or df_region["gmv"].sum() <= 0:
            st.info("No eligible regional financial data.")
        else:

            df_region["gmv_share_pct"] = (
                df_region["gmv"] /
                df_region["gmv"].sum() * 100
            )

            df_region["gmv_per_customer"] = (
                df_region["gmv"] /
                df_region["purchasing_customers"].where(
                    df_region["purchasing_customers"] > 0
                )
            )

            c1, c2 = st.columns(2)

            with c1:
                st.subheader("Regional GMV Share (%)")
                st.bar_chart(
                    df_region["gmv_share_pct"],
                    color=ORANGE,
                    horizontal=True
                )

            with c2:
                st.subheader("GMV per Customer ($)")
                st.bar_chart(
                    df_region["gmv_per_customer"],
                    color=BLUE,
                    horizontal=True
                )

            st.dataframe(df_region.round(2))

        st.divider()

        st.subheader("Historical Regional Findings")

        st.caption("Full-dataset statistical findings")

        st.write(
            "Montréal represents 35.13% of GMV, "
            "followed by Montérégie at 11.74% "
            "and Capitale-Nationale at 11.68%."
        )

        st.info(
            "Although total GMV varies considerably "
            "by region, the customer-level comparison "
            "did not identify statistically significant "
            "differences across regions. This does not "
            "establish that customer values are identical."
        )

        st.caption("Reference: Q4")
