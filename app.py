"""
Meridian Industrial Components Ltd - GHG Inventory Review
As-reported vs corrected emissions dashboard.

Prepared for the Enistic Sustainability Analyst assessment.
All figures derive from the supplied FY2024/25 data sheet. Corrections reflect
GHG Protocol scope rules, PPN 006 reporting requirements, and current DEFRA factors.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ----------------------------------------------------------------------------
# Page config and styling
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Meridian GHG Inventory Review",
    page_icon="\U0001F33F",
    layout="wide",
)

NAVY = "#1F3864"
GREEN = "#2E7D5B"
AMBER = "#C8860D"
RED = "#B23A48"
GREY = "#8A8F98"
LIGHT = "#EAF2EC"

st.markdown(
    f"""
    <style>
    .block-container {{ padding-top: 2rem; padding-bottom: 2rem; max-width: 1200px; }}
    h1, h2, h3 {{ color: {NAVY}; }}
    .tag {{ display:inline-block; padding:2px 10px; border-radius:12px;
            font-size:0.78rem; font-weight:600; color:white; }}
    .ok      {{ background:{GREEN}; }}
    .partial {{ background:{AMBER}; }}
    .missing {{ background:{RED}; }}
    .card {{ border:1px solid #E2E6EA; border-radius:10px; padding:14px 16px;
             background:white; }}
    .muted {{ color:{GREY}; font-size:0.85rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Sidebar - defensible assumptions
# ----------------------------------------------------------------------------
st.sidebar.header("Assumptions")
st.sidebar.caption(
    "The data sheet applies DEFRA 2020 factors to an FY2024/25 period. "
    "Scope 2 is recalculated on the current factor below."
)
factor_2020 = 545 / 2340  # implied kgCO2e/kWh from the as-reported figure
factor_2024 = st.sidebar.number_input(
    "Electricity factor 2024 (kgCO2e/kWh, location-based)",
    min_value=0.150, max_value=0.260, value=0.205, step=0.001, format="%.3f",
)
grid_mwh = 2340
st.sidebar.metric("Implied 2020 factor used in sheet", f"{factor_2020:.3f}")
st.sidebar.caption(
    "Reporting period: 1 Apr 2024 to 31 Mar 2025. "
    "Source: Meridian Finance & Operations data sheet."
)

# ----------------------------------------------------------------------------
# Core figures (tCO2e) from the data sheet
# ----------------------------------------------------------------------------
# As-reported, by scope
s1_items = {
    "Natural gas combustion": 892,
    "Diesel vans": 34,
    "HVO HGVs": 8,
    "Contracted 3PL haulage": 89,   # misclassified -> Scope 3 Cat 4
    "Refrigerant R-410A": 31,
}
s1_reported = sum(s1_items.values())               # 1,054
s2_elec_reported = 545                             # location-based, 2020 factor
td_losses = 47                                     # misfiled under Scope 2 -> Scope 3 Cat 3
s3_reported = {
    "3.1 Purchased goods & services": 4230,
    "3.3 Fuel & energy (WTT)": 210,
    "3.7 Employee commuting": 156,
}
s3_reported_total = sum(s3_reported.values())      # 4,596

reported_total = s1_reported + s2_elec_reported + td_losses + s3_reported_total

# Corrected
s2_elec_corrected = round(grid_mwh * factor_2024)  # factor-year fix
s1_corrected = s1_reported - 89                    # haulage removed
s3_corrected = {
    "3.1 Purchased goods & services": 4230,
    "3.3 Fuel & energy (WTT + T&D losses)": 210 + td_losses,
    "3.4 Upstream transport (reclassified 3PL)": 89,
    "3.7 Employee commuting": 156,
}
s3_corrected_total = sum(s3_corrected.values())
corrected_total = s1_corrected + s2_elec_corrected + s3_corrected_total

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
st.title("Meridian Industrial Components Ltd")
st.markdown(
    "**GHG Inventory Review - as reported vs corrected**  \n"
    "<span class='muted'>FY2024/25 | Scope 1, 2 (location-based) and reported Scope 3 | "
    "Enistic candidate assessment</span>",
    unsafe_allow_html=True,
)
st.divider()

# ----------------------------------------------------------------------------
# KPI row
# ----------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Reported footprint", f"{reported_total:,.0f} tCO\u2082e")
c2.metric("Corrected footprint", f"{corrected_total:,.0f} tCO\u2082e",
          f"{corrected_total - reported_total:+,.0f}")
c3.metric("Scope 1 reclassified out", "89 tCO\u2082e", "to Scope 3 Cat 4")
c4.metric("Scope 2 factor correction", f"{s2_elec_corrected - s2_elec_reported:+,.0f} tCO\u2082e",
          "2020 -> 2024 factor")
st.caption(
    "The corrected total moves only modestly. The point is not the headline number "
    "but the structure: emissions are reclassified to the correct scope and the inventory "
    "becomes PPN 006 ready. Business travel (Cat 6) remains unquantified and is excluded above."
)
st.divider()

# ----------------------------------------------------------------------------
# Section A - by-scope comparison
# ----------------------------------------------------------------------------
st.subheader("1. Where the numbers move")

scopes = ["Scope 1", "Scope 2", "Scope 3"]
reported_by_scope = [s1_reported, s2_elec_reported + td_losses, s3_reported_total]
corrected_by_scope = [s1_corrected, s2_elec_corrected, s3_corrected_total]

fig = go.Figure()
fig.add_bar(name="As reported", x=scopes, y=reported_by_scope,
            marker_color=GREY, text=[f"{v:,.0f}" for v in reported_by_scope],
            textposition="outside")
fig.add_bar(name="Corrected", x=scopes, y=corrected_by_scope,
            marker_color=GREEN, text=[f"{v:,.0f}" for v in corrected_by_scope],
            textposition="outside")
fig.update_layout(
    barmode="group", height=380, plot_bgcolor="white",
    legend=dict(orientation="h", y=1.12, x=0),
    yaxis_title="tCO\u2082e", margin=dict(t=30, b=10, l=10, r=10),
    font=dict(family="Arial", color="#333"),
)
fig.update_yaxes(gridcolor="#EEE")
st.plotly_chart(fig, width='stretch')

colL, colR = st.columns(2)
with colL:
    st.markdown("**What moved, and why**")
    st.markdown(
        "- **3PL haulage (89t):** contracted, not owned or controlled, so it is "
        "Scope 3 Cat 4, not Scope 1.\n"
        "- **T&D losses (47t):** belong in Scope 3 Cat 3 (fuel and energy-related), "
        "not under Scope 2.\n"
        f"- **Factor year:** Scope 2 recomputed at {factor_2024:.3f} kgCO\u2082e/kWh "
        f"(2024) drops it from {s2_elec_reported} to {s2_elec_corrected} tCO\u2082e."
    )
with colR:
    st.markdown("**Reclassifications are total-neutral**")
    st.markdown(
        "Moving haulage and T&D losses does not change the overall footprint. "
        "It corrects *where* the emissions sit. Only the factor-year fix changes the "
        "total, and only slightly. A credible inventory is judged on correct boundaries, "
        "not on a lower headline."
    )

st.divider()

# ----------------------------------------------------------------------------
# Section B - PPN 006 compliance tracker
# ----------------------------------------------------------------------------
st.subheader("2. PPN 006 mandated Scope 3 categories")
st.caption(
    "A compliant Carbon Reduction Plan must report Scope 1, 2 and five Scope 3 "
    "categories: 4, 5, 6, 7 and 9. Current status against the data sheet:"
)

ppn = [
    ("Cat 4", "Upstream transport & distribution",
     "Misfiled", "partial",
     "Data exists but sits in Scope 1 (3PL haulage). Reclassify to comply."),
    ("Cat 5", "Waste generated in operations",
     "Missing", "missing",
     "Not reported at all. Needs waste tonnage and treatment routes."),
    ("Cat 6", "Business travel",
     "Unquantified", "partial",
     "Activity data only (12,450 miles). No tCO\u2082e. Must be converted."),
    ("Cat 7", "Employee commuting",
     "Reported", "ok",
     "Survey-based, 156 tCO\u2082e. Compliant."),
    ("Cat 9", "Downstream transport & distribution",
     "Missing", "missing",
     "Not reported. Assess materiality, then report or justify exclusion."),
]

for code, name, status, cls, note in ppn:
    a, b, c = st.columns([1.4, 3.2, 5])
    a.markdown(f"**{code}**")
    b.markdown(name)
    c.markdown(
        f"<span class='tag {cls}'>{status}</span> &nbsp; "
        f"<span class='muted'>{note}</span>",
        unsafe_allow_html=True,
    )

st.markdown(
    "<br><span class='muted'>Only Cat 7 is currently compliant. Cat 4 is fixable from "
    "existing data, Cat 6 needs conversion, and Cat 5 and Cat 9 need new data collection. "
    "The CRP is not submittable as it stands.</span>",
    unsafe_allow_html=True,
)

st.divider()

# ----------------------------------------------------------------------------
# Section C - data quality log
# ----------------------------------------------------------------------------
st.subheader("3. Data quality log")

issues = pd.DataFrame(
    [
        ["Conversion factors", "DEFRA 2020 factors on an FY24/25 period",
         "Apply 2024 factors. Scope 2 overstated by ~60t", "High"],
        ["Scope boundary", "3PL haulage (89t) recorded in Scope 1",
         "Reclassify to Scope 3 Cat 4", "High"],
        ["Scope boundary", "T&D losses (47t) under Scope 2",
         "Move to Scope 3 Cat 3", "Medium"],
        ["Completeness", "Scope 3.4 marked not reported",
         "Populate from reclassified haulage", "High"],
        ["Completeness", "Business travel has miles but no tCO2e",
         "Convert. Cat 6 is mandatory", "High"],
        ["Consistency", "Fleet in km, business travel in miles",
         "Standardise units", "Low"],
        ["Method quality", "Purchased goods (4,230t, ~70%) spend-based",
         "Move to supplier or activity data", "Medium"],
        ["Scope 2 method", "Market-based claimed as zero",
         "Verify REGO-backed tariff before claiming zero", "Medium"],
        ["Baseline / SECR", "No baseline year, no intensity ratio",
         "Define baseline; add an intensity metric", "Medium"],
    ],
    columns=["Area", "Issue", "Correct treatment", "Priority"],
)

def colour_priority(val):
    c = {"High": RED, "Medium": AMBER, "Low": GREY}.get(val, "#333")
    return f"color: {c}; font-weight: 600;"

st.dataframe(
    issues.style.map(colour_priority, subset=["Priority"]),
    width='stretch', hide_index=True,
)

st.divider()
st.caption(
    "Built for the Enistic Sustainability Analyst assessment. Figures are illustrative "
    "of the candidate's analysis of the supplied data sheet and are not an audited inventory. "
    "Scope 2 reported on a location-based basis throughout."
)
