"""Revenue aggregation and metrics calculation."""

import pandas as pd
import numpy as np


def aggregate_revenue(df, group_cols, value_col="amount_usd"):
    """Aggregate revenue by specified dimensions."""
    return df.groupby(group_cols)[value_col].sum().reset_index()


def calculate_mrr_arr(df):
    """Calculate MRR and ARR from subscription revenue."""
    sub = df[df["revenue_stream"] == "Subscription"]
    monthly = sub.groupby("period")["amount_usd"].sum().reset_index()
    monthly = monthly.sort_values("period")
    monthly.rename(columns={"amount_usd": "mrr"}, inplace=True)
    monthly["arr"] = monthly["mrr"] * 12
    monthly["mrr_growth"] = monthly["mrr"].pct_change() * 100
    return monthly


def calculate_top_customers(df, period, n=10):
    """Get top N customers by revenue for a given period."""
    period_data = df[df["period"] == period]
    top = period_data.groupby(["customer_id", "customer_name"])["amount_usd"].sum()
    top = top.reset_index().sort_values("amount_usd", ascending=False).head(n)
    return top


def calculate_revenue_by_stream(df, period=None):
    """Revenue breakdown by stream for a period or all periods."""
    data = df[df["period"] == period] if period else df
    return data.groupby("revenue_stream")["amount_usd"].sum().reset_index()


def calculate_revenue_concentration(df, period):
    """Calculate customer concentration metrics."""
    period_data = df[df["period"] == period]
    by_customer = period_data.groupby("customer_id")["amount_usd"].sum().sort_values(ascending=False)
    total = by_customer.sum()

    if total == 0:
        return {"top_1_pct": 0, "top_5_pct": 0, "top_10_pct": 0, "hhi": 0}

    shares = by_customer / total
    return {
        "top_1_pct": round(shares.iloc[0] * 100, 1) if len(shares) >= 1 else 0,
        "top_5_pct": round(shares.head(5).sum() * 100, 1) if len(shares) >= 5 else 0,
        "top_10_pct": round(shares.head(10).sum() * 100, 1) if len(shares) >= 10 else 0,
        "hhi": round((shares ** 2).sum() * 10000, 0),
    }
