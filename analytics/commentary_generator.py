"""Auto-generate variance commentary for flux analysis reports."""

from utils.formatters import fmt_currency_full, fmt_pct


def generate_variance_commentary(variance_row, comparison_label="prior period"):
    """Generate a human-readable variance explanation for a single line item."""
    name = variance_row.get("revenue_stream", variance_row.get("product_line", "Total"))
    current = variance_row["current_amount"]
    prior = variance_row["prior_amount"]
    var_usd = variance_row["variance_usd"]
    var_pct = variance_row["variance_pct"]

    direction = "increased" if var_usd > 0 else "decreased"
    fav = "favorable" if var_usd > 0 else "unfavorable"

    commentary = (
        f"{name} revenue {direction} by {fmt_currency_full(abs(var_usd))} "
        f"({fmt_pct(abs(var_pct))}) compared to {comparison_label}, "
        f"from {fmt_currency_full(prior)} to {fmt_currency_full(current)}. "
        f"This is a {fav} variance."
    )
    return commentary


def generate_decomposition_commentary(decomp):
    """Generate commentary for variance decomposition results."""
    lines = []
    total = decomp["total_variance"]
    direction = "increased" if total > 0 else "decreased"

    lines.append(
        f"Total revenue {direction} by {fmt_currency_full(abs(total))} "
        f"period-over-period, from {fmt_currency_full(decomp['prior_total'])} "
        f"to {fmt_currency_full(decomp['current_total'])}."
    )

    components = [
        ("Volume", decomp["volume_impact"]),
        ("Price", decomp["price_impact"]),
        ("Mix", decomp["mix_impact"]),
        ("FX", decomp["fx_impact"]),
    ]

    for name, value in components:
        if abs(value) > 100:
            impact = "favorable" if value > 0 else "unfavorable"
            lines.append(
                f"  - {name} impact: {fmt_currency_full(value)} ({impact})"
            )

    # Customer count change
    cust_change = decomp["current_customers"] - decomp["prior_customers"]
    if cust_change != 0:
        direction = "gained" if cust_change > 0 else "lost"
        lines.append(
            f"  - Customer count: {direction} {abs(cust_change)} customer(s) "
            f"({decomp['prior_customers']} -> {decomp['current_customers']})"
        )

    return "\n".join(lines)


def generate_material_items_summary(flagged_df):
    """Summarize all material variances."""
    material = flagged_df[flagged_df["material"]]
    if material.empty:
        return "No material variances identified for this period."

    lines = [f"**{len(material)} material variance(s) identified:**\n"]
    for _, row in material.iterrows():
        lines.append(f"- {generate_variance_commentary(row)}")

    return "\n".join(lines)
