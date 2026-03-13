"""Audit-Ready Reporting — Exportable variance and disaggregation reports."""

import streamlit as st
import pandas as pd
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import load_revenue_actuals, load_revenue_budget, load_fx_rates
from analytics.flux_engine import calculate_period_variance, flag_material_variances
from components.filters import render_filters, apply_filters
from utils.formatters import fmt_currency_full

st.set_page_config(page_title="Audit Reports | RevLens", page_icon="📄", layout="wide")
st.title("📄 Audit-Ready Reports")
st.caption("Export-ready variance, disaggregation, and supporting schedules")

# Load data
actuals = load_revenue_actuals()
budget = load_revenue_budget()
fx = load_fx_rates()

filters = render_filters(actuals, show_comparison=True)
filtered_actuals = apply_filters(actuals, filters)
filtered_budget = apply_filters(budget, filters)

current_period = filters["current_period"]
comparison_type = filters["comparison_type"]
prior_period = filters.get("prior_period")

# --- Report 1: Revenue Disaggregation (ASC 606 Disclosure) ---
st.subheader("1. Revenue Disaggregation — ASC 606 Disclosure Format")
st.caption("Revenue disaggregated by geography, product type, and timing of transfer")

current_data = filtered_actuals[filtered_actuals["period"] == current_period]

# By geography and stream
geo_stream = current_data.groupby(["region", "revenue_stream"])["amount_usd"].sum().reset_index()
pivot_geo = geo_stream.pivot_table(
    index="region", columns="revenue_stream", values="amount_usd", fill_value=0
)
pivot_geo["Total"] = pivot_geo.sum(axis=1)
pivot_geo.loc["Total"] = pivot_geo.sum()

st.markdown("**By Geography & Revenue Stream**")
st.dataframe(pivot_geo.style.format("${:,.0f}"), use_container_width=True)

# By product and stream
prod_stream = current_data.groupby(["product_line", "revenue_stream"])["amount_usd"].sum().reset_index()
pivot_prod = prod_stream.pivot_table(
    index="product_line", columns="revenue_stream", values="amount_usd", fill_value=0
)
pivot_prod["Total"] = pivot_prod.sum(axis=1)
pivot_prod.loc["Total"] = pivot_prod.sum()

st.markdown("**By Product Line & Revenue Stream**")
st.dataframe(pivot_prod.style.format("${:,.0f}"), use_container_width=True)

# Timing of recognition
st.markdown("**By Timing of Revenue Recognition**")
timing_map = {
    "Subscription": "Over Time",
    "Usage": "Point in Time",
    "Services": "Over Time",
    "Licensing": "Point in Time",
}
current_data_copy = current_data.copy()
current_data_copy["timing"] = current_data_copy["revenue_stream"].map(timing_map)
timing_summary = current_data_copy.groupby("timing")["amount_usd"].sum().reset_index()
timing_summary["amount_usd"] = timing_summary["amount_usd"].apply(lambda x: fmt_currency_full(x))
timing_summary.columns = ["Timing of Recognition", "Revenue (USD)"]
st.dataframe(timing_summary, use_container_width=True, hide_index=True)

# --- Report 2: Comprehensive Flux Report ---
st.divider()
st.subheader("2. Comprehensive Flux Analysis Report")

comp_label = f"Prior Period ({prior_period})" if comparison_type == "Prior Period" else f"Budget ({current_period})"

# Multi-dimensional variance
dimensions = {
    "Revenue Stream": ["revenue_stream"],
    "Product Line": ["product_line"],
    "Entity": ["entity"],
    "Region": ["region"],
    "Entity x Stream": ["entity", "revenue_stream"],
    "Product x Stream": ["product_line", "revenue_stream"],
}

selected_dim = st.selectbox("Variance Dimension", list(dimensions.keys()))
group_cols = dimensions[selected_dim]

variance = calculate_period_variance(
    filtered_actuals, filtered_budget, current_period,
    prior_period if comparison_type == "Prior Period" else None,
    group_cols=group_cols,
)
flagged = flag_material_variances(variance,
                                  st.session_state.get("threshold_usd", 50000),
                                  st.session_state.get("threshold_pct", 10.0))

st.dataframe(
    flagged.style.format({
        "current_amount": "${:,.0f}",
        "prior_amount": "${:,.0f}",
        "variance_usd": "${:,.0f}",
        "variance_pct": "{:+.1f}%",
    }),
    use_container_width=True,
    hide_index=True,
)

# --- Report 3: Variance Explanation Worksheet ---
st.divider()
st.subheader("3. Variance Explanation Worksheet")
st.caption("Download a pre-formatted worksheet for documenting variance explanations")

material_items = flagged[flagged["material"]].copy() if "material" in flagged.columns else flagged.head(0)
worksheet = material_items.copy()
worksheet["explanation"] = ""
worksheet["prepared_by"] = ""
worksheet["review_status"] = "Pending"

st.dataframe(worksheet, use_container_width=True, hide_index=True)

# --- Export Section ---
st.divider()
st.subheader("Export Reports")

col1, col2, col3 = st.columns(3)

with col1:
    csv_disagg = pivot_geo.to_csv()
    st.download_button(
        "Download Disaggregation (CSV)",
        csv_disagg,
        f"revenue_disaggregation_{current_period}.csv",
        "text/csv",
    )

with col2:
    csv_flux = flagged.to_csv(index=False)
    st.download_button(
        "Download Flux Report (CSV)",
        csv_flux,
        f"flux_report_{selected_dim}_{current_period}.csv",
        "text/csv",
    )

with col3:
    csv_worksheet = worksheet.to_csv(index=False)
    st.download_button(
        "Download Variance Worksheet (CSV)",
        csv_worksheet,
        f"variance_worksheet_{current_period}.csv",
        "text/csv",
    )

# Excel export with multiple sheets
st.divider()
st.subheader("Combined Excel Export")

buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
    pivot_geo.to_excel(writer, sheet_name="Disagg by Geography")
    pivot_prod.to_excel(writer, sheet_name="Disagg by Product")
    flagged.to_excel(writer, sheet_name="Flux Analysis", index=False)
    if not worksheet.empty:
        worksheet.to_excel(writer, sheet_name="Variance Worksheet", index=False)

st.download_button(
    "Download Full Audit Package (Excel)",
    buffer.getvalue(),
    f"audit_package_{current_period}.xlsx",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
