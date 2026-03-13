"""Flux Analysis Engine — Period-over-period variance analysis."""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import load_revenue_actuals, load_revenue_budget, load_fx_rates
from analytics.flux_engine import (
    calculate_period_variance, flag_material_variances, decompose_variance,
)
from analytics.commentary_generator import (
    generate_variance_commentary, generate_decomposition_commentary,
    generate_material_items_summary,
)
from components.filters import render_filters, apply_filters
from components.charts import variance_waterfall_chart
from utils.formatters import fmt_currency_full, fmt_pct, style_variance

st.set_page_config(page_title="Flux Analysis | RevLens", page_icon="🔍", layout="wide")
st.title("🔍 Flux Analysis Engine")
st.caption("Period-over-period and budget-vs-actual variance analysis")

# Load data
actuals = load_revenue_actuals()
budget = load_revenue_budget()
fx = load_fx_rates()

filters = render_filters(actuals, show_comparison=True)
filtered_actuals = apply_filters(actuals, filters)
filtered_budget = apply_filters(budget, filters)

current_period = filters["current_period"]
comparison_type = filters["comparison_type"]

# Materiality thresholds
st.sidebar.divider()
st.sidebar.subheader("Materiality Thresholds")
threshold_usd = st.sidebar.number_input("USD Threshold ($)", value=50000, step=10000)
threshold_pct = st.sidebar.number_input("Percentage Threshold (%)", value=10.0, step=1.0)

# Determine prior period
if comparison_type == "Prior Period":
    prior_period = filters["prior_period"]
    comp_label = f"Prior Period ({prior_period})"
else:
    prior_period = None
    comp_label = f"Budget ({current_period})"

# --- Variance by Revenue Stream ---
st.subheader(f"Variance Analysis: {current_period} vs {comp_label}")

variance_by_stream = calculate_period_variance(
    filtered_actuals, filtered_budget, current_period, prior_period,
    group_cols=["revenue_stream"]
)
flagged = flag_material_variances(variance_by_stream, threshold_usd, threshold_pct)

# Display table
display_df = flagged.copy()
display_df.columns = ["Revenue Stream", "Current ($)", "Comparison ($)", "Variance ($)", "Variance (%)", "Material"]
display_df["Current ($)"] = display_df["Current ($)"].apply(lambda x: fmt_currency_full(x))
display_df["Comparison ($)"] = display_df["Comparison ($)"].apply(lambda x: fmt_currency_full(x))

# Show material flags
st.dataframe(
    display_df.style.applymap(
        style_variance,
        subset=["Variance ($)", "Variance (%)"]
    ),
    use_container_width=True,
    hide_index=True,
)

# Variance Decomposition (only for period-over-period)
if comparison_type == "Prior Period" and prior_period:
    st.divider()
    st.subheader("Variance Decomposition")

    decomp = decompose_variance(filtered_actuals, current_period, prior_period, fx)

    col1, col2 = st.columns([3, 2])
    with col1:
        st.plotly_chart(
            variance_waterfall_chart(decomp, "Revenue Bridge: Prior → Current"),
            use_container_width=True,
        )
    with col2:
        st.markdown("**Decomposition Summary**")
        commentary = generate_decomposition_commentary(decomp)
        st.text(commentary)

# Variance by Product Line
st.divider()
st.subheader("Variance by Product Line")

variance_by_product = calculate_period_variance(
    filtered_actuals, filtered_budget, current_period, prior_period,
    group_cols=["product_line"]
)
flagged_product = flag_material_variances(variance_by_product, threshold_usd, threshold_pct)

prod_display = flagged_product.copy()
prod_display.columns = ["Product Line", "Current ($)", "Comparison ($)", "Variance ($)", "Variance (%)", "Material"]
prod_display["Current ($)"] = prod_display["Current ($)"].apply(lambda x: fmt_currency_full(x))
prod_display["Comparison ($)"] = prod_display["Comparison ($)"].apply(lambda x: fmt_currency_full(x))

st.dataframe(prod_display, use_container_width=True, hide_index=True)

# Variance by Entity
st.divider()
st.subheader("Variance by Entity")

variance_by_entity = calculate_period_variance(
    filtered_actuals, filtered_budget, current_period, prior_period,
    group_cols=["entity"]
)
flagged_entity = flag_material_variances(variance_by_entity, threshold_usd, threshold_pct)

entity_display = flagged_entity.copy()
entity_display.columns = ["Entity", "Current ($)", "Comparison ($)", "Variance ($)", "Variance (%)", "Material"]
entity_display["Current ($)"] = entity_display["Current ($)"].apply(lambda x: fmt_currency_full(x))
entity_display["Comparison ($)"] = entity_display["Comparison ($)"].apply(lambda x: fmt_currency_full(x))

st.dataframe(entity_display, use_container_width=True, hide_index=True)

# Material Variance Commentary
st.divider()
st.subheader("Material Variance Commentary")

all_flagged = pd.concat([flagged, flagged_product, flagged_entity])
material = all_flagged[all_flagged["material"]]

if material.empty:
    st.info("No material variances identified based on current thresholds.")
else:
    for _, row in material.iterrows():
        commentary = generate_variance_commentary(row, comp_label)
        st.markdown(f"- {commentary}")

# Export
st.divider()
st.subheader("Export Flux Report")

export_data = flagged.copy()
export_data.columns = ["Revenue Stream", "Current Amount", "Comparison Amount", "Variance USD", "Variance Pct", "Material"]

csv = export_data.to_csv(index=False)
st.download_button(
    label="Download Flux Report (CSV)",
    data=csv,
    file_name=f"flux_report_{current_period}.csv",
    mime="text/csv",
)
