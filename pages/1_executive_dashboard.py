"""Executive Revenue Dashboard — KPIs, trends, and breakdowns."""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import load_revenue_actuals
from analytics.aggregator import (
    calculate_mrr_arr, calculate_top_customers,
    calculate_revenue_concentration,
)
from components.kpi_cards import render_revenue_kpis
from components.filters import render_filters, apply_filters
from components.charts import (
    revenue_trend_chart, revenue_by_stream_chart,
    top_customers_chart, revenue_by_region_chart,
)
from utils.formatters import fmt_currency

st.set_page_config(page_title="Executive Dashboard | RevLens", page_icon="📊", layout="wide")
st.title("📊 Executive Revenue Dashboard")
st.caption("NovaCRM Inc. — SaaS Revenue Overview")

# Load data
actuals = load_revenue_actuals()
filters = render_filters(actuals, show_comparison=False)
filtered = apply_filters(actuals, filters)

current_period = filters["current_period"]
periods = sorted(actuals["period"].unique())
prior_idx = max(0, periods.index(current_period) - 1)
prior_period = periods[prior_idx]

# KPIs
current_data = filtered[filtered["period"] == current_period]
prior_data = filtered[filtered["period"] == prior_period]

current_total = current_data["amount_usd"].sum()
prior_total = prior_data["amount_usd"].sum()

mrr_arr = calculate_mrr_arr(filtered)
latest_mrr_row = mrr_arr[mrr_arr["period"] == current_period]
mrr = latest_mrr_row["mrr"].values[0] if not latest_mrr_row.empty else 0
arr = latest_mrr_row["arr"].values[0] if not latest_mrr_row.empty else 0
mrr_growth = latest_mrr_row["mrr_growth"].values[0] if not latest_mrr_row.empty else None

customer_count = current_data["customer_id"].nunique()

render_revenue_kpis(current_total, prior_total, mrr, arr, mrr_growth, customer_count)

st.divider()

# Revenue Trend
col1, col2 = st.columns(2)

with col1:
    monthly = filtered.groupby("period")["amount_usd"].sum().reset_index()
    monthly = monthly.sort_values("period")
    st.plotly_chart(revenue_trend_chart(monthly, "Monthly Revenue Trend"), use_container_width=True)

with col2:
    by_stream = filtered.groupby(["period", "revenue_stream"])["amount_usd"].sum().reset_index()
    st.plotly_chart(revenue_by_stream_chart(by_stream, "Revenue by Stream"), use_container_width=True)

# Top Customers & Region
col3, col4 = st.columns(2)

with col3:
    top_custs = calculate_top_customers(filtered, current_period, n=10)
    st.plotly_chart(top_customers_chart(top_custs), use_container_width=True)

with col4:
    by_region = filtered[filtered["period"] == current_period].groupby("region")["amount_usd"].sum().reset_index()
    st.plotly_chart(revenue_by_region_chart(by_region), use_container_width=True)

# Concentration Metrics
st.divider()
st.subheader("Customer Concentration Analysis")
concentration = calculate_revenue_concentration(filtered, current_period)
conc_cols = st.columns(4)
conc_cols[0].metric("Top 1 Customer", f"{concentration['top_1_pct']}%")
conc_cols[1].metric("Top 5 Customers", f"{concentration['top_5_pct']}%")
conc_cols[2].metric("Top 10 Customers", f"{concentration['top_10_pct']}%")
conc_cols[3].metric("HHI Index", f"{concentration['hhi']:.0f}", help="Herfindahl-Hirschman Index. <1500 = diverse, 1500-2500 = moderate, >2500 = concentrated")

# Revenue Detail Table
st.divider()
st.subheader("Revenue Detail")
detail = current_data.groupby(["entity", "product_line", "revenue_stream"]).agg(
    revenue_usd=("amount_usd", "sum"),
    customer_count=("customer_id", "nunique"),
).reset_index().sort_values("revenue_usd", ascending=False)

detail["revenue_usd"] = detail["revenue_usd"].apply(lambda x: fmt_currency(x))
st.dataframe(detail, use_container_width=True, hide_index=True)
