"""Currency conversion utilities for multi-market analysis."""

import pandas as pd


def convert_to_constant_currency(actuals_df, fx_df, base_period):
    """Convert all amounts to constant currency using a base period's FX rates.

    This allows for meaningful period-over-period comparison by removing
    FX fluctuation effects.
    """
    base_rates = fx_df[fx_df["period"] == base_period][["currency", "rate_to_usd"]]
    base_rates = base_rates.rename(columns={"rate_to_usd": "base_rate"})

    df = actuals_df.merge(base_rates, on="currency", how="left")
    df["base_rate"] = df["base_rate"].fillna(1.0)
    df["amount_usd_constant"] = (df["amount_local"] * df["base_rate"]).round(2)

    return df


def calculate_fx_impact(actuals_df, fx_df, current_period, prior_period):
    """Calculate the FX impact by entity and currency.

    FX Impact = Local Currency Revenue * (Current Rate - Prior Rate)
    """
    current = actuals_df[actuals_df["period"] == current_period]

    current_rates = fx_df[fx_df["period"] == current_period].set_index("currency")["rate_to_usd"]
    prior_rates = fx_df[fx_df["period"] == prior_period].set_index("currency")["rate_to_usd"]

    results = []
    for currency in current["currency"].unique():
        curr_rate = current_rates.get(currency, 1.0)
        prior_rate = prior_rates.get(currency, 1.0)
        local_rev = current[current["currency"] == currency]["amount_local"].sum()

        results.append({
            "currency": currency,
            "local_revenue": round(local_rev, 2),
            "current_rate": curr_rate,
            "prior_rate": prior_rate,
            "rate_change": round(curr_rate - prior_rate, 4),
            "fx_impact_usd": round(local_rev * (curr_rate - prior_rate), 2),
        })

    return pd.DataFrame(results)
