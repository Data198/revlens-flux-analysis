"""Plotly chart builder functions."""

import plotly.express as px
import plotly.graph_objects as go

COLORS = {
    "primary": "#1E3A5F",
    "secondary": "#3D6B99",
    "accent": "#5BA4E6",
    "success": "#28a745",
    "danger": "#dc3545",
    "warning": "#ffc107",
    "neutral": "#6c757d",
}

STREAM_COLORS = {
    "Subscription": "#1E3A5F",
    "Usage": "#3D6B99",
    "Services": "#5BA4E6",
    "Licensing": "#8BC4F0",
}

REGION_COLORS = {
    "North America": "#1E3A5F",
    "EMEA": "#3D6B99",
    "APAC": "#5BA4E6",
    "LatAm": "#8BC4F0",
}


def revenue_trend_chart(monthly_df, title="Revenue Trend"):
    """Line chart showing monthly revenue trend."""
    fig = px.line(
        monthly_df, x="period", y="amount_usd",
        title=title,
        labels={"period": "Period", "amount_usd": "Revenue (USD)"},
    )
    fig.update_traces(line_color=COLORS["primary"], line_width=2.5)
    fig.update_layout(
        hovermode="x unified",
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
    )
    return fig


def revenue_by_stream_chart(stream_df, title="Revenue by Stream"):
    """Stacked bar chart of revenue by stream over time."""
    fig = px.bar(
        stream_df, x="period", y="amount_usd", color="revenue_stream",
        title=title,
        labels={"period": "Period", "amount_usd": "Revenue (USD)", "revenue_stream": "Stream"},
        color_discrete_map=STREAM_COLORS,
        barmode="stack",
    )
    fig.update_layout(
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def top_customers_chart(top_df, title="Top 10 Customers by Revenue"):
    """Horizontal bar chart of top customers."""
    fig = px.bar(
        top_df.sort_values("amount_usd"),
        x="amount_usd", y="customer_name",
        orientation="h",
        title=title,
        labels={"amount_usd": "Revenue (USD)", "customer_name": "Customer"},
    )
    fig.update_traces(marker_color=COLORS["primary"])
    fig.update_layout(
        xaxis_tickprefix="$",
        xaxis_tickformat=",",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
    )
    return fig


def variance_waterfall_chart(decomp, title="Revenue Variance Decomposition"):
    """Waterfall chart showing variance decomposition."""
    categories = ["Prior Period", "Volume", "Price", "Mix", "FX", "Current Period"]
    values = [
        decomp["prior_total"],
        decomp["volume_impact"],
        decomp["price_impact"],
        decomp["mix_impact"],
        decomp["fx_impact"],
        decomp["current_total"],
    ]
    measures = ["absolute", "relative", "relative", "relative", "relative", "total"]

    fig = go.Figure(go.Waterfall(
        name="Variance", orientation="v",
        measure=measures,
        x=categories,
        y=values,
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        increasing={"marker": {"color": COLORS["success"]}},
        decreasing={"marker": {"color": COLORS["danger"]}},
        totals={"marker": {"color": COLORS["primary"]}},
    ))
    fig.update_layout(
        title=title,
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        plot_bgcolor="rgba(0,0,0,0)",
        height=450,
    )
    return fig


def revenue_by_region_chart(region_df, title="Revenue by Region"):
    """Donut chart of revenue by region."""
    fig = px.pie(
        region_df, values="amount_usd", names="region",
        title=title,
        color="region",
        color_discrete_map=REGION_COLORS,
        hole=0.4,
    )
    fig.update_layout(height=400)
    return fig


def deferred_revenue_chart(dr_df, entity=None, title="Deferred Revenue Roll-Forward"):
    """Stacked area chart of deferred revenue components."""
    data = dr_df.copy()
    if entity and entity != "All":
        data = data[data["entity"] == entity]
        data = data.sort_values("period")
    else:
        data = data.groupby("period").agg({
            "beginning_balance": "sum",
            "billings": "sum",
            "revenue_recognized": "sum",
            "adjustments": "sum",
            "ending_balance": "sum",
        }).reset_index().sort_values("period")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=data["period"], y=data["ending_balance"],
        mode="lines+markers", name="Ending Balance",
        line=dict(color=COLORS["primary"], width=2.5),
        fill="tozeroy", fillcolor="rgba(30, 58, 95, 0.1)",
    ))
    fig.add_trace(go.Bar(
        x=data["period"], y=data["billings"],
        name="Billings", marker_color=COLORS["success"], opacity=0.7,
    ))
    fig.add_trace(go.Bar(
        x=data["period"], y=-data["revenue_recognized"].abs(),
        name="Revenue Recognized", marker_color=COLORS["accent"], opacity=0.7,
    ))
    fig.update_layout(
        title=title,
        yaxis_tickprefix="$", yaxis_tickformat=",",
        barmode="group",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def constant_vs_reported_chart(df, title="Constant vs. Reported Currency Revenue"):
    """Dual-line chart comparing constant and reported currency revenue."""
    monthly_reported = df.groupby("period")["amount_usd"].sum().reset_index()
    monthly_reported.rename(columns={"amount_usd": "Reported"}, inplace=True)

    monthly_constant = df.groupby("period")["amount_usd_constant"].sum().reset_index()
    monthly_constant.rename(columns={"amount_usd_constant": "Constant"}, inplace=True)

    merged = monthly_reported.merge(monthly_constant, on="period")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=merged["period"], y=merged["Reported"],
        mode="lines+markers", name="Reported Currency",
        line=dict(color=COLORS["primary"], width=2.5),
    ))
    fig.add_trace(go.Scatter(
        x=merged["period"], y=merged["Constant"],
        mode="lines+markers", name="Constant Currency",
        line=dict(color=COLORS["accent"], width=2.5, dash="dash"),
    ))
    fig.update_layout(
        title=title,
        yaxis_tickprefix="$", yaxis_tickformat=",",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig
