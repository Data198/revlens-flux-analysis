"""Formatting utilities for currency, percentages, and tables."""


def fmt_currency(value, decimals=0, prefix="$"):
    """Format a number as currency."""
    if value is None:
        return f"{prefix}0"
    if abs(value) >= 1_000_000:
        return f"{prefix}{value/1_000_000:,.{decimals}f}M"
    if abs(value) >= 1_000:
        return f"{prefix}{value/1_000:,.{decimals}f}K"
    return f"{prefix}{value:,.{decimals}f}"


def fmt_currency_full(value, decimals=0, prefix="$"):
    """Format as currency with full number."""
    if value is None:
        return f"{prefix}0"
    return f"{prefix}{value:,.{decimals}f}"


def fmt_pct(value, decimals=1):
    """Format as percentage."""
    if value is None:
        return "0.0%"
    return f"{value:+.{decimals}f}%"


def fmt_delta(value, decimals=0, prefix="$"):
    """Format as currency delta with +/- sign."""
    if value is None:
        return f"{prefix}0"
    sign = "+" if value >= 0 else ""
    return f"{sign}{fmt_currency_full(value, decimals, prefix)}"


def style_variance(val):
    """Return CSS color for favorable/unfavorable variance."""
    if isinstance(val, (int, float)):
        if val > 0:
            return "color: #28a745"
        elif val < 0:
            return "color: #dc3545"
    return ""
