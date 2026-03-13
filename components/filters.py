"""Shared sidebar filter components."""

import streamlit as st


def render_filters(actuals_df, show_comparison=True):
    """Render sidebar filters and return selected values."""
    st.sidebar.header("Filters")

    periods = sorted(actuals_df["period"].unique(), reverse=True)
    current_period = st.sidebar.selectbox("Current Period", periods, index=0)

    prior_period = None
    comparison_type = None
    if show_comparison:
        comparison_type = st.sidebar.radio(
            "Compare Against",
            ["Prior Period", "Budget"],
            index=0,
        )
        if comparison_type == "Prior Period":
            prior_idx = min(1, len(periods) - 1)
            prior_period = st.sidebar.selectbox("Prior Period", periods, index=prior_idx)

    entities = ["All"] + sorted(actuals_df["entity"].unique().tolist())
    selected_entity = st.sidebar.selectbox("Entity", entities)

    regions = ["All"] + sorted(actuals_df["region"].unique().tolist())
    selected_region = st.sidebar.selectbox("Region", regions)

    products = ["All"] + sorted(actuals_df["product_line"].unique().tolist())
    selected_product = st.sidebar.selectbox("Product Line", products)

    streams = ["All"] + sorted(actuals_df["revenue_stream"].unique().tolist())
    selected_stream = st.sidebar.selectbox("Revenue Stream", streams)

    return {
        "current_period": current_period,
        "prior_period": prior_period,
        "comparison_type": comparison_type,
        "entity": selected_entity,
        "region": selected_region,
        "product_line": selected_product,
        "revenue_stream": selected_stream,
    }


def apply_filters(df, filters):
    """Apply sidebar filter selections to a DataFrame."""
    filtered = df.copy()
    if filters.get("entity") and filters["entity"] != "All":
        filtered = filtered[filtered["entity"] == filters["entity"]]
    if filters.get("region") and filters["region"] != "All":
        filtered = filtered[filtered["region"] == filters["region"]]
    if filters.get("product_line") and filters["product_line"] != "All":
        filtered = filtered[filtered["product_line"] == filters["product_line"]]
    if filters.get("revenue_stream") and filters["revenue_stream"] != "All":
        filtered = filtered[filtered["revenue_stream"] == filters["revenue_stream"]]
    return filtered
