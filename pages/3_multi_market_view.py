"""Multi-Entity / Multi-Market Revenue View."""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import load_revenue_actuals, load_fx_rates
from analytics.fx_converter import convert_to_constant_currency, calculate_fx_impact
from components.filters import render_filters, apply_filters
from components.charts import (
    revenue_by_region_chart, constant_vs_reported_chart,
)
from utils.formatters import fmt_currency_full
import plotly.express as px

st.set_page_config(page_title="Multi-Market View | RevLens", page_icon="🌍", layout="wide")
st.title("🌍 Multi-Entity / Multi-Market Revenue")
st.caption("Revenue analysis across global entities with currency impact")

# Load data
actuals = load_revenue_actuals()
fx = load_fx_rates()

filters = render_filters(actuals, show_comparison=True)
filtered = apply_filters(actuals, filters)

current_period = filters["current_period"]
periods = sorted(actuals["period"].unique())
prior_idx = max(0, periods.index(current_period) - 1)
prior_period = filters.get("prior_period") or periods[prior_idx]

# --- Revenue by Region ---
st.subheader(f"Revenue by Region — {current_period}")

col1, col2 = st.columns(2)

with col1:
    region_data = filtered[filtered["period"] == current_period].groupby("region")["amount_usd"].sum().reset_index()
    st.plotly_chart(revenue_by_region_chart(region_data), use_container_width=True)

with col2:
    entity_data = filtered[filtered["period"] == current_period].groupby(
        ["entity", "region", "currency"]
    )["amount_usd"].sum().reset_index().sort_values("amount_usd", ascending=False)

    entity_data["amount_usd"] = entity_data["amount_usd"].apply(lambda x: fmt_currency_full(x))
    st.dataframe(entity_data, use_container_width=True, hide_index=True,
                 column_config={"amount_usd": "Revenue (USD)"})

# --- Constant Currency Comparison ---
st.divider()
st.subheader("Constant vs. Reported Currency Revenue")
st.caption("Constant currency uses the earliest period's exchange rates to isolate organic growth from FX effects")

base_period = periods[0]
cc_data = convert_to_constant_currency(filtered, fx, base_period)

st.plotly_chart(
    constant_vs_reported_chart(cc_data, f"Constant Currency (Base: {base_period}) vs. Reported"),
    use_container_width=True,
)

# Summary metrics
cc_current = cc_data[cc_data["period"] == current_period]
total_reported = cc_current["amount_usd"].sum()
total_constant = cc_current["amount_usd_constant"].sum()
fx_gap = total_reported - total_constant

m1, m2, m3 = st.columns(3)
m1.metric("Reported Revenue", fmt_currency_full(total_reported))
m2.metric("Constant Currency Revenue", fmt_currency_full(total_constant))
m3.metric("FX Impact", fmt_currency_full(fx_gap),
          delta=f"{'Favorable' if fx_gap > 0 else 'Unfavorable'}")

# --- FX Impact Detail ---
st.divider()
st.subheader(f"FX Impact Detail: {current_period} vs {prior_period}")

fx_impact = calculate_fx_impact(filtered, fx, current_period, prior_period)
st.dataframe(fx_impact, use_container_width=True, hide_index=True,
             column_config={
                 "local_revenue": st.column_config.NumberColumn("Local Revenue", format="%.2f"),
                 "current_rate": st.column_config.NumberColumn("Current Rate", format="%.4f"),
                 "prior_rate": st.column_config.NumberColumn("Prior Rate", format="%.4f"),
                 "rate_change": st.column_config.NumberColumn("Rate Change", format="%.4f"),
                 "fx_impact_usd": st.column_config.NumberColumn("FX Impact (USD)", format="$%.2f"),
             })

# --- Revenue Trend by Entity ---
st.divider()
st.subheader("Revenue Trend by Entity")

entity_trend = filtered.groupby(["period", "entity"])["amount_usd"].sum().reset_index()
fig = px.line(
    entity_trend, x="period", y="amount_usd", color="entity",
    title="Monthly Revenue by Entity",
    labels={"period": "Period", "amount_usd": "Revenue (USD)", "entity": "Entity"},
)
fig.update_layout(
    yaxis_tickprefix="$", yaxis_tickformat=",",
    plot_bgcolor="rgba(0,0,0,0)",
    height=400,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
st.plotly_chart(fig, use_container_width=True)

# --- Geographic Concentration Risk ---
st.divider()
st.subheader("Geographic Revenue Concentration")

region_summary = filtered[filtered["period"] == current_period].groupby("region").agg(
    revenue=("amount_usd", "sum"),
    customers=("customer_id", "nunique"),
).reset_index()

total_rev = region_summary["revenue"].sum()
region_summary["pct_of_total"] = (region_summary["revenue"] / total_rev * 100).round(1)
region_summary["revenue"] = region_summary["revenue"].apply(lambda x: fmt_currency_full(x))
region_summary.columns = ["Region", "Revenue (USD)", "Customer Count", "% of Total"]
st.dataframe(region_summary, use_container_width=True, hide_index=True)
