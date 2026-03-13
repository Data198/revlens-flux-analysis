"""Data loading utilities with Streamlit caching."""

import pandas as pd
import streamlit as st
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


@st.cache_data
def load_revenue_actuals():
    return pd.read_csv(DATA_DIR / "revenue_actuals.csv")


@st.cache_data
def load_revenue_budget():
    return pd.read_csv(DATA_DIR / "revenue_budget.csv")


@st.cache_data
def load_deferred_revenue():
    return pd.read_csv(DATA_DIR / "deferred_revenue_rollforward.csv")


@st.cache_data
def load_fx_rates():
    return pd.read_csv(DATA_DIR / "fx_rates.csv")


@st.cache_data
def load_chart_of_accounts():
    return pd.read_csv(DATA_DIR / "chart_of_accounts.csv")


@st.cache_data
def load_customers():
    return pd.read_csv(DATA_DIR / "customers.csv")
