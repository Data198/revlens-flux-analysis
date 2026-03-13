"""Flux (variance) analysis engine for revenue data."""

import pandas as pd
import numpy as np


def calculate_period_variance(actuals_df, budget_df, current_period, prior_period,
                               group_cols=None):
    """Calculate variance between two periods or actuals vs budget.

    Returns DataFrame with actual, comparison, variance ($), and variance (%).
    """
    if group_cols is None:
        group_cols = ["revenue_stream"]

    current = actuals_df[actuals_df["period"] == current_period].copy()
    current_agg = current.groupby(group_cols)["amount_usd"].sum().reset_index()
    current_agg.rename(columns={"amount_usd": "current_amount"}, inplace=True)

    if prior_period:
        prior = actuals_df[actuals_df["period"] == prior_period].copy()
        prior_agg = prior.groupby(group_cols)["amount_usd"].sum().reset_index()
        prior_agg.rename(columns={"amount_usd": "prior_amount"}, inplace=True)
    else:
        prior_agg = budget_df[budget_df["period"] == current_period].copy()
        prior_agg = prior_agg.groupby(group_cols)["budget_amount_usd"].sum().reset_index()
        prior_agg.rename(columns={"budget_amount_usd": "prior_amount"}, inplace=True)

    merged = pd.merge(current_agg, prior_agg, on=group_cols, how="outer").fillna(0)
    merged["variance_usd"] = merged["current_amount"] - merged["prior_amount"]
    merged["variance_pct"] = np.where(
        merged["prior_amount"] != 0,
        (merged["variance_usd"] / merged["prior_amount"]) * 100,
        np.where(merged["current_amount"] != 0, 100.0, 0.0)
    )

    return merged.sort_values("current_amount", ascending=False)


def flag_material_variances(variance_df, threshold_usd=50000, threshold_pct=10.0):
    """Flag variances exceeding materiality thresholds."""
    df = variance_df.copy()
    df["material"] = (
        (df["variance_usd"].abs() >= threshold_usd) |
        (df["variance_pct"].abs() >= threshold_pct)
    )
    return df


def decompose_variance(actuals_df, current_period, prior_period, fx_df=None):
    """Decompose total revenue variance into volume, price, mix, and FX components.

    Simplified decomposition:
    - Volume: change in customer count * prior ARPU
    - Price: change in ARPU * current customer count
    - Mix: residual from product line shifts
    - FX: impact of exchange rate changes
    """
    current = actuals_df[actuals_df["period"] == current_period]
    prior = actuals_df[actuals_df["period"] == prior_period]

    # Total variance
    total_current = current["amount_usd"].sum()
    total_prior = prior["amount_usd"].sum()
    total_variance = total_current - total_prior

    # Volume component (customer count change)
    current_customers = current["customer_id"].nunique()
    prior_customers = prior["customer_id"].nunique()
    prior_arpu = total_prior / max(prior_customers, 1)
    volume_impact = (current_customers - prior_customers) * prior_arpu

    # FX component
    fx_impact = 0.0
    if fx_df is not None:
        for currency in current["currency"].unique():
            if currency == "USD":
                continue
            curr_fx = fx_df[(fx_df["period"] == current_period) & (fx_df["currency"] == currency)]
            prior_fx = fx_df[(fx_df["period"] == prior_period) & (fx_df["currency"] == currency)]
            if not curr_fx.empty and not prior_fx.empty:
                rate_change = curr_fx["rate_to_usd"].values[0] - prior_fx["rate_to_usd"].values[0]
                local_rev = current[current["currency"] == currency]["amount_local"].sum()
                fx_impact += local_rev * rate_change

    # Price/mix is the residual
    price_mix = total_variance - volume_impact - fx_impact

    # Split price vs mix by product line shifts
    prior_by_product = prior.groupby("product_line")["amount_usd"].sum()
    current_by_product = current.groupby("product_line")["amount_usd"].sum()
    prior_pct = prior_by_product / max(total_prior, 1)
    current_pct = current_by_product / max(total_current, 1)

    mix_shift = 0.0
    for product in set(prior_pct.index) | set(current_pct.index):
        p_pct = prior_pct.get(product, 0)
        c_pct = current_pct.get(product, 0)
        p_rev = prior_by_product.get(product, 0)
        mix_shift += (c_pct - p_pct) * p_rev

    price_impact = price_mix - mix_shift

    return {
        "total_variance": round(total_variance, 2),
        "volume_impact": round(volume_impact, 2),
        "price_impact": round(price_impact, 2),
        "mix_impact": round(mix_shift, 2),
        "fx_impact": round(fx_impact, 2),
        "current_total": round(total_current, 2),
        "prior_total": round(total_prior, 2),
        "current_customers": current_customers,
        "prior_customers": prior_customers,
    }


def calculate_mom_trend(actuals_df, n_periods=12):
    """Calculate month-over-month revenue trend."""
    monthly = actuals_df.groupby("period")["amount_usd"].sum().reset_index()
    monthly = monthly.sort_values("period").tail(n_periods)
    monthly["mom_change"] = monthly["amount_usd"].diff()
    monthly["mom_pct"] = monthly["amount_usd"].pct_change() * 100
    return monthly
