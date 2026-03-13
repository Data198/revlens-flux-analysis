"""Generate realistic SaaS revenue sample data for RevLens dashboard."""

import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# --- Constants ---
PERIODS = pd.period_range("2024-01", "2025-12", freq="M")
ENTITIES = {
    "US-Entity": {"region": "North America", "currency": "USD"},
    "UK-Entity": {"region": "EMEA", "currency": "GBP"},
    "IN-Entity": {"region": "APAC", "currency": "INR"},
    "BR-Entity": {"region": "LatAm", "currency": "BRL"},
}
PRODUCT_LINES = ["Platform Pro", "Platform Standard", "Platform Basic"]
REVENUE_STREAMS = ["Subscription", "Usage", "Services", "Licensing"]

# Base FX rates with slight monthly fluctuation
BASE_FX = {"USD": 1.0, "GBP": 1.27, "INR": 0.012, "BRL": 0.205, "EUR": 1.085}

CUSTOMERS = [
    {"id": f"C-{100+i}", "name": name, "entity": entity, "product": product, "tier": tier}
    for i, (name, entity, product, tier) in enumerate([
        ("TechFlow Inc", "US-Entity", "Platform Pro", "enterprise"),
        ("DataSphere Ltd", "UK-Entity", "Platform Standard", "mid-market"),
        ("CloudNine Corp", "US-Entity", "Platform Pro", "enterprise"),
        ("InnovateTech", "IN-Entity", "Platform Basic", "smb"),
        ("Quantum Analytics", "US-Entity", "Platform Standard", "mid-market"),
        ("NexGen Solutions", "BR-Entity", "Platform Standard", "mid-market"),
        ("AlphaWave Digital", "UK-Entity", "Platform Pro", "enterprise"),
        ("Prisma Systems", "US-Entity", "Platform Basic", "smb"),
        ("Vertex AI Labs", "IN-Entity", "Platform Standard", "mid-market"),
        ("FusionPoint", "BR-Entity", "Platform Basic", "smb"),
        ("ClearPath Software", "US-Entity", "Platform Pro", "enterprise"),
        ("BlueSky Dynamics", "UK-Entity", "Platform Standard", "mid-market"),
        ("Pinnacle Data", "US-Entity", "Platform Standard", "mid-market"),
        ("Catalyst Corp", "IN-Entity", "Platform Pro", "enterprise"),
        ("Meridian Tech", "BR-Entity", "Platform Standard", "mid-market"),
        ("Horizon Labs", "US-Entity", "Platform Pro", "enterprise"),
        ("Evergreen Systems", "UK-Entity", "Platform Basic", "smb"),
        ("Summit Solutions", "US-Entity", "Platform Standard", "mid-market"),
        ("Apex Digital", "IN-Entity", "Platform Basic", "smb"),
        ("Vanguard Tech", "BR-Entity", "Platform Pro", "enterprise"),
        ("Orion Analytics", "US-Entity", "Platform Pro", "enterprise"),
        ("Stellar Systems", "UK-Entity", "Platform Standard", "mid-market"),
        ("Nova Dynamics", "US-Entity", "Platform Standard", "mid-market"),
        ("Zenith Corp", "IN-Entity", "Platform Standard", "mid-market"),
        ("Atlas Software", "BR-Entity", "Platform Basic", "smb"),
        ("Forge Technologies", "US-Entity", "Platform Pro", "enterprise"),
        ("Wavelength Inc", "UK-Entity", "Platform Pro", "enterprise"),
        ("CoreLogic Systems", "US-Entity", "Platform Basic", "smb"),
        ("Trident Data", "IN-Entity", "Platform Pro", "enterprise"),
        ("Compass Analytics", "BR-Entity", "Platform Standard", "mid-market"),
        ("Nexus Cloud", "US-Entity", "Platform Pro", "enterprise"),
        ("Beacon Tech", "UK-Entity", "Platform Standard", "mid-market"),
        ("Keystone Labs", "US-Entity", "Platform Standard", "mid-market"),
        ("Radiant Systems", "IN-Entity", "Platform Basic", "smb"),
        ("Pioneer Digital", "BR-Entity", "Platform Standard", "mid-market"),
    ])
]

