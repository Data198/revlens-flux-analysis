"""Revenue KPI metric card components."""

import streamlit as st
from utils.formatters import fmt_currency, fmt_pct


def render_kpi_row(metrics):
    """Render a row of KPI metric cards.

    metrics: list of dicts with keys: label, value, delta, delta_label
    """
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            delta_color = "normal"
            if m.get("inverse"):
                delta_color = "inverse"
            st.metric(
                label=m["label"],
                value=m["value"],
                delta=m.get("delta"),
                delta_color=delta_color,
            )


def render_revenue_kpis(current_total, prior_total, mrr, arr, mrr_growth, customer_count):
    """Render the main revenue KPI row."""
    mom_change = current_total - prior_total
    mom_pct = (mom_change / prior_total * 100) if prior_total != 0 else 0

    render_kpi_row([
        {
            "label": "Total Revenue (Current Period)",
            "value": fmt_currency(current_total),
            "delta": f"{fmt_pct(mom_pct)} vs prior",
        },
        {
            "label": "Monthly Recurring Revenue",
            "value": fmt_currency(mrr),
            "delta": f"{fmt_pct(mrr_growth)} MoM" if mrr_growth else None,
        },
        {
            "label": "Annual Run Rate (ARR)",
            "value": fmt_currency(arr),
        },
        {
            "label": "Active Customers",
            "value": f"{customer_count}",
        },
    ])
