"""RevLens: SaaS Revenue Analytics & Flux Analysis Dashboard.

A multi-dimensional revenue analytics dashboard for stakeholder reporting
and audit support, built by a Senior Revenue Accountant.
"""

import streamlit as st

st.set_page_config(
    page_title="RevLens — Revenue Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📈 RevLens")
st.subheader("SaaS Revenue Analytics & Flux Analysis Dashboard")

st.markdown("""
**RevLens** is an interactive revenue analytics tool designed for revenue accounting teams
managing multi-entity, multi-currency SaaS businesses. It automates flux analysis,
generates variance commentary, and produces audit-ready reports aligned with **ASC 606**
disclosure requirements.

---

### Dashboard Pages

| Page | Description |
|------|-------------|
| **Executive Dashboard** | KPIs, revenue trends, top customers, and concentration analysis |
| **Flux Analysis** | Period-over-period and budget variance with materiality flagging |
| **Multi-Market View** | Multi-entity revenue with constant vs. reported currency analysis |
| **Balance Sheet Accounts** | Deferred revenue roll-forward and ASC 606 disaggregation |
| **Audit Reports** | Exportable variance worksheets and disclosure-format reports |

---

### About This Project

This dashboard demonstrates revenue analytics capabilities including:

- **Flux Analysis Engine** — Automated variance calculation with volume, price, mix, and FX decomposition
- **Multi-Market Analysis** — Constant currency vs. reported currency comparison across 4 global entities
- **ASC 606 Compliance** — Revenue disaggregation by geography, product, and timing of recognition
- **Stakeholder Reporting** — Auto-generated variance commentary and materiality-based flagging
- **Audit Readiness** — Exportable reports in CSV and Excel format for external auditors

---

### Sample Data

This app uses generated sample data for **NovaCRM Inc.**, a fictional SaaS company with:
- 4 entities across North America, EMEA, APAC, and LatAm
- 35 customers across 3 product tiers
- 24 months of revenue data (2024–2025)
- 4 revenue streams: Subscription, Usage, Services, Licensing

---

*Built with Python, Streamlit, Pandas, and Plotly*
""")

st.sidebar.success("Select a page above to explore the dashboard.")