# Revenue base amounts by product tier
TIER_BASES = {
    "enterprise": {"Subscription": 45000, "Usage": 5000, "Services": 8000, "Licensing": 3000},
    "mid-market": {"Subscription": 18000, "Usage": 2000, "Services": 3000, "Licensing": 1000},
    "smb": {"Subscription": 5000, "Usage": 800, "Services": 1000, "Licensing": 0},
}

# Currency base amounts (multiplied from USD base)
CURRENCY_LOCAL_MULTIPLIERS = {"USD": 1.0, "GBP": 0.79, "INR": 83.0, "BRL": 4.88}


def generate_fx_rates():
    """Generate monthly FX rates with realistic fluctuations."""
    rows = []
    for period in PERIODS:
        for currency, base_rate in BASE_FX.items():
            fluctuation = np.random.normal(0, 0.02) if currency != "USD" else 0
            rate = round(base_rate * (1 + fluctuation), 4)
            rows.append({"period": str(period), "currency": currency, "rate_to_usd": rate})
    df = pd.DataFrame(rows)
    df.to_csv(DATA_DIR / "fx_rates.csv", index=False)
    return df


def generate_revenue_actuals(fx_df):
    """Generate 24 months of monthly revenue with realistic patterns."""
    rows = []
    fx_lookup = {(r["period"], r["currency"]): r["rate_to_usd"] for _, r in fx_df.iterrows()}

    # Growth trend: ~2% monthly growth with some variance
    monthly_growth = np.cumprod(1 + np.random.normal(0.018, 0.008, len(PERIODS)))

    # Seasonality: Q4 bump, Q1 dip
    seasonal = {1: 0.92, 2: 0.95, 3: 1.0, 4: 1.02, 5: 1.0, 6: 1.03,
                7: 0.97, 8: 0.98, 9: 1.05, 10: 1.08, 11: 1.10, 12: 1.12}

    # Customer churn event: C-107 (Prisma Systems) churns in month 14
    churned_after = {("C-107", 14)}
    # Large new customer win: month 10 onward
    new_customer_start = 10

    for p_idx, period in enumerate(PERIODS):
        month_num = period.month
        growth = monthly_growth[p_idx]
        season = seasonal[month_num]

        for cust in CUSTOMERS:
            cust_id = cust["id"]
            entity = cust["entity"]
            currency = ENTITIES[entity]["currency"]
            region = ENTITIES[entity]["region"]
            tier = cust["tier"]
            product = cust["product"]
            local_mult = CURRENCY_LOCAL_MULTIPLIERS[currency]

            # Handle churn
            if (cust_id, p_idx) in churned_after:
                continue
            if cust_id == "C-107" and p_idx >= 14:
                continue

            # New customer appears later
            if cust_id in ("C-130", "C-131") and p_idx < new_customer_start:
                continue

            fx_rate = fx_lookup.get((str(period), currency), BASE_FX.get(currency, 1.0))

            for stream in REVENUE_STREAMS:
                base = TIER_BASES[tier][stream]
                if base == 0:
                    continue

                # Apply growth, seasonality, and random noise
                amount_usd = base * growth * season * (1 + np.random.normal(0, 0.05))
                amount_local = round(amount_usd * local_mult, 2)
                amount_usd = round(amount_local * fx_rate, 2)

                # Usage has more volatility
                if stream == "Usage":
                    amount_local *= (1 + np.random.normal(0, 0.15))
                    amount_local = round(amount_local, 2)
                    amount_usd = round(amount_local * fx_rate, 2)

                # Services are lumpy - some months zero
                if stream == "Services" and np.random.random() < 0.3:
                    continue

                # Licensing is quarterly
                if stream == "Licensing" and month_num not in (3, 6, 9, 12):
                    continue

                rows.append({
                    "period": str(period),
                    "entity": entity,
                    "region": region,
                    "customer_id": cust_id,
                    "customer_name": cust["name"],
                    "product_line": product,
                    "revenue_stream": stream,
                    "currency": currency,
                    "amount_local": abs(amount_local),
                    "fx_rate": fx_rate,
                    "amount_usd": abs(amount_usd),
                })

    df = pd.DataFrame(rows)
    df.to_csv(DATA_DIR / "revenue_actuals.csv", index=False)
    return df


