"""Balance Sheet Revenue Accounts — Deferred Revenue & Contract Assets."""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import load_deferred_revenue, load_revenue_actuals
from components.filters import render_filters
from components.charts import deferred_revenue_chart
from utils.formatters import fmt_currency_full

st.set_page_config(page_title="Balance Sheet | RevLens", page_icon="📋", layout="wide")
st.title("📋 Balance Sheet Revenue Accounts")
st.caption("Deferred revenue roll-forward and contract asset/liability analysis")

# Load data
dr_data = load_deferred_revenue()
actuals = load_revenue_actuals()

# Simple filters
st.sidebar.header("Filters")
entities = ["All"] + sorted(dr_data["entity"].unique().tolist())
selected_entity = st.sidebar.selectbox("Entity", entities)

periods = sorted(dr_data["period"].unique(), reverse=True)
selected_period = st.sidebar.selectbox("Period", periods, index=0)

# --- Deferred Revenue Roll-Forward ---
st.subheader("Deferred Revenue Roll-Forward")

st.plotly_chart(
    deferred_revenue_chart(dr_data, selected_entity),
    use_container_width=True,
)

# Roll-forward table for selected period
st.subheader(f"Roll-Forward Detail — {selected_period}")

if selected_entity != "All":
    period_dr = dr_data[(dr_data["period"] == selected_period) & (dr_data["entity"] == selected_entity)]
else:
    period_dr = dr_data[dr_data["period"] == selected_period]

if not period_dr.empty:
    for col in ["beginning_balance", "billings", "revenue_recognized", "adjustments", "ending_balance"]:
        period_dr[col] = period_dr[col].apply(lambda x: fmt_currency_full(x))

    st.dataframe(period_dr, use_container_width=True, hide_index=True,
                 column_config={
                     "period": "Period",
                     "entity": "Entity",
                     "beginning_balance": "Beginning Balance",
                     "billings": "Billings (Additions)",
                     "revenue_recognized": "Revenue Recognized",
                     "adjustments": "Adjustments",
                     "ending_balance": "Ending Balance",
                 })

# --- Total DR Summary Metrics ---
st.divider()
st.subheader("Deferred Revenue Summary Metrics")

total_dr = dr_data[dr_data["period"] == selected_period]
if selected_entity != "All":
    total_dr = total_dr[total_dr["entity"] == selected_entity]

if not total_dr.empty:
    total_ending = total_dr["ending_balance"].astype(float).sum() if total_dr["ending_balance"].dtype != object else 0
    total_beginning = dr_data[dr_data["period"] == selected_period]["beginning_balance"].sum()
    total_billings_val = dr_data[dr_data["period"] == selected_period]["billings"].sum()
    total_recognized = dr_data[dr_data["period"] == selected_period]["revenue_recognized"].sum()

    # Reload for numeric operations
    dr_numeric = load_deferred_revenue()
    period_numeric = dr_numeric[dr_numeric["period"] == selected_period]
    if selected_entity != "All":
        period_numeric = period_numeric[period_numeric["entity"] == selected_entity]

    ending = period_numeric["ending_balance"].sum()
    beginning = period_numeric["beginning_balance"].sum()
    billings = period_numeric["billings"].sum()
    recognized = period_numeric["revenue_recognized"].sum()
    adjustments = period_numeric["adjustments"].sum()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Beginning Balance", fmt_currency_full(beginning))
    m2.metric("Net Change", fmt_currency_full(ending - beginning),
              delta=f"{((ending - beginning) / beginning * 100):.1f}%" if beginning != 0 else "N/A")
    m3.metric("Ending Balance", fmt_currency_full(ending))
    m4.metric("Recognition Rate", f"{abs(recognized / beginning * 100):.1f}%" if beginning != 0 else "N/A",
              help="Revenue recognized as % of beginning deferred revenue balance")

# --- DR Trend by Entity ---
st.divider()
st.subheader("Deferred Revenue Ending Balance Trend")

dr_trend = load_deferred_revenue()
if selected_entity != "All":
    dr_trend = dr_trend[dr_trend["entity"] == selected_entity]

import plotly.express as px

trend_data = dr_trend.groupby(["period", "entity"])["ending_balance"].sum().reset_index()
fig = px.line(
    trend_data, x="period", y="ending_balance", color="entity",
    title="Deferred Revenue Ending Balance by Entity",
    labels={"period": "Period", "ending_balance": "Ending Balance (USD)", "entity": "Entity"},
)
fig.update_layout(
    yaxis_tickprefix="$", yaxis_tickformat=",",
    plot_bgcolor="rgba(0,0,0,0)", height=400,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
st.plotly_chart(fig, use_container_width=True)

# --- Revenue Disaggregation (ASC 606 Style) ---
st.divider()
st.subheader("ASC 606 Revenue Disaggregation")
st.caption("Revenue breakdown by timing of recognition and geography")

period_actuals = actuals[actuals["period"] == selected_period]
if selected_entity != "All":
    period_actuals = period_actuals[period_actuals["entity"] == selected_entity]

disagg = period_actuals.groupby(["region", "revenue_stream"])["amount_usd"].sum().reset_index()
pivot = disagg.pivot_table(
    index="region", columns="revenue_stream", values="amount_usd", aggfunc="sum", fill_value=0
)
pivot["Total"] = pivot.sum(axis=1)
pivot.loc["Total"] = pivot.sum()

# Format
for col in pivot.columns:
    pivot[col] = pivot[col].apply(lambda x: fmt_currency_full(x))

st.dataframe(pivot, use_container_width=True)
