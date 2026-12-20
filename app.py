import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import adm_theme
from src.banking_model import analyze_banking_stress_and_anomalies

st.set_page_config(page_title="Banking & Financial Stress Malaysia", layout="wide")
adm_theme.apply()
st.title("BANKING & FINANCIAL STRESS ANALYZER")
st.caption("Credit Growth Anomaly Detection & Yield Spreads (Tables 4.3, 4.4, 4.6)")

z_thresh = st.slider("Anomaly Z-Score Cutoff", 0.8, 2.5, 1.35, 0.05)
stress_list, df_yields, kpis = analyze_banking_stress_and_anomalies(z_thresh)
df_stress = pd.DataFrame([s.model_dump() for s in stress_list])

k1, k2, k3, k4 = st.columns(4)
k1.metric("Gross Impaired Loans Ratio", f"{kpis['gross_impaired_loans_ratio_pct']:.1f}%")
k2.metric("Household Debt to GDP", f"{kpis['household_debt_to_gdp_pct']:.1f}% (DSR: 32.1%)")
k3.metric("5Y AAA Spread (Jul '26)", f"{kpis['aaa_5y_spread_bps']:.0f} bps")
k4.metric("5Y BBB Spread (Jul '26)", f"{kpis['bbb_5y_spread_bps']:.0f} bps")

c1, c2 = st.columns(2)
with c1:
    fig1 = go.Figure(go.Bar(
        x=df_stress["z_score"],
        y=df_stress["sector"],
        orientation="h",
        marker_color=[adm_theme.C["chart"][3] if anom else adm_theme.C["chart"][0] for anom in df_stress["is_anomaly"]]
    ))
    adm_theme.plotly_layout(fig1, title="Credit Growth Anomaly Z-Score (Red = Anomaly)")
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    months = ["jan_2026", "feb_2026", "mar_2026", "apr_2026", "may_2026", "jun_2026", "jul_2026"]
    fig2 = go.Figure()
    # Eight series, five kit colours: colour by order within each type, solid for Government, dashed for Corporate.
    type_count = {}
    for _, r in df_yields.iterrows():
        n = type_count.get(r["type"], 0)
        type_count[r["type"]] = n + 1
        line = dict(color=adm_theme.C["chart"][n % 5], dash="solid" if r["type"] == "Government" else "dash")
        fig2.add_trace(go.Scatter(x=months, y=[float(r[m]) for m in months], mode="lines+markers", name=str(r["instrument"]), line=line))
    adm_theme.plotly_layout(fig2, title="MGS & Corporate Bond Yields 2026")
    st.plotly_chart(fig2, use_container_width=True)

st.dataframe(df_stress, use_container_width=True)