def generate_revenue_budget(actuals_df):
    """Generate budget that's close to but not identical to actuals."""
    budget_rows = []
    for _, row in actuals_df.iterrows():
        variance_pct = np.random.normal(0.02, 0.08)  # Budget slightly optimistic
        budget_usd = round(row["amount_usd"] * (1 + variance_pct), 2)
        budget_local = round(row["amount_local"] * (1 + variance_pct), 2)
        budget_rows.append({
            "period": row["period"],
            "entity": row["entity"],
            "region": row["region"],
            "customer_id": row["customer_id"],
            "customer_name": row["customer_name"],
            "product_line": row["product_line"],
            "revenue_stream": row["revenue_stream"],
            "currency": row["currency"],
            "budget_amount_local": abs(budget_local),
            "fx_rate": row["fx_rate"],
            "budget_amount_usd": abs(budget_usd),
        })
    df = pd.DataFrame(budget_rows)
    df.to_csv(DATA_DIR / "revenue_budget.csv", index=False)
    return df


def generate_deferred_revenue():
    """Generate monthly deferred revenue roll-forward by entity."""
    rows = []
    balances = {"US-Entity": 1250000, "UK-Entity": 480000, "IN-Entity": 95000, "BR-Entity": 180000}

    for period in PERIODS:
        for entity, beginning in balances.items():
            billings = round(beginning * np.random.uniform(0.25, 0.35), 2)
            recognized = round(beginning * np.random.uniform(0.22, 0.30), 2)
            adjustments = round(np.random.normal(0, beginning * 0.005), 2)
            ending = round(beginning + billings - recognized + adjustments, 2)

            rows.append({
                "period": str(period),
                "entity": entity,
                "beginning_balance": beginning,
                "billings": billings,
                "revenue_recognized": recognized,
                "adjustments": adjustments,
                "ending_balance": ending,
            })
            # Grow balances slightly over time
            balances[entity] = ending * (1 + np.random.uniform(0.005, 0.02))

    df = pd.DataFrame(rows)
    df.to_csv(DATA_DIR / "deferred_revenue_rollforward.csv", index=False)
    return df


def generate_chart_of_accounts():
    """Generate revenue and balance sheet account definitions."""
    accounts = [
        {"account_code": "4100", "account_name": "Subscription Revenue", "type": "Revenue", "category": "Subscription"},
        {"account_code": "4200", "account_name": "Usage Revenue", "type": "Revenue", "category": "Usage"},
        {"account_code": "4300", "account_name": "Services Revenue", "type": "Revenue", "category": "Services"},
        {"account_code": "4400", "account_name": "Licensing Revenue", "type": "Revenue", "category": "Licensing"},
        {"account_code": "2400", "account_name": "Deferred Revenue - Current", "type": "Liability", "category": "Deferred Revenue"},
        {"account_code": "2410", "account_name": "Deferred Revenue - Non-Current", "type": "Liability", "category": "Deferred Revenue"},
        {"account_code": "1300", "account_name": "Contract Assets", "type": "Asset", "category": "Contract Asset"},
        {"account_code": "1200", "account_name": "Accounts Receivable", "type": "Asset", "category": "Receivable"},
        {"account_code": "1310", "account_name": "Unbilled Revenue", "type": "Asset", "category": "Contract Asset"},
    ]
    df = pd.DataFrame(accounts)
    df.to_csv(DATA_DIR / "chart_of_accounts.csv", index=False)
    return df


def generate_customers():
    """Generate customer master data."""
    df = pd.DataFrame(CUSTOMERS)
    df.to_csv(DATA_DIR / "customers.csv", index=False)
    return df


if __name__ == "__main__":
    print("Generating FX rates...")
    fx = generate_fx_rates()
    print(f"  -> {len(fx)} rows")

    print("Generating revenue actuals...")
    actuals = generate_revenue_actuals(fx)
    print(f"  -> {len(actuals)} rows")

    print("Generating revenue budget...")
    budget = generate_revenue_budget(actuals)
    print(f"  -> {len(budget)} rows")

    print("Generating deferred revenue roll-forward...")
    dr = generate_deferred_revenue()
    print(f"  -> {len(dr)} rows")

    print("Generating chart of accounts...")
    coa = generate_chart_of_accounts()
    print(f"  -> {len(coa)} rows")

    print("Generating customer master data...")
    custs = generate_customers()
    print(f"  -> {len(custs)} rows")

    print("\nAll sample data generated successfully in data/ directory.")
